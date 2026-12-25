# UERANSIM 3.4.0: simulated gNB and 5G UE for the lab.
# Build context: lab/images
# One change from the source, thus the tag "-psim1": the command "ue-release"
# sends the cause "user-inactivity", not "unspecified". This gNB has no
# inactivity timer, and variant 3a of 5GS needs that cause.
FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09 AS build
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      build-essential ca-certificates cmake git libsctp-dev lksctp-tools
COPY fetch_source.sh /usr/local/bin/
RUN --mount=type=secret,id=ca sh /usr/local/bin/fetch_source.sh \
      https://github.com/aligungr/UERANSIM v3.4.0 \
      29cfa8914d2db011ae7573fa09d06271928ccb95 /src \
 && cd /src \
 && sed -i '/sendContextRelease/s/RadioNetwork_unspecified/RadioNetwork_user_inactivity/' \
      src/gnb/app/cmd_handler.cpp \
 && grep -q 'sendContextRelease(.*RadioNetwork_user_inactivity)' \
      src/gnb/app/cmd_handler.cpp \
 && make build

FROM ubuntu:24.04@sha256:541f4bc68ba6724c7bbf055e3f8e9fd1be134f690a5521a22e7904249ed82f09
RUN apt-get update && DEBIAN_FRONTEND=noninteractive \
    apt-get install -y --no-install-recommends \
      iproute2 iputils-ping libsctp1 \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /src/build /opt/ueransim
ENV PATH=/opt/ueransim:$PATH
