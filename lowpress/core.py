import re
import sys
from datetime import datetime
from importlib.resources import files
from pathlib import Path

import yaml

_YAML_LOADER = getattr(yaml, "CSafeLoader", yaml.SafeLoader)

ROOT = Path.cwd()
POSTS = ROOT / "posts"
PAGES = ROOT / "pages"
OUT = ROOT / "out"
CONFIG = ROOT / "site.yaml"
THEMES = ROOT / "themes"
TEMPLATES = ROOT / "templates"
ASSETS = ROOT / "assets"
SKEL = files("lowpress") / "skel"

def require_site():
    if not CONFIG.exists():
        sys.exit("error: no site.yaml here. Run `lowpress new` or cd to a site")

def load_config():
    try:
        cfg = yaml.load(CONFIG.read_text(), Loader=_YAML_LOADER)
    except yaml.YAMLError as e:
        sys.exit(f"error: site.yaml is not valid YAML: {e}")
    if cfg is None:
        cfg = {}
    if not isinstance(cfg, dict):
        sys.exit("error: site.yaml must be a mapping of keys (title:, author:, ...)")
    for key in ("title", "author", "intro", "gemini_base", "https_base",
                "gemini_link_mode", "theme", "og_image",
                "code_license", "code_license_url",
                "writing_license", "writing_license_url"):
        if key in cfg and cfg[key] is not None and not isinstance(cfg[key], str):
            cfg[key] = str(cfg[key])
    cfg.setdefault("title", "journal")
    cfg.setdefault("author", "")
    cfg.setdefault("intro", "")
    cfg.setdefault("gemini_base", "gemini://localhost/")
    cfg.setdefault("https_base", "http://localhost/")
    cfg.setdefault("gemini_link_mode", "noref")
    cfg.setdefault("theme", "style")
    cfg.setdefault("code_license", "AGPL-3.0-or-later")
    cfg.setdefault("code_license_url", "https://www.gnu.org/licenses/agpl-3.0.html")
    cfg.setdefault("writing_license", "CC BY-SA")
    cfg.setdefault("writing_license_url",
                   "https://creativecommons.org/licenses/by-sa/4.0/")
    if cfg["gemini_link_mode"] not in ("noref", "default", "end"):
        sys.exit("error: gemini_link_mode must be one of: noref, default, end")
    return cfg

_TPL = {}

def template_sections(text):
    sections = {}
    cur = None
    for line in text.split("\n"):
        m = re.match(r"^==\s*(\S+)\s*$", line)
        if m:
            cur = m.group(1)
            sections[cur] = []
        elif cur is not None:
            sections[cur].append(line)
    return {k: "\n".join(v).rstrip("\n") for k, v in sections.items()}

def load_templates(fname):
    if fname not in _TPL:
        try:
            sections = template_sections(
                (SKEL / "templates" / fname).read_text())
        except OSError as e:
            sys.exit(f"error: cannot read template {fname}: {e}")
        site = TEMPLATES / fname
        if site.exists():
            try:
                sections.update(template_sections(site.read_text()))
            except OSError as e:
                sys.exit(f"error: cannot read template {fname}: {e}")
        _TPL[fname] = sections
    return _TPL[fname]

def render(fname, section, **tokens):
    try:
        tpl = load_templates(fname)[section]
    except KeyError:
        sys.exit(f"error: template {fname} is missing section '== {section}'")
    for k, v in tokens.items():
        tpl = tpl.replace("{{" + k + "}}", str(v))
    return tpl

class Post:
    def __init__(self, path):
        self.path = path
        m = re.match(r"(\d{4})-(\d{2})-(\d{2})-(.+)\.md$", path.name)
        if not m:
            raise ValueError(f"bad filename (want YYYY-MM-DD-slug.md): {path.name}")
        self.date = f"{m.group(1)}-{m.group(2)}-{m.group(3)}"
        self.slug = m.group(4)
        try:
            raw = path.read_text()
        except (OSError, UnicodeDecodeError) as e:
            raise ValueError(f"cannot read {path.name}: {e}") from e
        self.meta, self.body = split_frontmatter(raw, path.name)
        self.title = str(self.meta.get("title") or self.slug.replace("-", " "))
        raw_tags = self.meta.get("tags") or []
        if isinstance(raw_tags, str):
            raw_tags = [t.strip() for t in raw_tags.split(",")]
        if not isinstance(raw_tags, list):
            raw_tags = []
        self.tags = [str(t) for t in raw_tags]
        self.draft = bool(self.meta.get("draft", False))
        if "date" in self.meta:
            self.date = str(self.meta["date"])
        try:
            datetime.strptime(self.date, "%Y-%m-%d")
        except ValueError:
            raise ValueError(f"bad date {self.date!r} in {path.name} (want YYYY-MM-DD)") from None
        self.name = f"{self.date}-{self.slug}"

def split_frontmatter(raw, name="<file>"):
    if raw.startswith("---\n"):
        end = raw.find("\n---\n", 4)
        if end != -1:
            try:
                meta = yaml.load(raw[4:end], Loader=_YAML_LOADER)
            except yaml.YAMLError as e:
                raise ValueError(f"bad frontmatter in {name}: {e}") from e
            if meta is None:
                meta = {}
            if not isinstance(meta, dict):
                raise ValueError(f"frontmatter in {name} must be a mapping of keys")
            return meta, raw[end + 5:]
    return {}, raw

def tag_slug(tag):
    return re.sub(r"[^a-z0-9]+", "-", tag.lower()).strip("-")

def collect_tags(posts):
    tags = {}
    for p in posts:
        for t in p.tags:
            tags.setdefault(t, []).append(p)
    for t in tags:
        tags[t].sort(key=lambda p: (p.date, p.slug), reverse=True)
    return tags

RESERVED_NAMES = {"index", "sitemap", "tags", "robots", "atom", "feed"}

def load_pages():
    if not PAGES.is_dir():
        return []
    pages = []
    for f in sorted(PAGES.rglob("*.md")):
        try:
            meta, body = split_frontmatter(f.read_text(), f.name)
        except (OSError, UnicodeDecodeError, ValueError) as e:
            print(f"warning: skipping {f.name}: {e}", file=sys.stderr)
            continue
        rel = f.relative_to(PAGES).with_suffix("").as_posix()
        parts = rel.split("/")
        name = "/".join(parts[:-1]) if parts[-1] == "index" and len(parts) > 1 else rel
        if name in RESERVED_NAMES and name != "index":
            print(f"warning: pages/{f.name} is shadowed by the generated "
                  f"{name} page", file=sys.stderr)
            continue
        if parts[0] in RESERVED_NAMES - {"index"}:
            print(f"warning: pages/{f.name} collides with the generated "
                  f"{parts[0]} folder", file=sys.stderr)
            continue
        nav = str(meta.get("nav", "true")).lower() not in ("false", "no", "0")
        parent = meta.get("parent")
        pages.append({
            "name": name,
            "rel": rel,
            "title": str(meta.get("title") or name.replace("-", " ")),
            "body": body,
            "nav": nav,
            "parent": str(parent) if parent else None,
        })
    names = set()
    uniq = []
    for p in pages:
        if p["name"] in names:
            print(f"warning: pages/{p['rel']}.md collides with another "
                  f"page named '{p['name']}'", file=sys.stderr)
            continue
        names.add(p["name"])
        uniq.append(p)
    pages = uniq
    for p in pages:
        if p["parent"] and p["parent"] not in names:
            print(f"warning: pages/{p['rel']}.md has parent '{p['parent']}' "
                  "which does not exist", file=sys.stderr)
    return pages

def find_page(pages, name):
    return next((p for p in pages if p["name"] == name), None)

def minify_css(css):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};:,>])\s*", r"\1", css)
    return css.strip()

def load_theme(name):
    path = THEMES / f"{name}.css"
    if not path.exists():
        sys.exit(f"error: themes/{name}.css not found")
    return minify_css(path.read_text())
