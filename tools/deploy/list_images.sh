#!/usr/bin/env bash
# Write the names of the images of one version, as `install.sh` reads them.
# Each name has the digest of the image on this machine, so a later build with
# the same tag cannot change what runs (NC-PSIM-001, section 6).
#
# Usage: list_images.sh <tag>
set -euo pipefail

tag="${1:?usage: list_images.sh <tag>}"
# shellcheck source=deploy/versions.env
source "$(dirname "${BASH_SOURCE[0]}")/../../deploy/versions.env"

for name in api worker proxy; do
  image="ghcr.io/hoannd/psim/psim-$name:$tag"
  digest="$(docker image inspect --format '{{.Id}}' "$image")"
  echo "PSIM_${name^^}_IMAGE=$image@$digest"
done
echo "POSTGRES_IMAGE=$POSTGRES_IMAGE"
