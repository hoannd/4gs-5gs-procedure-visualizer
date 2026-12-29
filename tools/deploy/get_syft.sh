#!/usr/bin/env bash
# Get the pinned Syft, and write the path of the program.
#
# Usage: get_syft.sh <directory for the program>
set -euo pipefail

directory="${1:?usage: get_syft.sh <directory for the program>}"
# shellcheck source=deploy/versions.env
source "$(dirname "${BASH_SOURCE[0]}")/../../deploy/versions.env"

program="$directory/syft-$SYFT_VERSION"
if [[ ! -x "$program" ]]; then
  mkdir -p "$directory"
  work="$(mktemp --directory "$directory/syft.XXXXXX")"
  trap 'rm --recursive --force "$work"' EXIT
  curl --fail --silent --show-error --location --retry 3 \
    --output "$work/syft.tar.gz" "$SYFT_URL"
  echo "$SYFT_SHA256  $work/syft.tar.gz" | sha256sum --check --quiet
  tar --extract --gzip --file "$work/syft.tar.gz" --directory "$work" syft
  mv "$work/syft" "$program"
fi
echo "$program"
