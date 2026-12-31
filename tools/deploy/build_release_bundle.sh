#!/usr/bin/env bash
# Put all that a server without Internet needs into one directory, with the
# layout of IMP-PSIM-001, section 7.2: the images, the Compose files, the
# scripts, the content, the lists of the components and the licences.
#
# Usage: build_release_bundle.sh [--draft] <version> <content> <bundle>
#
# A release needs a commit without other changes and release notes, and it
# never replaces an older one. A draft is for tests and needs none of that.
set -euo pipefail

draft=false
if [[ "${1:-}" == --draft ]]; then
  draft=true
  shift
fi
if [[ $# -ne 3 ]]; then
  echo "usage: $0 [--draft] <version> <content> <bundle>" >&2
  exit 2
fi
version="$1"
content="$2"
bundle="$3"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
notes="$root/deploy/release-notes/v$version.md"
# shellcheck source=deploy/versions.env
source "$root/deploy/versions.env"

if [[ "$draft" == true ]]; then
  if [[ -e "$bundle" && ! -f "$bundle/CHECKSUMS.sha256" ]]; then
    echo "$bundle is not a bundle, keep it" >&2
    exit 1
  fi
  rm --recursive --force "${bundle:?}"
else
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
fi

mkdir -p "$bundle"/{compose,env,guides,images,licenses,scripts}
"$root/tools/deploy/list_images.sh" "$version" > "$bundle/env/images.env"
if grep --quiet '=sha256:' "$bundle/env/images.env"; then
  echo "the bundle needs a Docker server with the image store of containerd" >&2
  exit 1
fi
cp "$root/deploy/env/psim.env.example" "$bundle/env/"
cp "$root"/deploy/compose/compose{,.keycloak}.yaml "$bundle/compose/"
cp "$root"/deploy/release/*.sh "$bundle/scripts/"
cp "$root/deploy/README.md" "$bundle/README.md"
cp "$root"/docs/guides/GUIDE-PSIM-*.md "$bundle/guides/"
cp --recursive "$content" "$bundle/content"
if [[ "$draft" == true ]]; then
  echo "Draft for tests, not a release." > "$bundle/RELEASE_NOTES.md"
else
  cp "$notes" "$bundle/RELEASE_NOTES.md"
fi
uv export --quiet --locked --project "$root" --no-dev --all-packages \
  --no-emit-workspace --no-header --format pylock.toml \
  --output-file "$bundle/pylock.toml"

# A name with a digest gives an archive without a tag. The Compose file needs
# only the digest, but a person who looks at the server needs the tag.
while IFS='=' read -r _ image; do
  tagged="${image%@*}"
  name="$(basename "${tagged%:*}")"
  if ! docker image inspect "$image" > /dev/null 2>&1; then
    docker pull --quiet "$image" > /dev/null
  fi
  if [[ "$(docker image inspect --format '{{.Id}}' "$tagged" 2> /dev/null)" \
    != "${image#*@}" ]]; then
    docker tag "$image" "$tagged"
  fi
  docker save --output "$bundle/images/$name.tar" "$tagged"
  # `docker save` closes the file for other accounts, and a server may copy
  # it with another one.
  chmod 0644 "$bundle/images/$name.tar"

  container="$(docker create "$image" none)"
  docker export "$container" | python3 "$root/tools/deploy/collect_licenses.py" \
    --output "$bundle/licenses/$name"
  docker rm "$container" > /dev/null
done < "$bundle/env/images.env"

"$root/tools/deploy/write_sboms.sh" "$version" "$bundle"

# The built web application has no licence texts of its packages.
while IFS=$'\t' read -r package; do
  source_dir="$root/apps/web/node_modules/$package"
  if [[ ! -d "$source_dir" ]]; then
    echo "$source_dir is absent, run \`make web-setup\`" >&2
    exit 1
  fi
  mkdir -p "$bundle/licenses/psim-web/$package"
  find "$source_dir" -maxdepth 1 -type f \
    \( -iname 'licen[cs]e*' -o -iname 'copying*' -o -iname 'notice*' \) \
    -exec cp --target-directory "$bundle/licenses/psim-web/$package" {} +
done < <(jq --raw-output '.packages[]
  | select(any(.externalRefs[]?; .referenceLocator | startswith("pkg:npm/")))
  | .name | select(. != "psim-web")' "$bundle/sbom/psim-web.spdx.json")
cp "$root/deploy/licenses-README.md" "$bundle/licenses/README.md"
# Wireshark in the image of the worker has the same licence, version 2.
cp "$root/tools/nas-decipher/LICENSE" "$bundle/licenses/GPL-2.0.txt"
{
  printf 'component\tpackage\tversion\tlicence\n'
  for sbom in "$bundle"/sbom/*.spdx.json; do
    jq --raw-output --arg component "$(basename "$sbom" .spdx.json)" \
      '.packages[]
      | select(any(.externalRefs[]?; .referenceType == "purl"))
      | [$component, .name, .versionInfo // "", .licenseDeclared // ""]
      | @tsv' "$sbom" | LC_ALL=C sort --unique
  done
} > "$bundle/licenses/SUMMARY.tsv"

manifest() {
  python3 "$root/tools/deploy/release_manifest.py" "$@"
}
jq --null-input \
  --arg version "$version" \
  --arg commit "$(git -C "$root" rev-parse HEAD)" \
  --arg created "$(TZ=UTC git -C "$root" log -1 \
    --date=format-local:%Y-%m-%dT%H:%M:%SZ --format=%cd)" \
  --arg wireshark "$WIRESHARK_VERSION" \
  --arg wireshark_sha256 "$WIRESHARK_SHA256" \
  --arg python "$PYTHON_VERSION" \
  --arg node "$NODE_VERSION" \
  --slurpfile current "$bundle/content/current.json" \
  '{
    version: $version,
    commit: $commit,
    created: $created,
    content_rev: $current[0].content_rev,
    pins: {
      wireshark: $wireshark,
      wireshark_source_sha256: $wireshark_sha256,
      python: $python,
      node: $node
    }
  }' | manifest write "$bundle"
manifest check "$bundle"
du --human-readable --summarize "$bundle" >&2

if [[ "$draft" == false ]]; then
  archive="$bundle.tar.gz"
  tar --create --gzip --file "$archive" --sort name --owner 0 --group 0 \
    --directory "$(dirname "$bundle")" "$(basename "$bundle")"
  (cd "$(dirname "$archive")" \
    && sha256sum "$(basename "$archive")" > "$(basename "$archive").sha256")
fi
