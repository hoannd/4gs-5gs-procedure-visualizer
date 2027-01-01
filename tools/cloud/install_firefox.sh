#!/usr/bin/env bash
# Install the Firefox of Playwright on a cloud machine, for `make e2e-viewer`.
#
# The network of a cloud session refuses the download server of Playwright. The
# image of Playwright has the same program, and the registry is allowed. It is
# safe to run again.
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck source=deploy/versions.env
source "$root/deploy/versions.env"
target="${PLAYWRIGHT_BROWSERS_PATH:-$HOME/.cache/ms-playwright}"
mkdir --parents "$target"

docker run --rm --volume "$target:/browsers" "$PLAYWRIGHT_IMAGE" \
  bash -c 'cp --recursive --update /ms-playwright/firefox-* /browsers/'
ls --directory "$target"/firefox-*
