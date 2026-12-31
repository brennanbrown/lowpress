FROM python:3.12-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends bmake make gcc libc6-dev libbsd-dev libmd-dev ca-certificates curl \
 && curl -fsSL https://github.com/kristapsdz/lowdown/archive/refs/tags/VERSION_3_2_1.tar.gz \
      | tar -xz -C /tmp \
 && cd /tmp/lowdown-VERSION_3_2_1 \
 && ./configure && bmake install \
 && cd / && rm -rf /tmp/lowdown-VERSION_3_2_1 \
 && apt-get purge -y bmake make gcc libc6-dev libbsd-dev libmd-dev curl \
 && apt-get autoremove -y \
 && rm -rf /var/lib/apt/lists/*

COPY . /src
RUN pip install --no-cache-dir /src && rm -rf /src

WORKDIR /site
ENTRYPOINT ["lowpress"]
CMD ["--help"]
