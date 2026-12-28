#!/usr/bin/env bash
# Install the staging kit on a machine that has only Docker, and run a command
# against it, such as `make e2e`. The machine is a container with its own
# Docker server and no way to the Internet. The script removes it at the end.
#
# Usage: test_staging.sh <directory of the kit> <command> [argument ...]
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <directory of the kit> <command> [argument ...]" >&2
  exit 2
fi
kit="$(realpath "$1")"
shift
# shellcheck source=deploy/versions.env
source "$(dirname "${BASH_SOURCE[0]}")/../../deploy/versions.env"

name="psim-staging-$$"
finish() {
  docker rm --force --volumes "$name" > /dev/null 2>&1 || true
  docker network rm "$name" > /dev/null 2>&1 || true
}
trap finish EXIT
docker network create --internal "$name" > /dev/null
# A Docker server in a container needs these rights. No product container has
# them.
docker run --detach --privileged --name "$name" --network "$name" \
  --env DOCKER_TLS_CERTDIR= --volume "$kit:/kit:ro" "$DOCKER_IMAGE" > /dev/null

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
on_staging sh -c 'cd /kit && sha256sum -c SHA256SUMS'
on_staging docker load --quiet --input /kit/images.tar
on_staging bash /kit/install.sh /srv/psim /kit/images.env "$address"
on_staging sh -c 'cp -R /kit/publish/. /srv/psim/data/publish/'
compose=(docker compose --env-file /srv/psim/psim.env
  --file /kit/compose.yaml)
if ! on_staging "${compose[@]}" up --detach --wait --pull never; then
  on_staging "${compose[@]}" ps --all >&2
  on_staging "${compose[@]}" logs --tail 40 >&2
  exit 1
fi
on_staging "${compose[@]}" ps \
  --format 'table {{.Service}}\t{{.Image}}\t{{.Status}}'

PSIM_E2E_URL="https://$address" "$@"
