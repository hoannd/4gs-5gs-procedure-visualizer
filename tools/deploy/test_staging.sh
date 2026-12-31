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
# shellcheck source=tools/deploy/simulated_server.sh
source "$(dirname "${BASH_SOURCE[0]}")/simulated_server.sh"

finish() {
  remove_server
  remove_network
  rm --recursive --force "${passwords:-}"
}
trap finish EXIT
start_server "$bundle"
address="$(print_address)"
# shellcheck disable=SC2119 # no option here
install_bundle
start_psim
on_server /bundle/scripts/smoke.sh /srv/psim

# Keycloak comes later, to a database that has data already.
on_server /bundle/scripts/install.sh --keycloak /srv/psim
start_psim
on_server /bundle/scripts/upgrade.sh /srv/psim
# A table that the saved state does not have shows that the way back works.
sql() {
  on_server "${compose[@]}" exec -T postgres psql --username psim \
    --no-align --tuples-only --command "$1"
}
sql "CREATE TABLE after_upgrade ()"
on_server sh -c \
  '/bundle/scripts/upgrade.sh --back /srv/psim/backup/*-before-upgrade /srv/psim'
if [[ "$(sql "SELECT to_regclass('after_upgrade') IS NULL")" != t ]]; then
  echo "the database did not go back to the saved state" >&2
  exit 1
fi

on_server "${compose[@]}" ps \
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
  '{{range .IPAM.Config}}{{.Subnet}}{{end}}' "$server")"
on_server sh -c "echo PSIM_ADMIN_NETWORK=$network >> /srv/psim/psim.env"
start_psim
issuer="$(curl --silent --insecure --noproxy "$address" \
  "https://$address/auth/realms/master/.well-known/openid-configuration" \
  | jq --raw-output .issuer)"
if [[ "$issuer" != "https://$address/auth/realms/master" ]]; then
  echo "Keycloak has the wrong issuer: $issuer" >&2
  exit 1
fi
password="$(on_server cat /srv/psim/secrets/keycloak_admin_password)"
curl --fail --silent --insecure --noproxy "$address" --output /dev/null \
  --data grant_type=password --data client_id=admin-cli \
  --data username=psim-admin --data-urlencode password@- \
  "https://$address/auth/realms/master/protocol/openid-connect/token" \
  < <(printf %s "$password") || { echo "the administrator cannot log in" >&2; exit 1; }

passwords="$(mktemp --directory)"
"$(dirname "${BASH_SOURCE[0]}")/add_test_identities.sh" "$passwords/test" \
  docker exec --interactive "$server" "${compose[@]}" exec -T keycloak
run_e2e "$passwords/test" "$@"

# The daily backup, two times, now that there are traces and packs. The second
# one makes new dumps and no new copy, and takes the place of the first one,
# because a day keeps only its newest backup.
save_and_read() {
  back_up > /dev/null
  on_server sh -c 'cat "$(ls -d /srv/psim/daily-backup/backups/* \
    | tail -n 1)/record.json"' \
    | jq '{databases: (.databases | map(.name)), faults,
        seq: .audit_anchor.seq, new: (.files | map(select(.is_new)) | length)}'
}
first="$(save_and_read)"
second="$(save_and_read)"
if ! jq --slurp --exit-status '
    all(.[]; .databases == ["keycloak", "psim"] and .faults == [])
    and .[1].seq > .[0].seq and .[0].new > 0 and .[1].new == 0' \
  <<< "$first $second" > /dev/null; then
  echo "the records of the backups are wrong: $first $second" >&2
  exit 1
fi
