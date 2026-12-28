#!/usr/bin/env bash
# Make the directory of an installation: the data directories, the secrets and
# the file psim.env. A second run keeps all that is there and adds what is
# missing, so it is safe before each update.
#
# Usage: install.sh <directory> <file with the names of the images> [host]
#
# With a host name or an IP address, the script also makes a certificate for
# it, signed by itself. Replace secrets/tls_certificate and secrets/tls_key by
# those of the organization.
set -euo pipefail

if [[ $# -lt 2 || $# -gt 3 ]]; then
  echo "usage: $0 <directory> <file with the names of the images> [host]" >&2
  exit 2
fi
images="$(realpath "$2")"
host="${3:-}"
mkdir -p "$1"
directory="$(realpath "$1")"

uid="$(id -u)"
gid="$(id -g)"
if [[ "$uid" == 0 ]]; then
  # No container runs as root. This is the account of the images.
  uid=10001
  gid=10001
fi

data="$directory/data"
mkdir -p "$data"/vault/incoming "$data"/{evidence,keys,packs,publish}
chmod 0750 "$data" "$data"/{evidence,keys,packs,publish,vault} \
  "$data/vault/incoming"
if [[ "$(id -u)" == 0 ]]; then
  chown "$uid:$gid" "$data" "$data"/{evidence,keys,packs,publish,vault} \
    "$data/vault/incoming"
fi

# The containers have different accounts and must all read their secrets, so
# the files are open and the directory is closed.
secrets="$directory/secrets"
mkdir -p "$secrets"
chmod 0700 "$secrets"
if [[ ! -s "$secrets/database_password" ]]; then
  openssl rand -hex 32 > "$secrets/database_password"
fi
if [[ -n "$host" && ! -s "$secrets/tls_key" ]]; then
  kind=DNS
  [[ "$host" =~ ^[0-9.]+$|: ]] && kind=IP
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
    -days 90 -subj "/CN=PSIM" -addext "subjectAltName=$kind:$host" \
    -keyout "$secrets/tls_key" -out "$secrets/tls_certificate" 2> /dev/null
fi
chmod 0444 "$secrets"/*

# The settings of the operator stay. Only the names of the images change.
settings="$directory/psim.env"
touch "$settings"
set_value() { # <name> <value> [keep]
  if grep -q "^$1=" "$settings"; then
    [[ "${3:-}" == keep ]] && return
    sed -i "/^$1=/d" "$settings"
  fi
  echo "$1=$2" >> "$settings"
}
set_value PSIM_INSTALL_DIR "$directory"
set_value PSIM_UID "$uid"
set_value PSIM_GID "$gid"
while IFS='=' read -r name value; do
  case "$name" in
    PSIM_API_IMAGE | PSIM_WORKER_IMAGE | PSIM_PROXY_IMAGE | POSTGRES_IMAGE)
      set_value "$name" "$value"
      ;;
  esac
done < "$images"
if [[ -n "$host" ]]; then
  set_value PSIM_PUBLIC_URL "https://$host" keep
fi
echo "$directory is ready, the settings are in $settings" >&2
