#!/usr/bin/env bash
# Put all that a server without Internet needs into one directory: the
# images, the Compose file, `install.sh` and the published content.
#
# Usage: build_staging_kit.sh <tag> <directory of the content> <kit>
# An older kit in the same place is replaced.
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "usage: $0 <tag> <directory of the content> <kit>" >&2
  exit 2
fi
tag="$1"
content="$2"
kit="$3"
root="$(dirname "${BASH_SOURCE[0]}")/../.."
if [[ -e "$kit" ]]; then
  if [[ ! -f "$kit/SHA256SUMS" || ! -f "$kit/images.tar" ]]; then
    echo "$kit is not a staging kit, keep it" >&2
    exit 1
  fi
  rm --recursive --force "${kit:?}"
fi

mkdir -p "$kit"
"$root/tools/deploy/list_images.sh" "$tag" > "$kit/images.env"
if grep --quiet '=sha256:' "$kit/images.env"; then
  echo "the kit needs a Docker server with the image store of containerd" >&2
  exit 1
fi
cp "$root/deploy/compose/compose.yaml" "$root/deploy/compose/install.sh" "$kit"
cp --recursive "$content" "$kit/publish"

# A name with a digest gives an archive without a tag. The Compose file needs
# only the digest, but a person who looks at the server needs the tag.
names=()
while IFS='=' read -r _ image; do
  name="${image%@*}"
  if ! docker image inspect "$image" > /dev/null 2>&1; then
    docker pull --quiet "$image" > /dev/null
  fi
  if [[ "$(docker image inspect --format '{{.Id}}' "$name" 2> /dev/null)" \
    != "${image#*@}" ]]; then
    docker tag "$image" "$name"
  fi
  names+=("$name")
done < "$kit/images.env"
docker save --output "$kit/images.tar" "${names[@]}"
(cd "$kit" && sha256sum images.tar images.env compose.yaml install.sh \
  > SHA256SUMS)
du --human-readable --summarize "$kit" >&2
