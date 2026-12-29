#!/usr/bin/env bash
# Write the lists of the components (SBOM) of a release bundle, in the format
# SPDX 2.3: one for each image in images/, and one for the JavaScript packages
# that `psim-proxy` holds in its built web application.
#
# Usage: write_sboms.sh <version> <bundle>
set -euo pipefail

if [[ $# -ne 2 ]]; then
  echo "usage: $0 <version> <bundle>" >&2
  exit 2
fi
version="$1"
bundle="$2"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck source=deploy/versions.env
source "$root/deploy/versions.env"
# Syft must not ask for a newer version of itself.
export SYFT_CHECK_FOR_APP_UPDATE=false
syft="$("$root/tools/deploy/get_syft.sh" "$root/.data/tools")"

mkdir -p "$bundle/sbom"
logs="$(mktemp --directory)"
trap 'rm --recursive --force "$logs"' EXIT
declare -A jobs
describe() { # <name> <file> [option of Syft ...]
  "$syft" scan "$2" "${@:3}" --source-name "$1" --source-version "$version" \
    --output "spdx-json=$bundle/sbom/$1.spdx.json" > "$logs/$1" 2>&1 &
  jobs[$1]="$!"
}
# An archive has the layout of Docker and of OCI. Only OCI tells for each
# layer whether it is compressed, and one image can have both kinds. But Syft
# cannot read as OCI an image that names platforms which are not there.
for archive in "$bundle"/images/*.tar; do
  describe "$(basename "$archive" .tar)" "$archive" \
    --from oci-archive --from docker-archive
done
describe psim-web "$root/apps/web/package-lock.json" --from file
failed=false
for name in "${!jobs[@]}"; do
  status=0
  wait "${jobs[$name]}" || status="$?"
  if [[ "$status" != 0 ]]; then
    echo "Syft gave status $status for $name:" >&2
    cat "$logs/$name" >&2
    df --human-readable "$logs" >&2
    failed=true
  fi
done
if [[ "$failed" == true ]]; then
  exit 1
fi

# The project compiles Wireshark itself, so no package manager knows it.
worker="$bundle/sbom/psim-worker.spdx.json"
jq --compact-output \
  --arg version "$WIRESHARK_VERSION" \
  --arg url "$WIRESHARK_URL" \
  --arg sha256 "$WIRESHARK_SHA256" \
  '(.relationships[] | select(.relationshipType == "DESCRIBES")
      | .relatedSpdxElement) as $image
  | .packages += [{
      name: "wireshark",
      SPDXID: "SPDXRef-Package-wireshark",
      versionInfo: $version,
      supplier: "Organization: Wireshark Foundation",
      downloadLocation: $url,
      filesAnalyzed: false,
      checksums: [{algorithm: "SHA256", checksumValue: $sha256}],
      sourceInfo: "compiled from this source by runtime-wireshark/Dockerfile",
      licenseConcluded: "NOASSERTION",
      licenseDeclared: "GPL-2.0-or-later",
      copyrightText: "NOASSERTION",
      externalRefs: [{
        referenceCategory: "PACKAGE-MANAGER",
        referenceType: "purl",
        referenceLocator: "pkg:generic/wireshark@\($version)"
      }, {
        referenceCategory: "SECURITY",
        referenceType: "cpe23Type",
        referenceLocator: "cpe:2.3:a:wireshark:wireshark:\($version):*:*:*:*:*:*:*"
      }]
    }]
  | .relationships += [{
      spdxElementId: $image,
      relatedSpdxElement: "SPDXRef-Package-wireshark",
      relationshipType: "CONTAINS"
    }]' "$worker" > "$worker.new"
mv "$worker.new" "$worker"
