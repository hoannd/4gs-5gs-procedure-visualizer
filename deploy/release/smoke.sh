#!/bin/sh
# Ask a running installation for one answer of each part, and change nothing.
# The requests start in the container of the proxy, so the server needs no
# other program. `make e2e` on a developer machine tests more: a browser, and
# a trace through the pipeline.
#
# Usage: smoke.sh <directory of the installation>
set -eu

if [ $# -ne 1 ]; then
  echo "usage: $0 <directory of the installation>" >&2
  exit 2
fi
settings="$1/psim.env"
compose() {
  docker compose --env-file "$settings" "$@"
}
faults=0
report() { # <status> <text>
  if [ "$1" = 0 ]; then
    echo "ok     $2"
  else
    echo "FAIL   $2"
    faults=$((faults + 1))
  fi
}

for service in $(compose config --services); do
  id="$(compose ps --all --quiet "$service")"
  state=absent
  if [ -n "$id" ]; then
    state="$(docker inspect --format \
      '{{.State.Status}} {{.State.ExitCode}} {{if .State.Health}}{{.State.Health.Status}}{{end}}' \
      "$id")"
  fi
  case "$state" in
    "running 0 healthy" | "exited 0 "*) report 0 "$service: $state" ;;
    *) report 1 "$service: $state" ;;
  esac
done

# The certificate has the name of the server and not of this container.
ask() { # <path> <text in the answer>
  status=0
  compose exec -T proxy wget -q -O - --no-check-certificate \
    "https://127.0.0.1:8443$1" 2> /dev/null | grep -q "$2" || status=1
  report "$status" "GET $1"
}
ask / '<div id="root"'
ask /config.json oidc_issuer
viewer_login="$(compose exec -T proxy printenv PSIM_VIEWER_LOGIN)"
if [ "$viewer_login" = open ]; then
  ask /static/current.json content_rev
  ask /static/evidence/index.json variants
else
  # Without a login, the proxy must refuse the files.
  answer="$(compose exec -T proxy wget -q -S -O /dev/null \
    --no-check-certificate https://127.0.0.1:8443/static/current.json 2>&1 \
    || true)"
  status=0
  echo "$answer" | grep -q ' 401 ' || status=1
  report "$status" "GET /static/current.json needs a login"
fi
ask /api/v1/ready '"ready"'
if compose config --services | grep -qx keycloak; then
  ask /auth/realms/psim/.well-known/openid-configuration '/auth/realms/psim"'
fi

if [ "$faults" -gt 0 ]; then
  echo "$faults parts do not work" >&2
  exit 1
fi
