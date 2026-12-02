import re
import sys
from importlib.resources import files
from pathlib import Path

import yaml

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
    cfg = yaml.safe_load(CONFIG.read_text()) or {}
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
        site = TEMPLATES / fname
        text = site.read_text() if site.exists() else (SKEL / "templates" / fname).read_text()
        _TPL[fname] = template_sections(text)
    return _TPL[fname]

def render(fname, section, **tokens):
    tpl = load_templates(fname)[section]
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
        raw = path.read_text()
        self.meta, self.body = split_frontmatter(raw)
        self.title = self.meta.get("title") or self.slug.replace("-", " ")
        self.tags = [str(t) for t in (self.meta.get("tags") or [])]
        self.draft = bool(self.meta.get("draft", False))
        if "date" in self.meta:
            self.date = str(self.meta["date"])
        self.name = f"{self.date}-{self.slug}"

def split_frontmatter(raw):
    if raw.startswith("---\n"):
        end = raw.find("\n---\n", 4)
        if end != -1:
            return yaml.safe_load(raw[4:end]) or {}, raw[end + 5:]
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

def load_pages():
    if not PAGES.is_dir():
        return []
    pages = []
    for f in sorted(PAGES.glob("*.md")):
        meta, body = split_frontmatter(f.read_text())
        nav = str(meta.get("nav", "true")).lower() not in ("false", "no", "0")
        pages.append({
            "name": f.stem,
            "title": meta.get("title") or f.stem.replace("-", " "),
            "body": body,
            "nav": nav,
            "parent": meta.get("parent"),
        })
    return pages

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
