# check=skip=InvalidDefaultArgInFrom
# Images of the worker. `make image-worker-dev` builds the stage `dev`, and
# `make images` builds the stage `runtime` from the root directory of the
# repository.
ARG RUNTIME_WIRESHARK_IMAGE
ARG UV_IMAGE
ARG NODE_IMAGE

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

FROM ${UV_IMAGE} AS uv

FROM python AS build
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/psim \
    UV_PYTHON=/opt/python/bin/python3 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy
WORKDIR /src
COPY pyproject.toml uv.lock ./
COPY packages packages
COPY apps/worker apps/worker
COPY apps/api/pyproject.toml apps/api/
# The secret is for a network whose proxy has its own certificate authority.
RUN --mount=type=secret,id=ca_bundle \
    --mount=type=cache,target=/root/.cache/uv \
    if [ -s /run/secrets/ca_bundle ]; then \
      export SSL_CERT_FILE=/run/secrets/ca_bundle; \
    fi; \
    uv sync --frozen --no-dev --no-editable \
      --package psim-worker --package psim-cli

# The web application for `psim pack export`. The one of the proxy works only at
# the root of a server.
FROM ${NODE_IMAGE} AS portable
WORKDIR /src
COPY apps/web/package.json apps/web/package-lock.json ./
RUN --mount=type=secret,id=ca_bundle \
    --mount=type=cache,target=/root/.npm \
    if [ -s /run/secrets/ca_bundle ]; then \
      export NODE_EXTRA_CA_CERTS=/run/secrets/ca_bundle; \
    fi; \
    npm ci --ignore-scripts --no-fund --no-audit
COPY apps/web ./
RUN npm run build:portable

# The product image: the worker, and the program psim for the operator.
FROM ${RUNTIME_WIRESHARK_IMAGE} AS runtime
COPY --from=build /opt/python /opt/python
COPY --from=build /opt/psim /opt/psim
# The rules of the stages change the results, so they are part of the image
# (SAD-PSIM-001, G.2.2).
COPY content/adapters /opt/psim/content/adapters
COPY content/signatures /opt/psim/content/signatures
COPY content/spec-catalog /opt/psim/content/spec-catalog
COPY --from=portable /src/dist-portable /opt/psim/portable
ARG WIRESHARK_SHA256
ENV PATH=/opt/psim/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PSIM_CONTENT_DIR=/opt/psim/content \
    PSIM_PORTABLE_APP_DIR=/opt/psim/portable \
    PSIM_WIRESHARK_SHA256=${WIRESHARK_SHA256}
RUN psim-worker --help >/dev/null && psim --help >/dev/null \
 && useradd --uid 10001 --no-create-home psim
USER 10001:10001
WORKDIR /
CMD ["psim-worker"]
