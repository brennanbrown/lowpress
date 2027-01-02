import os
import re
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

import pytest

from lowpress.convert import oldweb_doc
from lowpress.core import (
    collect_tags,
    minify_css,
    split_frontmatter,
    tag_slug,
    template_sections,
)

REPO = Path(__file__).resolve().parent.parent

HAS_LOWDOWN = shutil.which("lowdown") is not None
lowdown = pytest.mark.skipif(not HAS_LOWDOWN, reason="lowdown not installed")


def lp(cwd, *args):
    return subprocess.run(
        [sys.executable, "-m", "lowpress", *args],
        cwd=cwd, capture_output=True, text=True,
        env={**os.environ, "PYTHONPATH": str(REPO)},
    )


def test_split_frontmatter():
    meta, body = split_frontmatter("---\ntitle: Hi\n---\nbody\n")
    assert meta == {"title": "Hi"} and body == "body\n"
    assert split_frontmatter("no front\n") == ({}, "no front\n")
    with pytest.raises(ValueError):
        split_frontmatter("---\n- a list\n---\nx\n")


def test_template_sections():
    tpl = "== a\none\ntwo\n\n== b\nthree\n"
    assert template_sections(tpl) == {"a": "one\ntwo", "b": "three"}


def test_tag_slug():
    assert tag_slug("Small Press!") == "small-press"
    assert tag_slug("c++") == "c"


def test_minify_css():
    assert minify_css("a { color : red ; } /* x */") == "a{color:red;}"


def test_oldweb_doc_decimal_entities():
    # hex and named entities become decimal; non-ascii becomes charref
    out = oldweb_doc("&#x27; &amp; &eacute; café <b>ok</b>")
    assert out == "&#39; &#38; &#233; caf&#233; <b>ok</b>"
    assert "&eacute;" not in out and "&#x" not in out


def test_collect_tags_sorts():
    class P:
        def __init__(self, d, s, t):
            self.date, self.slug, self.tags = d, s, t
    posts = [P("2026-01-01", "a", ["x"]), P("2026-02-01", "b", ["x", "y"])]
    tags = collect_tags(posts)
    assert [p.slug for p in tags["x"]] == ["b", "a"]
    assert [p.slug for p in tags["y"]] == ["b"]


def test_new_site_creates_site(tmp_path):
    r = lp(tmp_path, "new", "site", "-y")
    assert r.returncode == 0, r.stderr
    site = tmp_path / "site"
    for f in ("site.yaml", "posts", "pages", "templates", "themes",
              "assets/identity.pem"):
        assert (site / f).exists(), f
    assert "identity.key" in (site / ".gitignore").read_text()
    assert (site / "identity.key").exists()


@lowdown
def test_golden_build(tmp_path):
    assert lp(tmp_path, "new", "site", "-y").returncode == 0
    site = tmp_path / "site"
    r = lp(site)
    assert r.returncode == 0, r.stderr
    for f in ("out/www/index.html", "out/www/atom.xml",
              "out/www/sitemap.xml", "out/www/robots.txt",
              "out/gemini/index.gmi", "out/gemini/robots.txt",
              "out/gemini/favicon.txt"):
        assert (site / f).exists(), f
    # posts land in gemlog/ in the gemini output
    assert any((site / "out/gemini/gemlog").glob("*.gmi"))


@lowdown
def test_oldweb_tree(tmp_path):
    assert lp(tmp_path, "new", "site", "-y").returncode == 0
    site = tmp_path / "site"
    yaml_text = (site / "site.yaml").read_text()
    assert "oldweb:" in yaml_text
    (site / "site.yaml").write_text(
        re.sub(r"^oldweb:.*$", "oldweb: true", yaml_text, flags=re.M)
        if "oldweb:" in yaml_text else yaml_text + "\noldweb: true\n")
    assert lp(site).returncode == 0
    html = (site / "out/oldweb/index.html").read_text()
    assert "<!DOCTYPE HTML PUBLIC" in html
    assert "&#x" not in html.lower()


@lowdown
def test_pack(tmp_path):
    assert lp(tmp_path, "new", "site", "-y").returncode == 0
    site = tmp_path / "site"
    assert lp(site).returncode == 0
    r = lp(site, "pack")
    assert r.returncode == 0, r.stderr
    names = {t.name for t in (site / "dist").glob("*.tar.gz")}
    assert {"site.tar.gz", "capsule.tar.gz"} <= names
    with tarfile.open(site / "dist/capsule.tar.gz") as tf:
        assert any(n.endswith("index.gmi") for n in tf.getnames())

