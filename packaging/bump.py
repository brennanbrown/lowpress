#!/usr/bin/env python3
"""Bump packaging files (PKGBUILD, .SRCINFO, lowpress.rb) to a new release.

Usage:
    python packaging/bump.py 0.2.3 dist/lowpress-0.2.3.tar.gz

Computes the sdist sha256 locally, fetches the per-upload
files.pythonhosted.org URL from the PyPI JSON API (retrying briefly for
CDN lag), and rewrites the three packaging files in place. Used by the
release workflow; also runnable by hand.
"""

import hashlib
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

PACKAGING = Path(__file__).resolve().parent
DESC = "One markdown folder, three sites: static site generator for web, gemini, and retro browsers"


def sdist_url(version: str) -> str:
    """The files.pythonhosted.org path is per-upload; ask PyPI for it."""
    api = f"https://pypi.org/pypi/lowpress/{version}/json"
    for _ in range(12):
        try:
            with urllib.request.urlopen(api, timeout=15) as r:
                data = json.load(r)
            for f in data["urls"]:
                if f["packagetype"] == "sdist":
                    return f["url"]
        except Exception:
            pass
        time.sleep(5)
    sys.exit(f"could not fetch sdist url for {version} from {api}")


def main() -> None:
    version = sys.argv[1]
    sdist = Path(sys.argv[2])
    digest = hashlib.sha256(sdist.read_bytes()).hexdigest()
    url = sdist_url(version)
    print(f"version {version}\nurl     {url}\nsha256  {digest}")

    rb = PACKAGING / "lowpress.rb"
    text = rb.read_text()
    text = re.sub(r'url "https://files\.pythonhosted\.org/[^"]+"', f'url "{url}"', text)
    text = re.sub(r'sha256 "[0-9a-f]{64}"', f'sha256 "{digest}"', text, count=1)
    text = re.sub(r'desc "[^"]+"', f'desc "{DESC}"', text)
    rb.write_text(text)

    pkg = PACKAGING / "PKGBUILD"
    text = pkg.read_text()
    text = re.sub(r"^pkgver=.*$", f"pkgver={version}", text, flags=re.M)
    text = re.sub(r"^pkgrel=.*$", "pkgrel=1", text, flags=re.M)
    text = re.sub(r'pkgdesc="[^"]+"', f'pkgdesc="{DESC}"', text)
    text = re.sub(
        r'"\$pkgname-\$pkgver\.tar\.gz::https://files\.pythonhosted\.org/[^"]+"',
        f'"$pkgname-$pkgver.tar.gz::{url}"',
        text,
    )
    text = re.sub(r"^sha256sums=\('.*'\)$", f"sha256sums=('{digest}')", text, flags=re.M)
    pkg.write_text(text)

    srcinfo = PACKAGING / ".SRCINFO"
    text = srcinfo.read_text()
    text = re.sub(r"^\tpkgver = .*$", f"\tpkgver = {version}", text, flags=re.M)
    text = re.sub(r"^\tpkgrel = .*$", "\tpkgrel = 1", text, flags=re.M)
    text = re.sub(r"^\tpkgdesc = .*$", f"\tpkgdesc = {DESC}", text, flags=re.M)
    text = re.sub(
        r"^\tsource = .*$",
        f"\tsource = lowpress-{version}.tar.gz::{url}",
        text,
        flags=re.M,
    )
    text = re.sub(r"^\tsha256sums = .*$", f"\tsha256sums = {digest}", text, flags=re.M)
    srcinfo.write_text(text)

    print("updated packaging/{PKGBUILD,.SRCINFO,lowpress.rb}")


if __name__ == "__main__":
    main()
