#!/usr/bin/env bash
# Run `setup_server.sh` of a bundle on a new Ubuntu server without Docker and
# without Internet, and run it a second time. The server is a container with
# its own systemd. The script removes it at the end.
#
# Usage: test_setup.sh <bundle> <docker packages> [newer bundle]
#
# With a newer bundle, the second run is the upgrade to it.
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "usage: $0 <bundle> <docker packages> [newer bundle]" >&2
  exit 2
fi
bundle="$(realpath "$1")"
packages="$(realpath "$2")"
newer="$(realpath "${3:-$1}")"
# shellcheck source=tools/deploy/simulated_server.sh
source "$(dirname "${BASH_SOURCE[0]}")/simulated_server.sh"
trap 'remove_server; remove_network' EXIT

# `docker exec` starts a program in the top cgroup of the server. With cgroup
# v2, systemd then cannot give the limits of memory and of processes to Docker.
# So each program first goes to the cgroup of systemd itself.
on_server() {
  # shellcheck disable=SC2016 # the shell on the server reads this
  docker exec "$server" sh -c '
    place=/sys/fs/cgroup/init.scope/cgroup.procs
    until [ ! -f /sys/fs/cgroup/cgroup.controllers ] || [ -f "$place" ]; do
      sleep 0.1
    done
    if [ -f "$place" ]; then echo $$ > "$place"; fi
    exec "$@"' on_server "$@"
}

# An Ubuntu server has these programs, and the image does not.
# shellcheck disable=SC2086 # BUILD_FLAGS can have several words
docker build ${BUILD_FLAGS:-} --quiet --tag psim-test-ubuntu - > /dev/null << DOCKERFILE
FROM $UBUNTU_IMAGE
RUN apt-get update && apt-get install --yes --no-install-recommends \
  systemd systemd-sysv python3
DOCKERFILE

docker network create --internal "$server" > /dev/null
# Each volume is a disk of its own. Docker cannot use the disk of a container.
docker run --detach --privileged --cgroupns private --name "$server" \
  --network "$server" --tmpfs /run --volume /var/lib/docker \
  --volume /var/lib/containerd --volume /mnt/backup \
  --volume "$bundle:/bundle:ro" --volume "$newer:/newer:ro" \
  --volume "$packages:/packages:ro" psim-test-ubuntu /sbin/init > /dev/null
on_server sh -c 'until systemctl is-system-running 2> /dev/null \
  | grep -qE "running|degraded"; do sleep 1; done'
# Docker needs these two controllers, so stop here when they are absent.
on_server sh -c '[ ! -f /sys/fs/cgroup/cgroup.controllers ] \
  || { grep memory /sys/fs/cgroup/cgroup.subtree_control | grep -q pids; }' \
  || { echo "the simulated server has no limits for Docker" >&2; exit 1; }
if on_server sh -c 'command -v docker'; then
  echo "the server has Docker already, the test proves nothing" >&2
  exit 1
fi

address="$(print_address)"
network="$(docker network inspect --format \
  '{{range .IPAM.Config}}{{.Subnet}}{{end}}' "$server")"
output="$(on_server /bundle/scripts/setup_server.sh --host "$address" \
  --packages /packages --admin-network "$network" \
  --backup-dir /mnt/backup/psim --user first.user | tee >(cat >&2))"
grep --quiet '^First password: [0-9a-f]\{20\}$' <<< "$output"

expect() { # <text> <command> [argument ...]
  local text="$1" answer
  shift
  answer="$(on_server "$@" 2>&1 || true)"
  if ! grep --quiet --fixed-strings -- "$text" <<< "$answer"; then
    echo "$* gave no '$text' but: $answer" >&2
    exit 1
  fi
}
count_backups() {
  on_server sh -c 'cat /mnt/backup/psim/backups/*/record.json | grep -c "\"psim\""'
}
expect enabled systemctl is-enabled psim-backup.timer
expect active systemctl is-active psim-backup.timer
on_server systemctl start psim-backup.service
[[ "$(count_backups)" -ge 1 ]]
secret="$(on_server sha256sum /srv/psim/secrets/database_password)"

# The second run keeps the secrets, the settings and the user.
output="$(on_server /newer/scripts/setup_server.sh --user first.user \
  | tee >(cat >&2))"
grep --quiet 'first.user is there already' <<< "$output"
[[ "$(on_server sha256sum /srv/psim/secrets/database_password)" == "$secret" ]]
expect "PSIM_ADMIN_NETWORK=$network" cat /srv/psim/psim.env
expect "$(sed -n 's/^PSIM_API_IMAGE=//p' "$newer/env/images.env")" \
  cat /srv/psim/psim.env
expect "$(jq --raw-output .content_rev "$newer/manifest.json")" \
  cat /srv/psim/data/publish/current.json
expect 'does not change it' \
  /newer/scripts/setup_server.sh --host other.example.org

echo "setup_server.sh works" >&2
