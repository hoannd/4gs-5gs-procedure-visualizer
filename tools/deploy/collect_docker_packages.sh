#!/usr/bin/env bash
# Get Docker and all packages that it needs from the archive of Ubuntu, for a
# server without Internet. `prepare_server.sh --packages` installs them. The
# server must have the Ubuntu of UBUNTU_IMAGE in deploy/versions.env.
#
# Usage: collect_docker_packages.sh <new directory>
set -euo pipefail

if [[ $# -ne 1 || -e "$1" ]]; then
  echo "usage: $0 <new directory>" >&2
  exit 2
fi
mkdir -p "$1"
directory="$(realpath "$1")"
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
# shellcheck source=deploy/versions.env
source "$root/deploy/versions.env"

# The image has fewer packages than any server, so nothing is missing. apt
# checks the signature of the archive, and SHA256SUMS keeps the result.
# shellcheck disable=SC2086 # BUILD_FLAGS can have several words
docker run --rm ${BUILD_FLAGS:-} --volume "$directory:/out" \
  --env OWNER="$(id -u):$(id -g)" "$UBUNTU_IMAGE" bash -euc '
  export DEBIAN_FRONTEND=noninteractive
  apt-get --quiet --quiet --error-on=any update
  apt-get --quiet --quiet --yes --no-install-recommends --download-only \
    install docker.io docker-compose-v2 openssl ca-certificates
  cp /var/cache/apt/archives/*.deb /out/
  apt-get --quiet --quiet --yes --no-install-recommends install dpkg-dev \
    > /dev/null 2>&1
  cd /out
  dpkg-scanpackages --multiversion . > Packages 2> /dev/null
  . /etc/os-release
  echo "ubuntu=$VERSION_ID" > release
  sha256sum -- *.deb Packages release > SHA256SUMS
  chown "$OWNER" -- *'
du --human-readable --summarize "$directory" >&2
