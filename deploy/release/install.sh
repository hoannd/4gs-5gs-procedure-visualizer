#!/bin/sh
# Make the directory of an installation: the data directories, the secrets,
# the Compose files and the settings in psim.env. A second run keeps the data,
# the secrets and the settings, so it is safe before each update. The script
# needs no bash, because a small server may not have it.
#
# Usage: install.sh [--keycloak] [--url <address>] [--images <file>]
#          [--content <directory>] <directory> [host]
#
#   --keycloak  Also run Keycloak, for an organization that has no OIDC server.
#               Later runs keep this choice.
#   --url       The address that the users open, when it is not
#               https://<host>.
#   --images    File with the names of the images. The default is
#               env/images.env of the release.
#   --content   Publish this content. Without the option, only a new
#               installation gets the content of the release.
#
# With a host name or an IP address, the script also makes a certificate for
# it, signed by itself. Replace secrets/tls_certificate and secrets/tls_key by
# those of the organization.
set -eu

release="$(cd "$(dirname "$0")/.." && pwd)"
usage() {
  sed -n '/^# Usage/,/^$/s/^# \{0,1\}//p' "$0" | sed '/^$/,$d' >&2
  exit 2
}

keycloak=false
url=
images="$release/env/images.env"
content=
while [ $# -gt 0 ]; do
  case "$1" in
    --keycloak) keycloak=true ;;
    --images | --content | --url)
      [ $# -ge 2 ] || usage
      case "$1" in
        --images) images="$(realpath "$2")" ;;
        --content) content="$(realpath "$2")" ;;
        --url) url="$2" ;;
      esac
      shift
      ;;
    -*) usage ;;
    *) break ;;
  esac
  shift
done
if [ $# -lt 1 ] || [ $# -gt 2 ]; then
  usage
fi
host="${2:-}"
mkdir -p "$1"
directory="$(realpath "$1")"
settings="$directory/psim.env"
if [ -f "$directory/compose/compose.keycloak.yaml" ]; then
  keycloak=true
fi

uid="$(id -u)"
gid="$(id -g)"
if [ "$uid" = 0 ]; then
  # No container runs as root. This is the account of the images.
  uid=10001
  gid=10001
fi
own() {
  if [ "$(id -u)" = 0 ]; then
    chown -R "$uid:$gid" "$@"
  fi
}

for name in . evidence keys packs publish vault vault/incoming; do
  if [ ! -d "$directory/data/$name" ]; then
    mkdir -p "$directory/data/$name"
    own "$directory/data/$name"
  fi
  chmod 0750 "$directory/data/$name"
done
# The default place of the daily backup. An operator can name another one.
if [ ! -d "$directory/daily-backup" ]; then
  mkdir "$directory/daily-backup"
  own "$directory/daily-backup"
fi
chmod 0700 "$directory/daily-backup"

# The containers have different accounts and must all read their secrets, so
# the files are open and the directory is closed.
secrets="$directory/secrets"
mkdir -p "$secrets"
chmod 0700 "$secrets"
make_password() { # <name>
  if [ ! -s "$secrets/$1" ]; then
    openssl rand -hex 32 > "$secrets/$1"
  fi
}
make_password database_password
make_password database_password_api
make_password database_password_worker
if [ "$keycloak" = true ]; then
  make_password keycloak_database_password
  make_password keycloak_admin_password
fi
if [ -n "$host" ] && [ ! -s "$secrets/tls_key" ]; then
  case "$host" in
    *:* | *[0-9].*[0-9].*[0-9].*[0-9]) kind=IP ;;
    *) kind=DNS ;;
  esac
  openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
    -days 90 -subj "/CN=PSIM" -addext "subjectAltName=$kind:$host" \
    -keyout "$secrets/tls_key" -out "$secrets/tls_certificate" 2> /dev/null
fi
chmod 0444 "$secrets"/*

# The installation has its own copy, so it does not need the release later.
mkdir -p "$directory/compose"
cp "$release/compose/compose.yaml" "$directory/compose/"
compose_files="$directory/compose/compose.yaml"
if [ "$keycloak" = true ]; then
  cp "$release/compose/compose.keycloak.yaml" "$directory/compose/"
  compose_files="$compose_files:$directory/compose/compose.keycloak.yaml"
fi

# The settings of the operator stay. Only the values of this script change.
if [ ! -f "$settings" ]; then
  cp "$release/env/psim.env.example" "$settings"
  chmod 0644 "$settings"
fi
set_value() { # <name> <value>
  sed -i "/^$1=/d" "$settings"
  echo "$1=$2" >> "$settings"
}
if [ -n "$url" ]; then
  set_value PSIM_PUBLIC_URL "$url"
elif [ -n "$host" ] && ! grep -q '^PSIM_PUBLIC_URL=' "$settings"; then
  case "$host" in
    *:*) set_value PSIM_PUBLIC_URL "https://[$host]" ;;
    *) set_value PSIM_PUBLIC_URL "https://$host" ;;
  esac
fi
set_value COMPOSE_FILE "$compose_files"
set_value PSIM_INSTALL_DIR "$directory"
set_value PSIM_UID "$uid"
set_value PSIM_GID "$gid"
while IFS='=' read -r name value; do
  case "$name" in
    PSIM_KEYCLOAK_IMAGE) [ "$keycloak" = true ] || continue ;;
    PSIM_API_IMAGE | PSIM_WORKER_IMAGE | PSIM_PROXY_IMAGE) ;;
    POSTGRES_IMAGE)
      set_value "$name" "$value"
      continue
      ;;
    *) continue ;;
  esac
  # Without this check, Docker looks for the image on the Internet.
  if ! docker image inspect "$value" > /dev/null 2>&1; then
    echo "Docker does not have $value. Load the files in images/ first. The" \
      "server must use the image store of containerd." >&2
    exit 1
  fi
  set_value "$name" "$value"
done < "$images"
if [ "$keycloak" = true ]; then
  for name in PSIM_KEYCLOAK_IMAGE PSIM_PUBLIC_URL; do
    if ! grep -q "^$name=." "$settings"; then
      echo "Keycloak needs a value for $name in $settings" >&2
      exit 1
    fi
  done
fi

# Two files say which version a reader sees, so they come last (SAD-PSIM-001,
# B.7.4). A server that published packs itself has its own two files.
publish="$directory/data/publish"
if [ -z "$content" ] && [ ! -f "$publish/current.json" ] \
  && [ -d "$release/content" ]; then
  content="$release/content"
fi
if [ -n "$content" ]; then
  (cd "$content" && find . -type f ! -path ./current.json \
    ! -path ./evidence/index.json) | while read -r file; do
    mkdir -p "$publish/$(dirname "$file")"
    cp "$content/$file" "$publish/$file"
  done
  mkdir -p "$publish/evidence"
  for file in evidence/index.json current.json; do
    cp "$content/$file" "$publish/$file.new"
    mv "$publish/$file.new" "$publish/$file"
  done
  own "$publish"
fi
echo "$directory is ready, the settings are in $settings" >&2
if [ "$keycloak" = false ] && ! grep -q '^PSIM_OIDC_ISSUER=.' "$settings" \
  && ! grep -q '^PSIM_VIEWER_LOGIN=open$' "$settings"; then
  echo "There is no OIDC server, so nobody can log in and read the packs. Run" \
    "this script with --keycloak, or set PSIM_VIEWER_LOGIN=open in the" \
    "settings when all packs come from lab traces." >&2
fi
