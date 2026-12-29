#!/bin/sh
# Start Keycloak with its passwords from files. Keycloak reads them only from
# the environment, and there `docker inspect` does not show them this way.
set -eu
KC_DB_PASSWORD="$(cat /run/secrets/keycloak_database_password)"
KC_BOOTSTRAP_ADMIN_PASSWORD="$(cat /run/secrets/keycloak_admin_password)"
export KC_DB_PASSWORD KC_BOOTSTRAP_ADMIN_PASSWORD
exec /opt/keycloak/bin/kc.sh start --optimized
