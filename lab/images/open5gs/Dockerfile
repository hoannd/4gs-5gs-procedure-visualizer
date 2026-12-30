# Open5GS 2.8.0: EPC and 5GC network functions for the lab.
# Build context: lab/images
# One change from the source, thus the tag "-psim1": the file
# /tmp/psim-deregister makes the AMF or the MME deregister the connected UEs.
# Open5GS has no such command, and variant 10a needs it. Without the file, the
# programs work as the original.
FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS build
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      build-essential bison ca-certificates cmake flex git meson ninja-build \
      pkg-config python3 libbson-dev libcurl4-gnutls-dev libgcrypt-dev \
      libgnutls28-dev libidn-dev libmicrohttpd-dev libmongoc-dev \
      libnghttp2-dev libsctp-dev libssl-dev libtalloc-dev libtins-dev \
      libyaml-dev
COPY fetch_source.sh /usr/local/bin/
RUN --mount=type=secret,id=ca sh /usr/local/bin/fetch_source.sh \
      https://github.com/open5gs/open5gs v2.8.0 \
      157f611a530e292e40ec50f9d23f0ef5d4fcd6a6 /src \
 && cd /src \
 && if [ -f /run/secrets/ca ]; then export GIT_SSL_CAINFO=/run/secrets/ca; fi \
 && meson setup build --prefix=/opt/open5gs --buildtype=release \
 && ninja -C build \
 && ninja -C build install
COPY open5gs/operator-detach.patch /tmp/
RUN cd /src && git apply /tmp/operator-detach.patch \
 && ninja -C build && ninja -C build install

FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      iproute2 iptables iputils-ping libbson-1.0-0t64 libcurl4t64 \
      libcurl3t64-gnutls libgcrypt20 libgnutls30t64 libidn12 libmicrohttpd12t64 \
      libmongoc-1.0-0t64 libnghttp2-14 libsctp1 libssl3t64 libtalloc2 \
      libtins4.5 libyaml-0-2 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/open5gs /opt/open5gs
RUN echo /opt/open5gs/lib/x86_64-linux-gnu > /etc/ld.so.conf.d/open5gs.conf \
 && ldconfig \
 && for file in /opt/open5gs/bin/*d; do ldd "$file" | grep "not found" && exit 1; done; true
ENV PATH=/opt/open5gs/bin:$PATH
