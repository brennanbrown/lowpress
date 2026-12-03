import re
import shutil
import subprocess
import sys

from .consolidate import consolidate_for_gemini

LOWDOWN_HINT = ("error: lowdown not found on PATH. Install it with "
                "brew install lowdown (macOS), apt install lowdown (Debian), "
                "or pkgin install lowdown (NetBSD/pubnix)")


def lowdown(args, text):
    binary = shutil.which("lowdown")
    if not binary:
        sys.exit(LOWDOWN_HINT)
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

    def flatten(m):
        base = m.group(1).rsplit("/", 1)[-1]
        return f"=> {base}.gmi"
    out = re.sub(r"=> (?!\S*://)(\S+)\.html(?=\s|$)", flatten, out, flags=re.M)
    return out

def to_html_fragment(body):
    return lowdown(["-t", "html"], body).strip()
