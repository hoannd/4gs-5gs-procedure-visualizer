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
jobs=()
for archive in "$bundle"/images/*.tar; do
  name="$(basename "$archive" .tar)"
  "$syft" scan "docker-archive:$archive" --quiet --source-name "$name" \
    --source-version "$version" \
    --output "spdx-json=$bundle/sbom/$name.spdx.json" &
  jobs+=("$!")
done
"$syft" scan "file:$root/apps/web/package-lock.json" --quiet \
  --source-name psim-web --source-version "$version" \
  --output "spdx-json=$bundle/sbom/psim-web.spdx.json" &
jobs+=("$!")
for job in "${jobs[@]}"; do
  wait "$job"
done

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
