#!/bin/sh
# Install Docker on a new Ubuntu server and give it the image store of
# containerd, which PSIM needs. A Docker that is there already stays. A second
# run changes nothing.
#
# Usage: prepare_server.sh [--packages <directory>]
#
#   --packages  Take Docker from this directory and not from the Internet.
#               tools/deploy/collect_docker_packages.sh makes the directory.
set -eu

packages=
if [ "${1:-}" = --packages ] && [ $# -eq 2 ]; then
  packages="$(realpath "$2")"
  shift 2
fi
if [ $# -ne 0 ]; then
  echo "usage: $0 [--packages <directory>]" >&2
  exit 2
fi
if [ "$(id -u)" != 0 ]; then
  echo "run this script with sudo" >&2
  exit 1
fi
uses_containerd() {
  docker info --format '{{.DriverStatus}}' | grep -q io.containerd.snapshotter
}

if docker info > /dev/null 2>&1 && docker compose version > /dev/null 2>&1 \
  && uses_containerd; then
  echo "Docker is ready" >&2
  exit 0
fi

settings=/etc/docker/daemon.json
if docker info > /dev/null 2>&1 && ! uses_containerd \
  && [ -n "$(docker ps --all --quiet)$(docker images --quiet)" ]; then
  # Docker does not show the old images and containers after this change.
  echo "Docker has images or containers in its older image store. Use an" \
    "empty server, or add \"features\": {\"containerd-snapshotter\": true}" \
    "to $settings yourself." >&2
  exit 1
fi
. /etc/os-release
if [ "$ID" != ubuntu ]; then
  echo "this script knows only Ubuntu, and this is $PRETTY_NAME. Install" \
    "Docker 25 or later with Compose yourself, see README.md." >&2
  exit 1
fi

# Before the installation, so that the first start of Docker reads it.
mkdir -p /etc/docker
python3 - "$settings" <<'PYTHON'
import json, pathlib, sys

path = pathlib.Path(sys.argv[1])
settings = json.loads(path.read_text()) if path.exists() else {}
settings.setdefault("features", {})["containerd-snapshotter"] = True
path.write_text(json.dumps(settings, indent=2) + "\n")
PYTHON

export DEBIAN_FRONTEND=noninteractive
# The programs of preflight.sh and install.sh too. A small Ubuntu may lack them.
set -- openssl ca-certificates
if ! docker info > /dev/null 2>&1; then
  set -- "$@" docker.io
fi
if ! docker compose version > /dev/null 2>&1; then
  set -- "$@" docker-compose-v2
fi
if [ -n "$packages" ]; then
  version="$(sed -n 's/^ubuntu=//p' "$packages/release")"
  if [ "$VERSION_ID" != "$version" ]; then
    echo "$packages is for Ubuntu $version, and this is $VERSION_ID" >&2
    exit 1
  fi
  (cd "$packages" && sha256sum --check --quiet SHA256SUMS)
  # apt reads the files with its own account, which may not open the home
  # directory of a person. So they go to a place that is open.
  place="$(mktemp -d /var/tmp/psim-packages.XXXXXX)"
  trap 'rm -rf "$place"' EXIT
  cp "$packages"/*.deb "$packages/Packages" "$place/"
  chmod -R a+rX "$place"
  echo "deb [trusted=yes] file:$place ./" > "$place/sources.list"
  mkdir "$place/lists"
  apt_get() {
    apt-get -o Dir::Etc::SourceList="$place/sources.list" \
      -o Dir::Etc::SourceParts=/dev/null \
      -o Dir::State::Lists="$place/lists" "$@"
  }
else
  apt_get() { apt-get "$@"; }
fi
# A new server can still run its own first update.
apt_get -o DPkg::Lock::Timeout=300 --quiet --error-on=any update
apt_get -o DPkg::Lock::Timeout=300 --quiet --yes --no-install-recommends \
  install "$@"
systemctl enable docker.service
systemctl restart docker.service
if ! uses_containerd; then
  echo "Docker does not use the image store of containerd" >&2
  exit 1
fi
echo "Docker $(docker version --format '{{.Server.Version}}') is ready" >&2
