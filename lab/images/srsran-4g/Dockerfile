# srsRAN 4G 26.10: srsENB and srsUE with the ZeroMQ radio for the lab.
# Build context: lab/images
# Two changes from the source, thus the tag "-psim2": srsUE sends Tracking Area
# Update Request when T3412 expires, and when its tracking area is not in the
# TAI list. The original has no such procedure, and 5a, 8a and 9a need it. The
# srsENB does not drop a NAS message that comes just before a release. mix_cells is a
# program of PSIM: it joins two eNBs and one UE.
FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS build
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      build-essential ca-certificates cmake git ninja-build \
      libboost-program-options-dev libconfig++-dev libfftw3-dev \
      libmbedtls-dev libsctp-dev libzmq3-dev
COPY fetch_source.sh /usr/local/bin/
# The binaries must run on any x86-64-v3 CPU, not only on the build machine.
RUN --mount=type=secret,id=ca sh /usr/local/bin/fetch_source.sh \
      https://github.com/srsran/srsRAN_4G release_26_10 \
      a5ed6e78f10974a8dce820e8d60a6edf1f062c70 /src \
 && cmake -S /src -B /src/build -GNinja -DCMAKE_BUILD_TYPE=Release \
      -DENABLE_WERROR=OFF -DENABLE_RF_PLUGINS=OFF -DENABLE_GUI=OFF \
      -DENABLE_SRSEPC=OFF -DGCC_ARCH=x86-64-v3 -DENABLE_AVX512=OFF \
 && ninja -C /src/build srsenb srsue
COPY srsran-4g/tracking-area-update.patch /tmp/
RUN git -C /src apply /tmp/tracking-area-update.patch \
 && ninja -C /src/build srsenb srsue
COPY srsran-4g/mix_cells.c /tmp/
RUN gcc -O2 -Wall -Wextra -Werror -march=x86-64-v3 \
      -o /usr/local/bin/mix_cells /tmp/mix_cells.c -lzmq

FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      iproute2 iputils-ping libboost-program-options1.83.0 \
      libconfig++9v5 libfftw3-single3 libmbedcrypto7t64 libsctp1 libzmq5 \
      procps \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/build/srsenb/src/srsenb /src/build/srsue/src/srsue \
     /usr/local/bin/mix_cells /usr/local/bin/
COPY --from=build /src/srsenb/rb.conf.example /etc/srsran/rb.conf
COPY --from=build /src/srsenb/rr.conf.example /etc/srsran/rr.conf
COPY --from=build /src/srsenb/sib.conf.example /etc/srsran/sib.conf
RUN ! ldd /usr/local/bin/srsenb /usr/local/bin/srsue \
      /usr/local/bin/mix_cells | grep "not found"
COPY srsran-4g/plan_fft.sh /usr/local/bin/
RUN HOME=/root sh /usr/local/bin/plan_fft.sh
