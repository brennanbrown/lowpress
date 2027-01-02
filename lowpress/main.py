import contextlib
import os
import re
import shutil
import socket
import subprocess
import sys
import tarfile
from concurrent.futures import ThreadPoolExecutor
from importlib.resources import files

import yaml

from . import __version__
from .convert import LOWDOWN_VERSION, convert_bodies, to_gemtext
from .core import (
    ASSETS,
    CONFIG,
    OUT,
    POSTS,
    ROOT,
    SKEL,
    THEMES,
    Post,
    load_config,
    load_pages,
    load_theme,
    require_site,
    template_sections,
)
from .gemini import write_gemini
from .web import write_html

USAGE = """LOWPRESS: one command, three outputs (http + gemini + oldweb, from a single markdown folder)

usage:
  lowpress              build the site in the current directory
  lowpress build [--www] [--gemini] [--oldweb]
                      build only the given outputs
  lowpress new <dir>    start a new site (asks a few setup questions)
  lowpress serve [port] serve out/www locally (default port 8000)
  lowpress themes       build every themes/*.css into out/themes/ (design lab)
  lowpress doctor       check the site config and dependencies
  lowpress pack         bundle out/ as dist/site.tar.gz + dist/capsule.tar.gz
  lowpress clean        remove out/
  lowpress --version    print version
"""

def new_site(target, assume_yes=False):
    target = ROOT / target
    if target.is_file():
        sys.exit(f"error: {target} is a file, not a directory")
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
    openssl = shutil.which("openssl")
    if openssl:
        key = target / "identity.key"
        pem = target / "assets" / "identity.pem"
        ok = subprocess.run(
            [openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
             "-keyout", str(key), "-out", str(pem), "-days", "36500",
             "-subj", "/CN=lowpress"], capture_output=True)
        if ok.returncode != 0:
            pem.unlink(missing_ok=True)
            key.unlink(missing_ok=True)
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
        ver = subprocess.run([lowdown, "--version"], capture_output=True,
                             text=True).stdout.split()
        ver = ver[-1] if ver else "?"
        if ver == LOWDOWN_VERSION:
            print(f"lowdown    ok ({lowdown}, {ver})")
        else:
            print(f"lowdown    note: {ver} found, {LOWDOWN_VERSION} is tested")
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
    posts_md = sorted(POSTS.glob("*.md")) if POSTS.is_dir() else []
    bad_names = [f.name for f in posts_md
                 if not re.match(r"\d{4}-\d{2}-\d{2}-.+\.md$", f.name)]
    if bad_names:
        print(f"posts      warning: bad filenames: {', '.join(bad_names)}")
    else:
        print(f"posts      ok ({len(posts_md)} files)")
    pages = load_pages()
    print(f"pages      ok ({len(pages)} files)")
    if cfg.get("og_image"):
        if (ASSETS / cfg["og_image"]).exists():
            print("og_image   ok")
        else:
            print(f"og_image   MISSING: assets/{cfg['og_image']} not found")
            problems += 1
    if problems:
        sys.exit(1)
    print("all good")

def build(cfg, only=None):
    posts, skipped = collect_posts()
    pages = load_pages()
    if not posts and not pages:
        sys.exit("nothing to build: no posts/ entries or pages/ files")
    css = load_theme(cfg["theme"]) if "gemini" not in (only or ("www",)) else ""
    oldweb = str(cfg.get("oldweb", "")).lower() in ("true", "yes", "1", "on")
    targets = set(only) if only else {"gemini", "www"} | ({"oldweb"} if oldweb else set())
    warm_conversions(posts, pages, cfg, targets)
    if "gemini" in targets:
        write_gemini(posts, cfg, OUT / "gemini", pages)
    if "www" in targets:
        write_html(posts, cfg, OUT / "www", css=css, pages=pages)
    if "oldweb" in targets:
        write_html(posts, cfg, OUT / "oldweb", pages=pages, family="oldweb")
    print(f"built {len(posts)} posts, {len(pages)} pages ({skipped} drafts skipped), theme={cfg['theme']}")
    for name in ("gemini", "www", "oldweb"):
        if name in targets:
            print(f"  {name:<7} -> {OUT / name}")

def warm_conversions(posts, pages, cfg, targets):
    jobs = []
    mode = cfg["gemini_link_mode"]
    bodies = [p.body for p in posts] + [pg["body"] for pg in pages]
    chunk = 64
    with ThreadPoolExecutor(
            max_workers=min(32, (os.cpu_count() or 4) + 4)) as pool:
        if targets & {"www", "oldweb"}:
            jobs += [pool.submit(convert_bodies, "html", bodies[i:i + chunk])
                     for i in range(0, len(bodies), chunk)]
        if "gemini" in targets:
            jobs += [pool.submit(convert_bodies, "gemini",
                                 bodies[i:i + chunk], mode)
                     for i in range(0, len(bodies), chunk)]
        for job in jobs:
            job.result()

def theme_lab(cfg):
    posts, _ = collect_posts()
    base = OUT / "themes"
    base.mkdir(parents=True, exist_ok=True)
    css_files = sorted((ROOT / "themes").glob("*.css"))
    if not css_files:
        sys.exit("no themes: add a themes/<name>.css file first")
    fixtures = []
    fdir = ROOT / "fixtures"
    if fdir.is_dir():
        for f in sorted(fdir.glob("*.md")):
            try:
                fixtures.append(Post(f))
            except ValueError as e:
                print(f"warning: skipping fixture {f.name}: {e}", file=sys.stderr)
        fixtures.sort(key=lambda p: (p.date, p.slug), reverse=True)
    lab_posts = fixtures + posts
    lab = template_sections((files("lowpress") / "theme_lab.html").read_text())

    def tr(section, **tokens):
        t = lab[section]
        for k, v in tokens.items():
            t = t.replace("{{" + k + "}}", str(v))
        return t

    items = []
    for cssfile in css_files:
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

def pack():
    www, gem = OUT / "www", OUT / "gemini"
    if not www.is_dir() or not gem.is_dir():
        sys.exit("error: no built output; run `lowpress` first")
    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)

    def tarball(src, dest):
        with tarfile.open(dest, "w:gz") as tar:
            for f in sorted(src.rglob("*")):
                if f.name == ".DS_Store" or f.name.startswith("._"):
                    continue
                tar.add(f, arcname=f.relative_to(src), recursive=False)

    tarball(www, dist / "site.tar.gz")
    tarball(gem, dist / "capsule.tar.gz")
    oldweb = OUT / "oldweb"
    if oldweb.is_dir():
        tarball(oldweb, dist / "oldweb.tar.gz")
        print("packed dist/site.tar.gz, dist/capsule.tar.gz, and dist/oldweb.tar.gz")
    else:
        print("packed dist/site.tar.gz and dist/capsule.tar.gz")
    print("sourcehut pages: hut pages publish -d yourdomain dist/*.tar.gz")

def serve(port):
    if not (OUT / "www").is_dir():
        sys.exit("error: no out/www; run `lowpress` first")
    probe = socket.socket()
    try:
        probe.bind(("", port))
    except OSError:
        sys.exit(f"error: port {port} is already in use")
    probe.close()
    print(f"serving {OUT / 'www'} at http://localhost:{port}/ (ctrl-c to stop)")
    with contextlib.suppress(KeyboardInterrupt):
        subprocess.run([sys.executable, "-m", "http.server", str(port)],
                       cwd=OUT / "www")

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
    if args and args[0] == "pack":
        require_site()
        pack()
        return
    if args and args[0] == "serve":
        require_site()
        try:
            port = int(args[1]) if len(args) > 1 else 8000
        except ValueError:
            sys.exit(f"error: bad port {args[1]!r}")
        serve(port)
        return
    require_site()
    cfg = load_config()
    if args and args[0] == "themes":
        theme_lab(cfg)
        return
    if args and args[0] != "build":
        sys.exit(f"unknown command: {args[0]}\n{USAGE}")
    only = [a.lstrip("-") for a in args[1:]]
    bad = set(only) - {"www", "gemini", "oldweb"}
    if bad:
        sys.exit(f"unknown output: {sorted(bad)[0]} (want www, gemini, or oldweb)")
    build(cfg, only or None)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except OSError as e:
        sys.exit(f"error: {e}")
