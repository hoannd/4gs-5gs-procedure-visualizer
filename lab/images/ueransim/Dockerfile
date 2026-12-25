# UERANSIM 3.4.0: simulated gNB and 5G UE for the lab.
# Build context: lab/images
FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS build
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      build-essential ca-certificates cmake git libsctp-dev lksctp-tools
COPY fetch_source.sh /usr/local/bin/
RUN --mount=type=secret,id=ca sh /usr/local/bin/fetch_source.sh \
      https://github.com/aligungr/UERANSIM v3.4.0 \
      29cfa8914d2db011ae7573fa09d06271928ccb95 /src \
 && make -C /src build

FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      iproute2 iputils-ping libsctp1 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/build /opt/ueransim
ENV PATH=/opt/ueransim:$PATH
