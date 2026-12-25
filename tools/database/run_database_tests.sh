#!/usr/bin/env bash
# Run the tests that need PostgreSQL. The script starts a server in a
# container and removes it at the end. With PSIM_TEST_DATABASE_URL set, it
# uses that server. Each test session makes its own databases there.
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/../.."

if [[ -z "${PSIM_TEST_DATABASE_URL:-}" ]]; then
  # shellcheck source=deploy/versions.env
  source deploy/versions.env
  container="$(docker run --detach --rm --publish 127.0.0.1::5432 \
    --env POSTGRES_HOST_AUTH_METHOD=trust --tmpfs /var/lib/postgresql \
    "$POSTGRES_IMAGE")"
  trap 'docker stop --time 1 "$container" > /dev/null' EXIT
  # The server listens on TCP only after it made its first database.
  ready=no
  for _ in {1..60}; do
    if docker exec "$container" pg_isready --quiet --host 127.0.0.1; then
      ready=yes
      break
    fi
    sleep 1
  done
  if [[ "$ready" == no ]]; then
    docker logs "$container" >&2
    echo "PostgreSQL did not start in 60 seconds" >&2
    exit 1
  fi
  address="$(docker port "$container" 5432/tcp)"
  export PSIM_TEST_DATABASE_URL="postgresql://postgres@$address/postgres"
fi

uv run --locked pytest packages/psim_adapters/test/database \
  packages/psim_cli/test/database "$@"
