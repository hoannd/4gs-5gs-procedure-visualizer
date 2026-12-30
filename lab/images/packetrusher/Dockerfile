# PacketRusher 2.0.0: simulated gNBs and 5G UE that can do a handover on N2.
# Build context: lab/images
# Two changes from the source, thus the tag "-psim1". The action
# "mobility-update" makes a connected UE send a Registration Request of the type
# "mobility registration updating": the original UE never does this, and variant
# 8a needs it. PSIM_OTHER_TAC gives the second gNB another tracking area.
FROM golang:1.26.2-bookworm@sha256:47ce5636e9936b2c5cbf708925578ef386b4f8872aec74a67bd13a627d242b19 AS build
COPY fetch_source.sh /usr/local/bin/
RUN --mount=type=secret,id=ca sh /usr/local/bin/fetch_source.sh \
      https://github.com/HewlettPackard/PacketRusher v2.0.0 \
      6fef144296d4b1595e690a3d8e55c2a25407077b /src
COPY packetrusher/mobility-update.patch /tmp/
RUN --mount=type=secret,id=ca cd /src \
 && git apply /tmp/mobility-update.patch \
 && if [ -f /run/secrets/ca ]; then export SSL_CERT_FILE=/run/secrets/ca; fi \
 && go mod download \
 && CGO_ENABLED=0 GOTOOLCHAIN=local go build -trimpath \
      -ldflags "-X main.version=v2.0.0-psim1" -o /out/packetrusher ./cmd

FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends iproute2 iputils-ping \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /out/packetrusher /usr/local/bin/
