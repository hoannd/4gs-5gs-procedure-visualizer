# check=skip=InvalidDefaultArgInFrom
# Image of the REST API. Build it with `make images`, from the root directory
# of the repository.
ARG UBUNTU_IMAGE
ARG UV_IMAGE

FROM ${UV_IMAGE} AS uv

# The image of the worker uses the same Python build.
FROM ${UBUNTU_IMAGE} AS build
ARG PYTHON_URL
ARG PYTHON_SHA256
ADD --checksum=sha256:${PYTHON_SHA256} ${PYTHON_URL} /tmp/python.tar.gz
RUN tar -xzf /tmp/python.tar.gz -C /opt
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_PROJECT_ENVIRONMENT=/opt/psim \
    UV_PYTHON=/opt/python/bin/python3 \
    UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy
WORKDIR /src
COPY pyproject.toml uv.lock ./
COPY packages packages
COPY apps/api apps/api
COPY apps/worker/pyproject.toml apps/worker/
# The secret is for a network whose proxy has its own certificate authority.
RUN --mount=type=secret,id=ca_bundle \
    --mount=type=cache,target=/root/.cache/uv \
    if [ -s /run/secrets/ca_bundle ]; then \
      export SSL_CERT_FILE=/run/secrets/ca_bundle; \
    fi; \
    uv sync --frozen --no-dev --no-editable --package psim-api

FROM ${UBUNTU_IMAGE} AS runtime
COPY --from=build /opt/python /opt/python
COPY --from=build /opt/psim /opt/psim
ENV PATH=/opt/psim/bin:$PATH \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1
RUN psim-api --help >/dev/null \
 && useradd --uid 10001 --no-create-home psim
USER 10001:10001
WORKDIR /
EXPOSE 8000
CMD ["psim-api", "--host", "0.0.0.0", "--port", "8000"]
