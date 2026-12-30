#!/usr/bin/env bash
# Build the five images of the lab.
# LAB_BUILD_CA: CA file of a proxy that ends TLS, only for such a network.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
args=()
if [[ -n "${HTTPS_PROXY:-}" ]]; then
  args+=(--network host --build-arg "HTTPS_PROXY=$HTTPS_PROXY")
fi
if [[ -n "${LAB_BUILD_CA:-}" ]]; then
  args+=(--secret "id=ca,src=$LAB_BUILD_CA")
fi
declare -A tags=(
  [open5gs]=2.8.0-psim1 [ueransim]=3.4.0-psim1 [srsran-4g]=26.10-psim2 [capture]=0.1.0
  [packetrusher]=2.0.0-psim1
)
for name in "${@:-open5gs ueransim srsran-4g capture packetrusher}"; do
  for image in $name; do
    docker build "${args[@]}" -t "psim-lab/$image:${tags[$image]}" \
      -f "$here/$image/Dockerfile" "$here"
  done
done
