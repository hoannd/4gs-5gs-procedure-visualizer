# check=skip=InvalidDefaultArgInFrom
# The pinned Wireshark, built from source (IMP-PSIM-001, section 6.1).
# Build it with `make image-wireshark`. The values come from versions.env.
ARG UBUNTU_IMAGE

FROM ${UBUNTU_IMAGE} AS build
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential cmake flex ninja-build python3 xz-utils \
    libbrotli-dev libc-ares-dev libgcrypt20-dev libglib2.0-dev \
    libnghttp2-dev libpcap-dev libpcre2-dev libspeexdsp-dev libxml2-dev \
    zlib1g-dev
# ADD stops the build when the hash is wrong.
ARG WIRESHARK_URL
ARG WIRESHARK_SHA256
ADD --checksum=sha256:${WIRESHARK_SHA256} ${WIRESHARK_URL} /tmp/wireshark.tar.xz
RUN mkdir /src && tar -xf /tmp/wireshark.tar.xz -C /src --strip-components=1
# CMake accepts a missing optional library, such as nghttp2, and the decoding
# is then different. `make doctor` looks for the libraries in the result.
RUN cmake -S /src -B /build -G Ninja -DCMAKE_BUILD_TYPE=Release \
      -DBUILD_wireshark=OFF -DBUILD_sharkd=ON \
      -DCMAKE_INSTALL_PREFIX=/opt/wireshark \
 && cmake --build /build \
 && cmake --install /build --strip

FROM ${UBUNTU_IMAGE} AS runtime
RUN apt-get update \
 && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    libbrotli1 libcares2 libgcrypt20 libglib2.0-0t64 libnghttp2-14 \
    libpcap0.8t64 libpcre2-8-0 libspeexdsp1 libxml2 zlib1g \
 && rm -rf /var/lib/apt/lists/*
COPY --from=build /opt/wireshark /opt/wireshark
ENV PATH=/opt/wireshark/bin:$PATH \
    LD_LIBRARY_PATH=/opt/wireshark/lib
# Stop the build when a program cannot load its libraries.
RUN tshark --version && sharkd --version && mergecap --version \
 && editcap --version && capinfos --version && dumpcap --version
