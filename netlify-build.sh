#!/bin/sh
set -e

mkdir -p .lowdown-debs && cd .lowdown-debs
for url in \
  https://deb.debian.org/debian/pool/main/l/lowdown/lowdown_3.0.1-1_amd64.deb \
  https://deb.debian.org/debian/pool/main/libb/libbsd/libbsd0_0.12.2-3_amd64.deb \
  https://deb.debian.org/debian/pool/main/libm/libmd/libmd0_1.3.0-1_amd64.deb
do
  f=$(basename "$url")
  curl -sLO "$url"
  dpkg-deb -x "$f" .
  rm -f "$f"
done
cd ..
export PATH="$PWD/.lowdown-debs/usr/bin:$PATH"
export LD_LIBRARY_PATH="$PWD/.lowdown-debs/usr/lib/x86_64-linux-gnu${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"

python3 -m venv .venv
.venv/bin/pip install -q .
.venv/bin/lowpress new demo -y
cd demo
../.venv/bin/lowpress
