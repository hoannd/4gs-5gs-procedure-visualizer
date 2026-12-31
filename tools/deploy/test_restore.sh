#!/usr/bin/env bash
# Lose a server and restore its backup to an empty one, as the runbook
# GUIDE-PSIM-002 tells. The first server gets traces and packs from a command
# such as `make e2e`, and makes a backup on its own disk. Then it is gone. The
# second one has the same address and nothing else. At the end, the command
# must pass there too.
#
# Usage: test_restore.sh <bundle> <command> [argument ...]
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <bundle> <command> [argument ...]" >&2
  exit 2
fi
bundle="$(realpath "$1")"
shift
# shellcheck source=tools/deploy/simulated_server.sh
source "$(dirname "${BASH_SOURCE[0]}")/simulated_server.sh"

scratch="$(mktemp --directory)"
disk="$server-backup"
finish() {
  remove_server
  remove_network
  docker volume rm "$disk" > /dev/null 2>&1 || true
  rm --recursive --force "$scratch"
}
trap finish EXIT

# The users open the same address after the restoration. Docker gives a fixed
# address only in a network with a subnet that somebody chose.
docker network create --internal --subnet 10.213.77.0/29 "$server" > /dev/null
docker volume create "$disk" > /dev/null
start_with_disk() {
  start_server "$bundle" --ip 10.213.77.2 --volume "$disk:/mnt/backup"
  install_bundle --keycloak
  on_server install -d -m 0700 -o 10001 -g 10001 /mnt/backup/psim
  on_server sh -c \
    'echo PSIM_BACKUP_DIR=/mnt/backup/psim >> /srv/psim/psim.env'
}

# What must be the same on both servers: the traces, the packs, the published
# files, and what the database says about them.
describe_data() {
  on_server sh -c 'cd /srv/psim/data && find vault packs publish -type f \
    ! -path "*/.*" ! -path "vault/incoming/*" -exec sha256sum {} + | sort -k 2'
  for table in trace evidence_pack binding trace_person reviewer_account; do
    ask_database "SELECT '$table', count(*),
      md5(string_agg(t::text, '' ORDER BY t::text)) FROM $table t"
  done
}

ask_database() { # <query>
  on_server "${compose[@]}" exec -T postgres psql --username psim \
    --no-align --tuples-only --field-separator ' ' --command "$1"
}

on_worker() {
  on_server "${compose[@]}" exec -T worker "$@"
}

# The test in a browser withdraws its pack at the end. Publish its bindings
# again, with a label, because only the published index knows the label.
publish_with_label() {
  local instance revision preparer approver pack check step
  local -a answers=()
  read -r instance revision preparer approver < <(ask_database \
    "SELECT instance_id, content_rev, prepared_by, approved_by
      FROM evidence_pack ORDER BY approved_at DESC LIMIT 1")
  on_worker psim review submit "$instance" --content-rev "$revision" \
    --by "$preparer"
  # The names of the questions start a line, and the facts have two spaces.
  while read -r check; do
    answers+=(--check "$check")
  done < <(on_worker psim review show "$instance" --content-rev "$revision" \
    --by "$approver" | sed -n '2,$s/^\([a-z_]*\): .*/\1/p')
  while read -r step; do
    answers+=(--confirm "$step")
  done < <(on_worker psim review show "$instance" --content-rev "$revision" \
    --by "$approver" | sed -n '/^weak_bindings: /,/^roles: /s/^  \([^:]*\): .*/\1/p')
  pack="$(on_worker psim review approve "$instance" \
    --content-rev "$revision" --by "$approver" "${answers[@]}")"
  on_worker psim publish "$pack" --by "$approver" --label "Before the loss"
}

start_with_disk
start_psim
"$(dirname "${BASH_SOURCE[0]}")/add_test_identities.sh" "$scratch/password" \
  docker exec --interactive "$server" "${compose[@]}" exec -T keycloak
run_e2e "$scratch/password" "$@"
publish_with_label
read -r backup anchor < <(back_up)
describe_data > "$scratch/before"
if ! grep --quiet ' publish/evidence/ep-' "$scratch/before"; then
  echo "the first server shows no pack, the test proves nothing" >&2
  exit 1
fi
remove_server

start_with_disk
restore=(/bundle/scripts/restore.sh)
on_server "${restore[@]}" --anchor "$anchor" /srv/psim
describe_data > "$scratch/after"
diff "$scratch/before" "$scratch/after"

# A second run must not touch the data of the people who work there now.
if on_server "${restore[@]}" --backup "$backup" /srv/psim; then
  echo "restore.sh replaced a database that has data" >&2
  exit 1
fi
on_server /bundle/scripts/smoke.sh /srv/psim
# Section 6 of the runbook: a new administrator, for a lost password.
on_server "${compose[@]}" stop keycloak
# shellcheck disable=SC2016 # the container expands these
on_server "${compose[@]}" run --rm --entrypoint sh keycloak -c '
  unset KC_BOOTSTRAP_ADMIN_USERNAME
  export KC_DB_PASSWORD="$(cat /run/secrets/keycloak_database_password)"
  export NEW_PASSWORD="$(cat /run/secrets/keycloak_admin_password)"
  exec /opt/keycloak/bin/kc.sh bootstrap-admin user --optimized \
    --username psim-recovery --password:env NEW_PASSWORD --no-prompt'
start_psim
# shellcheck disable=SC2016
on_server "${compose[@]}" exec -T keycloak sh -c '
  /opt/keycloak/bin/kcadm.sh config credentials --config /tmp/kcadm.config \
    --server http://localhost:8080/auth --realm master --user psim-recovery \
    --password "$(cat /run/secrets/keycloak_admin_password)"'
# The test users come from the backup of Keycloak. The traces that are there
# already go through the pipeline again, because no backup has its results.
run_e2e "$scratch/password" "$@"
back_up
on_worker psim backup-age
echo "the backup $backup works on an empty server" >&2
