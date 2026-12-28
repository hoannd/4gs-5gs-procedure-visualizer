# check=skip=InvalidDefaultArgInFrom
# Images of the worker. Build the stage `dev` with `make image-worker-dev`.
# R0-16 adds the stage of the product image psim-worker.
ARG RUNTIME_WIRESHARK_IMAGE

# The same Python build that uv installs. Ubuntu 24.04 has only Python 3.12.
FROM ${RUNTIME_WIRESHARK_IMAGE} AS python
ARG PYTHON_URL
ARG PYTHON_SHA256
ADD --checksum=sha256:${PYTHON_SHA256} ${PYTHON_URL} /tmp/python.tar.gz
RUN tar -xzf /tmp/python.tar.gz -C /opt

# The developer machine, the CI and the tests run tshark and sharkd here. The
# source code is not in the image: a command mounts the repository.
FROM ${RUNTIME_WIRESHARK_IMAGE} AS dev
COPY --from=python /opt/python /opt/python
# The stage Probe writes this hash into its report (SAD-PSIM-001, Z.2.2).
ARG WIRESHARK_SHA256
ENV PATH=/opt/python/bin:$PATH \
    PSIM_WIRESHARK_SHA256=${WIRESHARK_SHA256}
RUN python3 --version && tshark --version >/dev/null \
 && useradd --uid 10001 --create-home psim
USER psim
WORKDIR /workspace
