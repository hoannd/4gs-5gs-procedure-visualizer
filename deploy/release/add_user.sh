#!/bin/sh
# Add one person to the Keycloak of an installation, with a first password
# that the person must change at the first login. A person who exists stays.
#
# Usage: add_user.sh <directory of the installation> <login> <role> [role ...]
#
# The roles are viewer, content_author, trace_custodian, reviewer and admin.
# Only one account can approve packs, so give `reviewer` to one person, unless
# the settings have PSIM_FOUR_EYES=on.
set -eu

if [ $# -lt 3 ]; then
  sed -n '/^# Usage/,/^$/s/^# \{0,1\}//p' "$0" | sed '/^$/,$d' >&2
  exit 2
fi
settings="$1/psim.env"
login="$2"
shift 2
case "$login" in
  *[!a-z0-9._-]* | -*)
    echo "a login has only small letters, digits, dots, - and _" >&2
    exit 2
    ;;
esac
for role in "$@"; do
  case "$role" in
    viewer | content_author | trace_custodian | reviewer | admin) ;;
    *)
      echo "there is no role $role" >&2
      exit 2
      ;;
  esac
done

password="$(openssl rand -hex 10)"
# The password goes through the standard input, so no list of processes has it.
# The program in quotes runs in the container.
# shellcheck disable=SC2016
added="$(printf '{"username": "%s", "enabled": true, "credentials":
  [{"type": "password", "temporary": true, "value": "%s"}]}' \
  "$login" "$password" \
  | docker compose --env-file "$settings" exec -T keycloak bash -euc '
  login="$1"
  shift
  config=/tmp/kcadm.config
  trap "rm --force $config" EXIT
  kcadm() {
    /opt/keycloak/bin/kcadm.sh "$@" --config "$config"
  }
  KC_CLI_PASSWORD="$(cat /run/secrets/keycloak_admin_password)" \
    kcadm config credentials --realm master \
    --server http://localhost:8080/auth --user psim-admin < /dev/null >&2
  if kcadm get users --target-realm psim --query "username=$login" \
    --query exact=true --fields username < /dev/null | grep -q username; then
    exit 0
  fi
  kcadm create users --target-realm psim --file - >&2
  roles=()
  for role in "$@"; do
    roles+=(--rolename "$role")
  done
  kcadm add-roles --target-realm psim --uusername "$login" \
    --cclientid psim-api "${roles[@]}" < /dev/null >&2
  echo yes' add_user "$login" "$@")"
if [ "$added" != yes ]; then
  echo "$login is there already and did not change"
  exit 0
fi
echo "Login:          $login"
echo "First password: $password"
echo "Roles:          $*"
