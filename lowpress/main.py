import shutil
import subprocess
import sys
from importlib.resources import files

import re

import yaml

from . import __version__
from .convert import to_gemtext
from .core import (ASSETS, CONFIG, OUT, POSTS, ROOT, SKEL, THEMES, Post,
                   load_config, load_pages, load_theme, require_site,
                   template_sections)
from .gemini import write_gemini
from .web import write_html

USAGE = """LOWPRESS: one command, two protocols (http + gemini from a markdown folder)

usage:
  lowpress              build the site in the current directory
  lowpress new <dir>    scaffold a new site (asks a few setup questions)
  lowpress serve [port] serve out/www locally (default port 8000)
  lowpress themes       build every themes/*.css into out/themes/ (design lab)
  lowpress doctor       check the site config and dependencies
  lowpress clean        remove out/
  lowpress --version    print version
"""

def new_site(target, assume_yes=False):
    target = ROOT / target
    if target.exists() and any(target.iterdir()):
        sys.exit(f"error: {target} is not empty")
    shutil.copytree(SKEL, target, dirs_exist_ok=True)
    print(f"created {target}")
    if not assume_yes and sys.stdin.isatty():
        defaults = {"title": "my site", "author": "your name",
                    "https_base": "https://example.com/~you/",
                    "gemini_base": "gemini://example.com/~you/"}
        answers = {}
        for key, default in defaults.items():
            try:
                v = input(f"{key} [{default}]: ").strip()
            except (EOFError, KeyboardInterrupt):
                v = ""
            answers[key] = v or default
        yaml_path = target / "site.yaml"
        text = yaml_path.read_text()
        for key, val in answers.items():
            enc = yaml.safe_dump(val).strip()
            text = re.sub(rf"^{key}:.*$", f"{key}: {enc}", text, flags=re.M)
        yaml_path.write_text(text)
    print("next: cd into it, `lowpress build && lowpress serve`")

def collect_posts():
    posts, bad = [], []
    for f in sorted(POSTS.glob("*.md")):
        try:
            p = Post(f)
        except ValueError as e:
            bad.append(str(e))
            continue
        if not p.draft:
            posts.append(p)
    if bad:
        for b in bad:
            print(f"warning: {b}", file=sys.stderr)
    posts.sort(key=lambda p: (p.date, p.slug), reverse=True)
    total = len(list(POSTS.glob("*.md"))) if POSTS.is_dir() else 0
    return posts, total - len(posts) - len(bad)

def doctor():
    problems = 0
    if not CONFIG.exists():
        print("site.yaml  MISSING (run `lowpress new` or cd to a site)")
        sys.exit(1)
    print("site.yaml  ok")
    try:
        cfg = load_config()
        print("config     ok")
    except Exception as e:
        print(f"config     FAIL: {e}")
        sys.exit(1)
    lowdown = shutil.which("lowdown")
    if lowdown:
        print(f"lowdown    ok ({lowdown})")
    else:
        print("lowdown    MISSING (brew/apt/pacman install lowdown)")
        problems += 1
    theme = THEMES / f"{cfg['theme']}.css"
    if theme.exists():
        print(f"theme      ok ({theme.name})")
    else:
        print(f"theme      MISSING: themes/{cfg['theme']}.css not found")
        problems += 1
    if (ROOT / "templates").is_dir():
        print("templates  ok (site templates in use)")
    else:
        print("templates  ok (bundled defaults in use)")
    if not ASSETS.is_dir():
        print("assets     note: no assets/ dir (favicon/og skipped)")
    if problems:
        sys.exit(1)
    print("all good")

def build(cfg):
    posts, skipped = collect_posts()
    pages = load_pages()
    if not posts and not pages:
        sys.exit("nothing to build: no posts/ entries or pages/ files")
    write_gemini(posts, cfg, OUT / "gemini", pages)
    write_html(posts, cfg, OUT / "www", css=load_theme(cfg["theme"]), pages=pages)
    print(f"built {len(posts)} posts, {len(pages)} pages ({skipped} drafts skipped), theme={cfg['theme']}")
    print(f"  gemini -> {OUT / 'gemini'}")
    print(f"  www    -> {OUT / 'www'}")

def theme_lab(cfg):
    posts, _ = collect_posts()
    base = OUT / "themes"
    fixtures = []
    fdir = ROOT / "fixtures"
    if fdir.is_dir():
        fixtures = sorted((p for p in (Post(f) for f in sorted(fdir.glob("*.md")))),
                          key=lambda p: (p.date, p.slug), reverse=True)
    lab_posts = fixtures + posts
    lab = template_sections((files("lowpress") / "theme_lab.html").read_text())

    def tr(section, **tokens):
        t = lab[section]
        for k, v in tokens.items():
            t = t.replace("{{" + k + "}}", str(v))
        return t

    items = []
    for cssfile in sorted((ROOT / "themes").glob("*.css")):
        name = cssfile.stem
        write_html(lab_posts, cfg, base / name, css=load_theme(name))
        test = (tr("test_link", HREF=f"{name}/posts/{fixtures[0].name}.html")
                if len(fixtures) == 1 else "")
        items.append(tr("item", NAME=name, TEST_LINK=test))
        print(f"  theme {name} -> {base / name}")
    note = tr("fixture_note") + "\n" if fixtures else ""
    (base / "index.html").write_text(
        tr("lab", THEME=cfg["theme"], FIXTURE_NOTE=note,
           ITEMS="\n".join(items)) + "\n")
    if fixtures:
        gmi = lab["gmi_head"] + "\n\n"
        for fpost in fixtures:
            gmi += to_gemtext(fpost.body, cfg["gemini_link_mode"]) + "\n"
        (base / "style-test.gmi").write_text(gmi)
    print(f"  picker -> {base / 'index.html'}")

def serve(port):
    if not (OUT / "www").is_dir():
        sys.exit("error: no out/www; run `lowpress` first")
    print(f"serving {OUT / 'www'} at http://localhost:{port}/ (ctrl-c to stop)")
    subprocess.run([sys.executable, "-m", "http.server", str(port)], cwd=OUT / "www")

def main():
    args = sys.argv[1:]
    if args and args[0] in ("-h", "--help", "help"):
        print(USAGE)
        return
    if args and args[0] in ("-v", "--version", "version"):
        print(f"lowpress {__version__}")
        return
    if args and args[0] == "new":
        yes = "-y" in args or "--yes" in args
        names = [a for a in args[1:] if not a.startswith("-")]
        if not names:
            sys.exit("usage: lowpress new <dir> [-y]")
        new_site(names[0], assume_yes=yes)
        return
    if args and args[0] == "doctor":
        doctor()
        return
    if args and args[0] == "clean":
        require_site()
        shutil.rmtree(OUT, ignore_errors=True)
        print("removed out/")
        return
    if args and args[0] == "serve":
        require_site()
        serve(int(args[1]) if len(args) > 1 else 8000)
        return
    require_site()
    cfg = load_config()
    if args and args[0] == "themes":
        theme_lab(cfg)
        return
    if args and args[0] != "build":
        sys.exit(f"unknown command: {args[0]}\n{USAGE}")
    build(cfg)

if __name__ == "__main__":
    main()
