#!/bin/sh
# Bring a daily backup to a new server (SAD-PSIM-001, figure G2-2): copy the
# traces and the packs, load the databases, check that all parts fit, show the
# published packs again, start and test. First run install.sh, and set
# PSIM_BACKUP_DIR in psim.env.
#
# Usage: restore.sh [--backup <name>] [--anchor <seq>:<hash>] <directory>
#        restore.sh --check --backup <name> [--anchor <seq>:<hash>] <directory>
#
#   --backup  Name of the backup. The default is the newest one.
#   --anchor  The end of the audit log, from the copy outside the server.
#   --check   The databases are loaded already: only check, start and test.
#             Use it after the repair of a fault.
#
# The script never replaces a database that has data of PSIM. It replaces the
# users of Keycloak by those of the backup.
set -eu

usage() {
  sed -n '/^# Usage/,/^$/s/^# \{0,1\}//p' "$0" | sed '/^$/,$d' >&2
  exit 2
}
backup=
anchor=
check=false
while [ $# -gt 0 ]; do
  case "$1" in
    --backup | --anchor)
      [ $# -ge 2 ] || usage
      case "$1" in
        --backup) backup="$2" ;;
        --anchor) anchor="$2" ;;
      esac
      shift
      ;;
    --check) check=true ;;
    -*) usage ;;
    *) break ;;
  esac
  shift
done
if [ $# -ne 1 ] || { [ "$check" = true ] && [ -z "$backup" ]; }; then
  usage
fi
release="$(cd "$(dirname "$0")/.." && pwd)"
directory="$(realpath "$1")"
settings="$directory/psim.env"
if [ ! -f "$settings" ]; then
  echo "no installation in $directory, run install.sh first" >&2
  exit 1
fi
person="${SUDO_USER:-$(id -un)}"
compose() {
  docker compose --env-file "$settings" "$@"
}
sql() { # <database> <statement>
  compose exec -T postgres psql --username psim --no-psqlrc --no-align \
    --tuples-only --set ON_ERROR_STOP=1 --dbname "$1" --command "$2"
}

services="$(compose config --services)"
if [ "$check" = true ] && [ -n "$(compose ps --quiet proxy api worker)" ]; then
  echo "PSIM runs already. Stop it first: docker compose --env-file" \
    "$settings stop proxy api worker" >&2
  exit 1
fi
compose up --detach --wait --pull never postgres

if [ "$check" = false ]; then
  used=f
  if [ -n "$(sql psim "SELECT to_regclass('audit_event')")" ]; then
    used="$(sql psim "SELECT EXISTS (SELECT FROM audit_event)
      OR EXISTS (SELECT FROM trace)")"
  fi
  if [ "$used" != f ]; then
    echo "The database has data already, so nothing was changed. Restore to an" \
      "empty server. To go on after a fault, use --check." >&2
    exit 1
  fi
  # shellcheck disable=SC2046 # one word for each service
  compose stop $(echo "$services" | grep -vx postgres)

  # It checks the dumps first, and it needs no database.
  set --
  if [ -n "$backup" ]; then
    set -- --backup "$backup"
  fi
  backup="$(compose run --rm -T restore psim restore files /backup "$@")"
  place="$(sed -n 's/^PSIM_BACKUP_DIR=//p' "$settings" | tail -n 1)"
  place="${place:-$directory/daily-backup}/backups/$backup"
  has_keycloak=false
  if echo "$services" | grep -qx keycloak; then
    has_keycloak=true
  fi
  if [ -f "$place/keycloak.dump" ] && [ "$has_keycloak" = false ]; then
    echo "The backup has the users of Keycloak. Run install.sh --keycloak" \
      "$directory, and then this script again." >&2
    exit 1
  fi

  load() { # <database>, which gets the owner of the same name
    sql postgres "DROP DATABASE IF EXISTS $1 WITH (FORCE)" > /dev/null
    sql postgres "CREATE DATABASE $1 OWNER $1" > /dev/null
    # All or nothing, so a database with data is complete. The accounts of the
    # API and the worker do not exist yet: `migrate` makes them, with their
    # rights and the new passwords.
    compose exec -T postgres pg_restore --username psim --single-transaction \
      --no-privileges \
      --dbname "$1" < "$place/$1.dump"
    echo "the database $1 is loaded" >&2
  }
  if [ -f "$place/keycloak.dump" ]; then
    # This service makes the account that owns the database.
    compose run --rm -T keycloak-database
    load keycloak
  fi
  # The last one: this script does not start again when it has data.
  load psim
fi

# The backup can come from an older version of PSIM.
compose run --rm -T migrate
set -- --backup "$backup" "--by=$person"
if [ -n "$anchor" ]; then
  set -- "$@" --anchor "$anchor"
fi
if ! compose run --rm -T restore psim restore check /backup "$@"; then
  {
    echo "PSIM is not started. Read the lines above, and then choose:"
    echo "- after a repair: $0 --check --backup $backup $directory"
    echo "- to open in spite of them: docker compose --env-file $settings" \
      "up --detach --wait"
  } >&2
  exit 1
fi
compose up --detach --wait --pull never
"$release/scripts/smoke.sh" "$directory"
echo "the backup $backup is restored. Make a new backup now, and read the" \
  "runbook for the parts that no backup has." >&2
