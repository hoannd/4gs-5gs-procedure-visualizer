#!/usr/bin/env bash
# Add the test users and the test clients of PSIM to its Keycloak: one user
# for each role, test-viewer, test-content_author and so on, all with one
# password. `make up` and `make test-staging` use it. Never use it on a server
# with data of other people: these clients take a password without a browser.
#
# Usage: add_test_identities.sh <password file> <command> [argument ...]
#
# The command runs a program in the container of Keycloak and gives it the
# input, such as `docker compose exec -T keycloak`. The script makes the
# password file when it is absent. Users and clients that exist stay.
set -euo pipefail

if [[ $# -lt 2 ]]; then
  echo "usage: $0 <password file> <command> [argument ...]" >&2
  exit 2
fi
password_file="$1"
shift
realm="$(dirname "${BASH_SOURCE[0]}")/../../deploy/images/psim-keycloak/psim-realm.json"
if [[ ! -s "$password_file" ]]; then
  (umask 077 && openssl rand -hex 32 > "$password_file")
fi

# psim-e2e gives tokens as psim-web does. The two others give wrong ones: too
# old after a second, and not for the API.
jq --rawfile password "$password_file" '
  (.clients[] | select(.clientId == "psim-web") | .protocolMappers) as $mappers
  | def client($id): {
      clientId: $id, enabled: true, protocol: "openid-connect",
      publicClient: true, standardFlowEnabled: false,
      directAccessGrantsEnabled: true, protocolMappers: $mappers
    };
  {
    ifResourceExists: "SKIP",
    clients: [
      client("psim-e2e"),
      (client("psim-e2e-short") | .attributes["access.token.lifespan"] = "1"),
      (client("psim-e2e-other") | .fullScopeAllowed = false | .protocolMappers = [{
        name: "audience", protocol: "openid-connect",
        protocolMapper: "oidc-audience-mapper",
        config: {
          "included.custom.audience": "another-api",
          "access.token.claim": "true"
        }
      }])
    ],
    users: [
      .roles.client["psim-api"][].name | select(. != "raw") | {
        username: "test-\(.)", enabled: true, emailVerified: true,
        email: "test-\(.)@example.org", firstName: "Test", lastName: .,
        credentials: [{
          type: "password", temporary: false,
          value: ($password | rtrimstr("\n"))
        }],
        clientRoles: {"psim-api": [.]}
      }
    ]
  }' "$realm" | "$@" bash -euc '
  config=/tmp/kcadm.config
  trap "rm --force $config" EXIT
  kcadm=/opt/keycloak/bin/kcadm.sh
  KC_CLI_PASSWORD="$(cat /run/secrets/keycloak_admin_password)" \
    "$kcadm" config credentials --config "$config" --realm master \
    --server http://localhost:8080/auth --user psim-admin < /dev/null
  "$kcadm" create partialImport --config "$config" --target-realm psim \
    --file - --output' \
  | jq --raw-output '"\(.added) test users and clients added, \(.skipped) are there already"' >&2
