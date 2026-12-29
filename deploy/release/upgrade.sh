#!/bin/sh
# Bring an installation to this release (SAD-PSIM-001, figure G2-3): look at
# the server, load the images, let the worker end its job, save the databases,
# then migrate, start and test. Data, secrets, settings and content stay.
#
# Usage: upgrade.sh <directory of the installation>
#        upgrade.sh --back <saved state> <directory of the installation>
#
# With --back, the databases, the settings and the Compose files become again
# what they were in the saved state. All later changes in the databases are
# lost. The old images must still be on the server.
#
# PSIM_DRAIN_SECONDS is the longest time for the job that runs, one hour by
# default. After it, the job starts again in the new version.
set -eu

back=
if [ "${1:-}" = --back ] && [ $# -eq 3 ]; then
  back="$(realpath "$2")"
  shift 2
fi
if [ $# -ne 1 ]; then
  echo "usage: $0 [--back <saved state>] <directory of the installation>" >&2
  exit 2
fi
directory="$(realpath "$1")"
settings="$directory/psim.env"
release="$(cd "$(dirname "$0")/.." && pwd)"
if [ ! -f "$directory/compose/compose.yaml" ]; then
  echo "no installation of 0.2 or later in $directory, use install.sh" >&2
  exit 1
fi
compose() {
  docker compose --env-file "$settings" "$@"
}

if [ -n "$back" ]; then
  if [ ! -f "$back/psim.env" ] || [ ! -f "$back/psim.dump" ]; then
    echo "$back is not a saved state" >&2
    exit 1
  fi
  compose down
  cp "$back/psim.env" "$settings"
  rm -r "$directory/compose"
  cp -R "$back/compose" "$directory/compose"
  compose up --detach --wait --pull never postgres
  for file in "$back"/*.dump; do
    database="$(basename "$file" .dump)"
    # psql runs in the database `postgres`, because it drops the others.
    compose exec -T postgres psql --username psim --quiet postgres \
      --command "DROP DATABASE IF EXISTS $database"
    compose exec -T postgres pg_restore --username psim --exit-on-error \
      --create --dbname postgres < "$file"
  done
  compose up --detach --wait --pull never
  exec "$release/scripts/smoke.sh" "$directory"
fi

"$release/scripts/preflight.sh" "$directory"
for file in "$release"/images/*.tar; do
  docker load --quiet --input "$file"
done

# Without the API there is no new job, and no change after the copy.
compose stop api
compose stop --timeout "${PSIM_DRAIN_SECONDS:-3600}" worker
if [ -f "$directory/compose/compose.keycloak.yaml" ]; then
  compose stop keycloak
fi

saved="$directory/backup/$(date -u +%Y%m%dT%H%M%SZ)-before-upgrade"
mkdir -p "$directory/backup"
chmod 0700 "$directory/backup"
mkdir "$saved"
cp -R "$settings" "$directory/compose" "$saved/"
# The database runs in all states of the upgrade that come before this line.
compose up --detach --wait --pull never postgres
for database in $(compose exec -T postgres psql --username psim --no-align \
  --tuples-only --command \
  "SELECT datname FROM pg_database WHERE datname IN ('psim', 'keycloak')"); do
  compose exec -T postgres pg_dump --username psim --format custom \
    "$database" > "$saved/$database.dump.part"
  mv "$saved/$database.dump.part" "$saved/$database.dump"
done
echo "the old state is in $saved" >&2

if "$release/scripts/install.sh" "$directory" \
  && compose up --detach --wait --pull never --remove-orphans \
  && "$release/scripts/smoke.sh" "$directory"; then
  echo "the upgrade is complete" >&2
else
  echo "the upgrade failed. To go back:" \
    "$0 --back $saved $directory" >&2
  exit 1
fi
