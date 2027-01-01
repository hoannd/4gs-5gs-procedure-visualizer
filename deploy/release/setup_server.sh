#!/bin/sh
# Bring a server to this release with one command. An empty server gets Docker,
# PSIM with Keycloak, the first user and a backup each night. A server with an
# older release gets the upgrade. A second run with the same release keeps the
# data, and repairs what is absent.
#
# Usage: setup_server.sh --host <name or IP address> [option ...]
#        setup_server.sh [option ...]      (the server has PSIM already)
#
#   --user <login>             The first user, with all five roles.
#   --admin-network <network>  Who may open the administration of Keycloak,
#                              such as 192.168.1.0/24. By default nobody.
#   --backup-dir <directory>   The place of the backups, on another disk.
#   --certificate <file> and --key <file>
#                              The TLS certificate of the organization. Without
#                              them, PSIM makes one that it signs itself.
#   --packages <directory>     Docker for a server without Internet.
#   --worker-memory <number>g  The most memory for the worker.
#   --directory <directory>    The place of PSIM, /srv/psim by default.
#   --keep-content             An upgrade does not show the new content.
set -eu

release="$(cd "$(dirname "$0")/.." && pwd)"
scripts="$release/scripts"
usage() {
  sed -n '/^# Usage/,/^$/s/^# \{0,1\}//p' "$0" | sed '/^set -eu/,$d' >&2
  exit 2
}
stop() {
  echo "STOP: $*" >&2
  exit 1
}
step() {
  echo
  echo "=== $*"
}

host=
directory=/srv/psim
user=
admin_network=
backup_dir=
certificate=
key=
packages=
worker_memory=
keep_content=false
while [ $# -gt 0 ]; do
  if [ "$1" = --keep-content ]; then
    keep_content=true
    shift
    continue
  fi
  [ $# -ge 2 ] || usage
  case "$1" in
    --host) host="$2" ;;
    --directory) directory="$2" ;;
    --user) user="$2" ;;
    --admin-network) admin_network="$2" ;;
    --backup-dir) backup_dir="$2" ;;
    --certificate) certificate="$(realpath "$2")" ;;
    --key) key="$(realpath "$2")" ;;
    --packages) packages="$(realpath "$2")" ;;
    --worker-memory) worker_memory="$2" ;;
    *) usage ;;
  esac
  shift 2
done
[ "$(id -u)" = 0 ] || stop "run this script with sudo"
case "$directory$backup_dir" in
  *[!A-Za-z0-9/._-]*) stop "a directory has a letter that is not allowed" ;;
esac
for path in "$directory" "${backup_dir:-/}"; do
  case "$path" in
    /*) ;;
    *) stop "write the whole path of $path, from /" ;;
  esac
done
case "${certificate:+c}${key:+k}" in
  '' | ck) ;;
  *) stop "--certificate and --key belong together" ;;
esac

settings="$directory/psim.env"
setting() { # <name>
  if [ -f "$settings" ]; then
    sed -n "s/^$1=//p" "$settings" | tail -n 1
  fi
}
set_value() { # <name> <value>
  sed -i "/^$1=/d" "$settings"
  echo "$1=$2" >> "$settings"
}
compose() {
  docker compose --env-file "$settings" "$@"
}

# What is there decides what to do.
image="$(sed -n 's/^PSIM_API_IMAGE=//p' "$release/env/images.env")"
installed="$(setting PSIM_API_IMAGE)"
url="$(setting PSIM_PUBLIC_URL)"
if [ -z "$installed" ]; then
  work=installation
  [ -n "$host" ] || stop "a new installation needs --host"
elif [ "$installed" = "$image" ]; then
  work=repair
else
  work=upgrade
fi
if [ -n "$url" ]; then
  old_host="${url#https://}"
  [ -z "$host" ] || [ "$host" = "$old_host" ] \
    || stop "PSIM has the name $old_host. Keycloak keeps it in its data, so" \
      "this script does not change it."
  host="$old_host"
fi
case "$host" in
  *[!A-Za-z0-9.-]*) stop "$host is not a host name or an IPv4 address" ;;
esac
echo "$work of PSIM for https://$host in $directory"

step "1. Compare the files with their checksums"
(cd "$release" && sha256sum --check --quiet CHECKSUMS.sha256) \
  || stop "the copy of the release is not complete, copy it again"
echo "all files are right"

step "2. Docker"
if [ -n "$packages" ]; then
  "$scripts/prepare_server.sh" --packages "$packages"
else
  "$scripts/prepare_server.sh"
fi

memory_gb="$(awk '/^MemTotal/ {print int($2 / 1048576)}' /proc/meminfo)"
if [ -z "$worker_memory" ] && [ -z "$(setting PSIM_WORKER_MEMORY)" ]; then
  # The limits of the other containers are 4.5 GB together, and the system
  # needs some too. The worker needs 4 GB for each process.
  free_gb=$((memory_gb - 6))
  [ "$free_gb" -ge 4 ] \
    || stop "$memory_gb GB memory are not enough, PSIM needs 10 GB or more"
  [ "$free_gb" -le 24 ] || free_gb=24
  worker_memory="${free_gb}g"
fi
own() {
  chown "$(setting PSIM_UID):$(setting PSIM_GID)" "$@"
}
apply_settings() {
  [ -z "$worker_memory" ] || set_value PSIM_WORKER_MEMORY "$worker_memory"
  [ -z "$admin_network" ] || set_value PSIM_ADMIN_NETWORK "$admin_network"
  if [ -n "$backup_dir" ]; then
    mkdir -p "$backup_dir"
    own "$backup_dir"
    chmod 0700 "$backup_dir"
    set_value PSIM_BACKUP_DIR "$backup_dir"
  fi
  if [ -n "$certificate" ]; then
    cp "$certificate" "$directory/secrets/tls_certificate"
    cp "$key" "$directory/secrets/tls_key"
    chmod 0444 "$directory/secrets/tls_certificate" "$directory/secrets/tls_key"
  fi
}

step "3. PSIM"
if [ "$work" = upgrade ]; then
  apply_settings
  "$scripts/upgrade.sh" "$directory"
else
  "$scripts/preflight.sh" "$directory"
  for file in "$release"/images/*.tar; do
    docker load --quiet --input "$file"
  done
  "$scripts/install.sh" --keycloak "$directory" "$host"
  apply_settings
  echo "PSIM starts now, this takes a few minutes"
  compose up --detach --wait --pull never --remove-orphans
fi
# A container keeps the certificate that it had at its start.
compose --progress quiet restart proxy
compose --progress quiet up --detach --wait --pull never

step "4. Content"
revision="$(sed -n 's/^ *"content_rev": "\(.*\)",*$/\1/p' \
  "$release/manifest.json")"
publish="$directory/data/publish"
if grep -q "\"$revision\"" "$publish/current.json"; then
  echo "the viewers see the content $revision"
elif [ "$keep_content" = true ]; then
  echo "the older content stays"
else
  for part in scenario spec; do
    if [ ! -d "$publish/$part/$revision" ]; then
      cp -R "$release/content/$part/$revision" "$publish/$part/$revision.new"
      own -R "$publish/$part/$revision.new"
      mv "$publish/$part/$revision.new" "$publish/$part/$revision"
    fi
  done
  compose exec -T worker psim content activate "$revision" \
    --by="${user:-${SUDO_USER:-root}}"
fi

step "5. Test"
"$scripts/smoke.sh" "$directory"

step "6. Backup each night at 02:00"
if [ -d /run/systemd/system ]; then
  "$scripts/schedule_backup.sh" "$directory"
else
  echo "warn   this server has no systemd: run the backup in another way"
fi
compose run --rm -T backup
backup_place="$(setting PSIM_BACKUP_DIR)"
if [ -z "$backup_place" ]; then
  echo "warn   the backups are on the disk of the data. Run this script again" \
    "with --backup-dir when there is another disk."
fi

if [ -n "$user" ]; then
  step "7. The first user"
  "$scripts/add_user.sh" "$directory" "$user" \
    viewer content_author trace_custodian reviewer admin
fi

step "PSIM is ready"
echo "Address:            https://$host/"
echo "Administration:     https://$host/auth/admin/, user psim-admin"
echo "Its password:       $directory/secrets/keycloak_admin_password"
echo "Settings:           $settings"
echo "Backups:            ${backup_place:-$directory/daily-backup}"
echo "Certificate ends:   $(openssl x509 -noout -enddate \
  -in "$directory/secrets/tls_certificate" | cut -d= -f2)"
