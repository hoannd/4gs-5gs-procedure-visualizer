# check=skip=InvalidDefaultArgInFrom
# Image of the proxy with the built web application (SAD-PSIM-001, G.2.2).
# Build it with `make images`, from the root directory of the repository.
ARG NODE_IMAGE
ARG CADDY_IMAGE

FROM ${NODE_IMAGE} AS build
WORKDIR /src
COPY apps/web/package.json apps/web/package-lock.json ./
# The secret is for a network whose proxy has its own certificate authority.
RUN --mount=type=secret,id=ca_bundle \
    --mount=type=cache,target=/root/.npm \
    if [ -s /run/secrets/ca_bundle ]; then \
      export NODE_EXTRA_CA_CERTS=/run/secrets/ca_bundle; \
    fi; \
    npm ci --ignore-scripts --no-fund --no-audit
COPY apps/web ./
RUN npm run build

FROM ${CADDY_IMAGE} AS runtime
# The program may use a port below 1024 only through a file capability, and a
# container without capabilities cannot start such a file. The ports here are
# above 1024.
RUN setcap -r /usr/bin/caddy
COPY deploy/images/psim-proxy/caddy /etc/caddy
COPY --from=build /src/dist /srv/web
RUN caddy validate --config /etc/caddy/Caddyfile.dev
USER 10001:10001
EXPOSE 8080 8443
CMD ["caddy", "run", "--config", "/etc/caddy/Caddyfile"]
