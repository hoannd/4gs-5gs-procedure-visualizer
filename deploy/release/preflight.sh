#!/bin/sh
# Look at a server before an installation or an update, and change nothing.
# The exit status is 1 when something must be repaired first.
#
# Usage: preflight.sh <directory of the installation>
set -eu

if [ $# -ne 1 ]; then
  echo "usage: $0 <directory of the installation>" >&2
  exit 2
fi
directory="$1"
release="$(cd "$(dirname "$0")/.." && pwd)"
min_disk_gb="${PSIM_MIN_DISK_GB:-10}"
faults=0
pass() { echo "ok     $*"; }
warn() { echo "warn   $*"; }
fail() {
  echo "FAIL   $*"
  faults=$((faults + 1))
}
setting() { # <name> <default>
  value=
  if [ -f "$directory/psim.env" ]; then
    value="$(sed -n "s/^$1=//p" "$directory/psim.env" | tail -n 1)"
  fi
  echo "${value:-$2}"
}

for program in openssl realpath awk; do
  command -v "$program" > /dev/null || fail "the program $program is absent"
done
if [ "$(uname -m)" = x86_64 ]; then
  pass "processor x86_64"
else
  fail "the images are for x86_64, this is $(uname -m)"
fi

if ! docker info > /dev/null 2>&1; then
  fail "no Docker server answers, or this account may not use it"
else
  # Docker 25 is the first with `start_interval`, which the Compose file uses.
  version="$(docker version --format '{{.Server.Version}}')"
  if [ "${version%%.*}" -ge 25 ]; then
    pass "Docker $version"
  else
    fail "Docker $version is older than 25"
  fi
  if docker info --format '{{.DriverStatus}}' \
    | grep -q io.containerd.snapshotter; then
    pass "image store of containerd"
  else
    fail "Docker does not use the image store of containerd, see README.md"
  fi
  if docker compose version > /dev/null 2>&1; then
    pass "Docker Compose $(docker compose version --short)"
  else
    fail "Docker Compose is absent"
  fi
fi

# The first directory that is there tells the file system.
place="$directory"
while [ ! -d "$place" ]; do
  place="$(dirname "$place")"
done
for path in "$place" "$(docker info --format '{{.DockerRootDir}}' \
  2> /dev/null || true)"; do
  if [ -z "$path" ] || [ ! -d "$path" ]; then
    continue
  fi
  free_gb="$(df -Pk "$path" | awk 'NR == 2 {print int($4 / 1048576)}')"
  if [ "$free_gb" -ge "$min_disk_gb" ]; then
    pass "$free_gb GB free at $path"
  else
    fail "$free_gb GB free at $path, $min_disk_gb GB are necessary"
  fi
done

memory_gb="$(awk '/^MemTotal/ {print int($2 / 1048576)}' /proc/meminfo)"
worker="$(setting PSIM_WORKER_MEMORY 24g)"
case "$worker" in
  *[gG])
    if [ "$memory_gb" -gt "${worker%?}" ]; then
      pass "$memory_gb GB memory"
    else
      warn "$memory_gb GB memory, the worker may use $worker:" \
        "set PSIM_WORKER_MEMORY in psim.env"
    fi
    ;;
esac

# PSIM itself has the ports before an update.
if [ -n "$(docker ps --quiet \
  --filter label=com.docker.compose.project=psim \
  --filter label=com.docker.compose.service=proxy 2> /dev/null)" ]; then
  pass "PSIM runs already and has its ports"
else
  for port in "$(setting PSIM_HTTP_PORT 80)" \
    "$(setting PSIM_HTTPS_PORT 443)"; do
    # State 0A is LISTEN. The kernel writes the port as a hexadecimal number.
    if cat /proc/net/tcp /proc/net/tcp6 2> /dev/null \
      | awk -v end="$(printf ':%04X' "$port")" \
        '$4 == "0A" && substr($2, length($2) - 4) == end {found = 1}
         END {exit !found}'; then
      fail "another program uses port $port"
    else
      pass "port $port is free"
    fi
  done
fi

# A wrong clock breaks the certificates and the times in the audit log. There
# is no time server to ask, but no server can be older than its release.
built="$(sed -n 's/^ *"created": "\(.*\)",*$/\1/p' "$release/manifest.json")"
now="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
if [ "$(printf '%s\n%s\n' "$built" "$now" | sort | head -n 1)" = "$built" ]
then
  pass "the clock says $now, compare it with a watch"
else
  fail "the clock says $now, but the release is from $built"
fi

if [ "$faults" -gt 0 ]; then
  echo "$faults things to repair" >&2
  exit 1
fi
