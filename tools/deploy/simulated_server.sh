# shellcheck shell=bash
# Functions of the tests that install a bundle. A server is a container with
# its own Docker server and no way to the Internet. Source this file after
# `set -euo pipefail`, and call `remove_server` at the end of the script.

# shellcheck source=deploy/versions.env
source "$(dirname "${BASH_SOURCE[0]}")/../../deploy/versions.env"

server="psim-server-$$"
# The command for the installation on the server.
compose=(docker compose --env-file /srv/psim/psim.env)

# Start an empty server that sees the bundle in /bundle. The options go to
# `docker run`. The network is there already when it is the second server.
start_server() { # <bundle> [option ...]
  local bundle="$1"
  shift
  docker network inspect "$server" > /dev/null 2>&1 \
    || docker network create --internal "$server" > /dev/null
  # A Docker server in a container needs these rights. No product container
  # has them.
  docker run --detach --privileged --name "$server" --network "$server" \
    --env DOCKER_TLS_CERTDIR= --volume "$bundle:/bundle:ro" "$@" \
    "$DOCKER_IMAGE" > /dev/null
  for _ in {1..60}; do
    on_server docker info > /dev/null 2>&1 && break
    sleep 1
  done
  if on_server docker pull --quiet hello-world > /dev/null 2>&1; then
    echo "the server reaches the Internet, the test proves nothing" >&2
    exit 1
  fi
}

remove_server() {
  docker rm --force --volumes "$server" > /dev/null 2>&1 || true
}

remove_network() {
  docker network rm "$server" > /dev/null 2>&1 || true
}

on_server() {
  docker exec "$server" "$@"
}

print_address() {
  docker inspect --format \
    '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' "$server"
}

# Steps 1 to 4 of table 2 in deploy/README.md.
install_bundle() { # [option of install.sh ...]
  on_server sh -c 'cd /bundle && sha256sum -c CHECKSUMS.sha256 > /dev/null'
  on_server /bundle/scripts/preflight.sh /srv/psim
  on_server sh -c \
    'for file in /bundle/images/*.tar; do docker load --quiet --input "$file"; done'
  on_server /bundle/scripts/install.sh "$@" /srv/psim "$(print_address)"
}

start_psim() {
  if ! on_server "${compose[@]}" up --detach --wait --pull never; then
    on_server "${compose[@]}" ps --all >&2
    on_server "${compose[@]}" logs --tail 40 >&2
    exit 1
  fi
}

back_up() {
  if ! on_server "${compose[@]}" run --rm backup; then
    on_server "${compose[@]}" --profile backup logs backup-database >&2
    echo "the backup failed" >&2
    exit 1
  fi
}

# Run a test such as `make e2e` against the server.
run_e2e() { # <password file> <command> [argument ...]
  local password_file="$1"
  shift
  PSIM_E2E_URL="https://$(print_address)" \
    PSIM_E2E_PASSWORD_FILE="$password_file" \
    PSIM_E2E_WORKER="docker exec --interactive $server ${compose[*]} exec -T worker" \
    PSIM_E2E_OWNER="docker exec --interactive $server ${compose[*]} run --rm -T restore" \
    "$@"
}
