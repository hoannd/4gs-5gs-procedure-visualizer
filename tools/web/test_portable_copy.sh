#!/usr/bin/env bash
# Make two portable copies of the published packs, and open them with a browser
# in containers that have no network. Then put a raw pack into the list, and
# check that the command refuses it.
#
# Usage: test_portable_copy.sh <data directory> <portable application>
# The command checks the role and writes an audit event, so it needs a database:
# start this script with tools/database/run_with_database.sh.
# PSIM_WORKER_IMAGE has a Python, and PLAYWRIGHT_IMAGE has the browser.
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "usage: $0 <data directory> <portable application>" >&2
  exit 2
fi
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
data="$(realpath "$1")"
app="$(realpath "$2")"
work="$(mktemp --directory)"
server="psim-portable-$$"
finish() {
  docker rm --force "$server" > /dev/null 2>&1 || true
  rm --recursive --force "$work"
}
trap finish EXIT

export PSIM_DATABASE_URL="${PSIM_TEST_DATABASE_URL:?}"
uv run --locked psim database migrate
export_packs() {
  uv run --locked psim pack export "$@" --app-dir "$app"
}
export_packs "$work/full.zip" --data-dir "$data"
export_packs "$work/reference.zip" --data-dir "$data" --without-spec
for name in full reference; do
  python3 -m zipfile --extract "$work/$name.zip" "$work/$name"
done
chmod --recursive a+rX "$work"

# The two servers and the browser share one network with only the loopback.
docker run --detach --init --name "$server" --network none \
  --volume "$work:/copies:ro" "${PSIM_WORKER_IMAGE:?}" sh -c '
    python3 /copies/full/psim-portable/start.py --no-browser --port 8001 &
    python3 /copies/reference/psim-portable/start.py --no-browser --port 8002 &
    wait' > /dev/null
for _ in {1..50}; do
  [[ "$(docker logs "$server" 2>&1 | grep --count '^PSIM: ')" == 2 ]] && break
  sleep 0.2
done
docker logs "$server"
docker run --rm --init --ipc host --network "container:$server" \
  --user pwuser --volume "$root/test/e2e:/e2e:ro" --workdir /e2e \
  "${PLAYWRIGHT_IMAGE:?}" npm run --silent test:portable -- --trace off

cp --recursive "$data/publish" "$work/publish"
sed --in-place 's/"pseudonymized"/"raw"/' "$work/publish/evidence/index.json"
if message="$(export_packs "$work/raw.zip" --data-dir "$work" 2>&1)"; then
  echo "the command took a raw pack" >&2
  exit 1
fi
if [[ "$message" != *"has real values"* || -e "$work/raw.zip" ]]; then
  echo "the command failed for another reason: $message" >&2
  exit 1
fi
echo "a raw pack is refused: ${message##*psim: }"
