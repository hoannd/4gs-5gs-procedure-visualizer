#!/usr/bin/env bash
# Run a command in the image of the worker, where tshark is. The repository
# and its Python packages come from this machine (`make setup`), so a change
# of the code needs no new image. Example:
#   tools/worker/run_in_worker.sh python3 -m psim_cli probe --help
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
image="${PSIM_WORKER_IMAGE:-psim/worker-dev:local}"

# The command writes files as the user of this machine. The network of the
# machine gives it the database.
exec docker run --rm --init --network host \
  --user "$(id -u):$(id -g)" \
  --volume "$root:/workspace" \
  --env HOME=/tmp \
  --env PYTHONDONTWRITEBYTECODE=1 \
  --env PYTHONPATH=/workspace/packages:/workspace/.venv/lib/python3.14/site-packages \
  --env PSIM_DATABASE_URL --env PSIM_DATA_DIR --env PSIM_IMAGE \
  --env PSIM_TEST_DATABASE_URL --env PSIM_WORKER_CONCURRENCY \
  "$image" "$@"
