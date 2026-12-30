# check=skip=InvalidDefaultArgInFrom
# Image of the optional OIDC server (SAD-PSIM-001, G.1.2). Build it with
# `make images`. Keycloak writes its program files again when a build option
# changes. The container cannot do that, because its file system is read-only.
ARG KEYCLOAK_IMAGE

FROM ${KEYCLOAK_IMAGE}
ENV KC_DB=postgres \
    KC_CACHE=local \
    KC_HEALTH_ENABLED=true \
    KC_HTTP_RELATIVE_PATH=/auth
RUN /opt/keycloak/bin/kc.sh build
COPY --chmod=0555 start_keycloak.sh check_keycloak.sh /opt/psim/
COPY --chmod=0444 psim-realm.json /opt/psim/
ENTRYPOINT ["/opt/psim/start_keycloak.sh"]
