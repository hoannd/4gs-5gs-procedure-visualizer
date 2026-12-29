#!/usr/bin/env bash
# Make the release bundle of one version from the staging kit: the kit, with a
# manifest, the release notes, the lists of the libraries and the licences.
# The kit keeps its layout, so deploy/README.md is true for the bundle too.
#
# Usage: build_release_bundle.sh <version> <staging kit> <bundle>
set -euo pipefail

if [[ $# -ne 3 ]]; then
  echo "usage: $0 <version> <staging kit> <bundle>" >&2
  exit 2
fi
version="$1"
kit="$2"
bundle="$3"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
notes="$root/deploy/release-notes/v$version.md"
if [[ -e "$bundle" ]]; then
  echo "$bundle exists already, a release never changes" >&2
  exit 1
fi
if [[ ! -f "$notes" ]]; then
  echo "write $notes first" >&2
  exit 1
fi
if [[ -n "$(git -C "$root" status --porcelain)" ]]; then
  echo "a release needs a commit without other changes" >&2
  exit 1
fi
# shellcheck source=deploy/versions.env
source "$root/deploy/versions.env"

mkdir -p "$(dirname "$bundle")"
cp --recursive "$kit" "$bundle"
cp "$notes" "$bundle/RELEASE_NOTES.md"
cp "$root/deploy/README.md" "$bundle/README.md"
mkdir "$bundle/libraries" "$bundle/licenses"
uv export --quiet --locked --project "$root" --no-dev --all-packages \
  --no-emit-workspace --no-header --format pylock.toml \
  --output-file "$bundle/libraries/pylock.toml"
cp "$root/apps/web/package-lock.json" "$bundle/libraries/"
# Wireshark in the image of the worker has the same licence, version 2.
cp "$root/tools/nas-decipher/LICENSE" "$bundle/licenses/GPL-2.0.txt"

jq --null-input \
  --arg version "$version" \
  --arg commit "$(git -C "$root" rev-parse HEAD)" \
  --arg wireshark "$WIRESHARK_VERSION" \
  --arg wireshark_sha256 "$WIRESHARK_SHA256" \
  --arg python "$PYTHON_VERSION" \
  --arg node "$NODE_VERSION" \
  --slurpfile current "$bundle/publish/current.json" \
  --rawfile images "$bundle/images.env" \
  '{
    schema_version: 1,
    version: $version,
    commit: $commit,
    content_rev: $current[0].content_rev,
    pins: {
      wireshark: $wireshark,
      wireshark_source_sha256: $wireshark_sha256,
      python: $python,
      node: $node
    },
    images: ($images | rtrimstr("\n") | split("\n")
      | map(split("=") | {(.[0]): .[1]}) | add)
  }' > "$bundle/manifest.json"
(cd "$bundle" && rm SHA256SUMS \
  && find . -type f ! -name SHA256SUMS -printf '%P\0' | sort --zero-terminated \
  | xargs --null sha256sum > ../SHA256SUMS.new && mv ../SHA256SUMS.new SHA256SUMS)
du --human-readable --summarize "$bundle" >&2
