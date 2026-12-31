#!/usr/bin/env bash
# Install a release bundle on a machine that has only Docker, as the README of
# the bundle tells. Then add Keycloak, upgrade, go back, run a command against
# the machine, such as `make e2e`, and save its data two times. The machine is a
# container with its own Docker server and no way to the Internet. The script
# removes it at the end.
#
# Usage: test_staging.sh <bundle> <command> [argument ...]
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <bundle> <command> [argument ...]" >&2
  exit 2
fi
bundle="$(realpath "$1")"
shift
# shellcheck source=deploy/versions.env
source "$(dirname "${BASH_SOURCE[0]}")/../../deploy/versions.env"

name="psim-staging-$$"
finish() {
  docker rm --force --volumes "$name" > /dev/null 2>&1 || true
  docker network rm "$name" > /dev/null 2>&1 || true
  rm --recursive --force "${passwords:-}"
}
trap finish EXIT
docker network create --internal "$name" > /dev/null
# A Docker server in a container needs these rights. No product container has
# them.
docker run --detach --privileged --name "$name" --network "$name" \
  --env DOCKER_TLS_CERTDIR= --volume "$bundle:/bundle:ro" "$DOCKER_IMAGE" > /dev/null

on_staging() {
  docker exec "$name" "$@"
}
for _ in {1..60}; do
  on_staging docker info > /dev/null 2>&1 && break
  sleep 1
done
if on_staging docker pull --quiet hello-world > /dev/null 2>&1; then
  echo "the staging machine reaches the Internet, the test proves nothing" >&2
  exit 1
fi

address="$(docker inspect --format \
  '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$name")"
on_staging sh -c 'cd /bundle && sha256sum -c CHECKSUMS.sha256 > /dev/null'
on_staging /bundle/scripts/preflight.sh /srv/psim
on_staging sh -c \
  'for file in /bundle/images/*.tar; do docker load --quiet --input "$file"; done'
on_staging /bundle/scripts/install.sh /srv/psim "$address"
compose=(docker compose --env-file /srv/psim/psim.env)
start() {
  if ! on_staging "${compose[@]}" up --detach --wait --pull never; then
    on_staging "${compose[@]}" ps --all >&2
    on_staging "${compose[@]}" logs --tail 40 >&2
    exit 1
  fi
}
start
on_staging /bundle/scripts/smoke.sh /srv/psim

# Keycloak comes later, to a database that has data already.
on_staging /bundle/scripts/install.sh --keycloak /srv/psim
start
on_staging /bundle/scripts/upgrade.sh /srv/psim
# A table that the saved state does not have shows that the way back works.
sql() {
  on_staging "${compose[@]}" exec -T postgres psql --username psim \
    --no-align --tuples-only --command "$1"
}
sql "CREATE TABLE after_upgrade ()"
on_staging sh -c \
  '/bundle/scripts/upgrade.sh --back /srv/psim/backup/*-before-upgrade /srv/psim'
if [[ "$(sql "SELECT to_regclass('after_upgrade') IS NULL")" != t ]]; then
  echo "the database did not go back to the saved state" >&2
  exit 1
fi

on_staging "${compose[@]}" ps \
  --format 'table {{.Service}}\t{{.Image}}\t{{.Status}}'

# Compare the status of a request with the expected one.
expect() { # <status> <path>
  local status
  status="$(curl --silent --insecure --noproxy "$address" --path-as-is \
    --output /dev/null --write-out '%{http_code}' "https://$address$2")"
  if [[ "$status" != "$1" ]]; then
    echo "$2 gave $status and not $1" >&2
    exit 1
  fi
}
# Only the network of the administrators may open the administration.
closed=(/auth/admin/ /auth/realms/master '/auth/realms/master;a=b'
  '/auth/realms//master' /auth/realms/%6Daster /auth/realms/none/../master)
for path in "${closed[@]}"; do
  expect 403 "$path"
done
expect 404 /auth/realms/none
network="$(docker network inspect --format \
  '{{range .IPAM.Config}}{{.Subnet}}{{end}}' "$name")"
on_staging sh -c "echo PSIM_ADMIN_NETWORK=$network >> /srv/psim/psim.env"
start
issuer="$(curl --silent --insecure --noproxy "$address" \
  "https://$address/auth/realms/master/.well-known/openid-configuration" \
  | jq --raw-output .issuer)"
if [[ "$issuer" != "https://$address/auth/realms/master" ]]; then
  echo "Keycloak has the wrong issuer: $issuer" >&2
  exit 1
fi
password="$(on_staging cat /srv/psim/secrets/keycloak_admin_password)"
curl --fail --silent --insecure --noproxy "$address" --output /dev/null \
  --data grant_type=password --data client_id=admin-cli \
  --data username=psim-admin --data-urlencode password@- \
  "https://$address/auth/realms/master/protocol/openid-connect/token" \
  < <(printf %s "$password") || { echo "the administrator cannot log in" >&2; exit 1; }

passwords="$(mktemp --directory)"
"$(dirname "${BASH_SOURCE[0]}")/add_test_identities.sh" "$passwords/test" \
  docker exec --interactive "$name" "${compose[@]}" exec -T keycloak
PSIM_E2E_URL="https://$address" PSIM_E2E_PASSWORD_FILE="$passwords/test" \
  PSIM_E2E_WORKER="docker exec --interactive $name ${compose[*]} exec -T worker" \
  "$@"

# The daily backup, two times, now that there are traces and packs. The second
# one makes new dumps and no new copy, and takes the place of the first one,
# because a day keeps only its newest backup.
back_up() {
  if ! on_staging "${compose[@]}" run --rm backup > /dev/null; then
    on_staging "${compose[@]}" --profile backup logs backup-database >&2
    echo "the backup failed" >&2
    exit 1
  fi
  on_staging sh -c 'cat "$(ls -d /srv/psim/daily-backup/backups/* \
    | tail -n 1)/record.json"' \
    | jq '{databases: (.databases | map(.name)), faults,
        seq: .audit_anchor.seq, new: (.files | map(select(.is_new)) | length)}'
}
first="$(back_up)"
second="$(back_up)"
if ! jq --slurp --exit-status '
    all(.[]; .databases == ["keycloak", "psim"] and .faults == [])
    and .[1].seq > .[0].seq and .[0].new > 0 and .[1].new == 0' \
  <<< "$first $second" > /dev/null; then
  echo "the records of the backups are wrong: $first $second" >&2
  exit 1
fi
# The record is only as good as the dump: read it back.
on_staging sh -c 'cat "$(ls -d /srv/psim/daily-backup/backups/* \
  | tail -n 1)/psim.dump"' \
  | docker exec --interactive "$name" "${compose[@]}" exec -T postgres \
    pg_restore --list | grep 'TABLE DATA public audit_event' > /dev/null
