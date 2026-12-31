import re
import shutil
import subprocess
import sys

from .consolidate import LINK_RE, consolidate_for_gemini

LOWDOWN_VERSION = "3.2.1"
LOWDOWN_HINT = ("error: lowdown not found on PATH. Install it with "
                "brew install lowdown (macOS), apt install lowdown (Debian), "
                "or pkgin install lowdown (NetBSD/pubnix)")

_warned = False

def lowdown(args, text):
    global _warned
    binary = shutil.which("lowdown")
    if not binary:
        sys.exit(LOWDOWN_HINT)
    if not _warned:
        _warned = True
        out = subprocess.run([binary, "--version"], capture_output=True,
                             text=True).stdout.split()
        if out and out[-1] != LOWDOWN_VERSION:
            print(f"warning: lowdown {out[-1]} found, "
                  f"{LOWDOWN_VERSION} is the tested version", file=sys.stderr)
    proc = subprocess.run([binary] + args, input=text, capture_output=True,
                          text=True)
    if proc.returncode != 0:
        sys.exit(f"lowdown failed: {proc.stderr.strip()}")
    return proc.stdout

def to_gemtext(body, mode):
    args = ["-t", "gemini"]
    if mode == "noref":
        args.append("--gemini-link-noref")
    elif mode == "end":
        args.append("--gemini-link-end")
    out = lowdown(args, consolidate_for_gemini(body)).strip()
    out = re.sub(r"=> posts/(\S+?)\.(?:html|md|gmi)(?=\s|$)",
                 r"=> gemlog/\1.gmi", out, flags=re.M)
    out = re.sub(r"=> (?!\S*://)(\S+?)\.(?:html|md)(?=\s|$)",
                 r"=> \1.gmi", out, flags=re.M)
    return out

def to_html_fragment(body):
    def relink(m):
        label, url = m.group(1), m.group(2)
        if "://" in url or url.startswith(("#", "mailto:")):
            return m.group(0)
        new = re.sub(r"\.(md|gmi)$", ".html", url)
        if new == url and "." not in url.rsplit("/", 1)[-1]:
            new = url + ".html"
        bang = "!" if m.group(0).startswith("!") else ""
        return f"{bang}[{label}]({new})"
    body = LINK_RE.sub(relink, body)
    return lowdown(["-t", "html"], body).strip()
