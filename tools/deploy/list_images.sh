#!/usr/bin/env bash
# Write the names of the images of one version, as `install.sh` reads them.
# Each name has the digest of the image on this machine, so a later build with
# the same tag cannot change what runs (NC-PSIM-001, section 6). A Docker
# server that does not use the image store of containerd cannot find a local
# image by its digest. There, the ID of the image does the same work.
#
# Usage: list_images.sh <tag>
set -euo pipefail

tag="${1:?usage: list_images.sh <tag>}"
# shellcheck source=deploy/versions.env
source "$(dirname "${BASH_SOURCE[0]}")/../../deploy/versions.env"

for name in api worker proxy keycloak; do
  image="ghcr.io/hoannd/psim/psim-$name:$tag"
  digest="$(docker image inspect --format '{{.Id}}' "$image")"
  if docker image inspect "$image@$digest" > /dev/null 2>&1; then
    echo "PSIM_${name^^}_IMAGE=$image@$digest"
  else
    echo "PSIM_${name^^}_IMAGE=$digest"
  fi
done
echo "POSTGRES_IMAGE=$POSTGRES_IMAGE"
