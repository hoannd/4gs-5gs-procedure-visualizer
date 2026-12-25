#!/usr/bin/env bash
# Run one lab in the User-Mode Linux guest, for a host whose kernel has no
# SCTP. Usage: run_uml.sh <4g|5g> <output directory>
# LAB_STOP_AFTER goes to run_lab.sh in the guest.
# The guest writes to a copy-on-write file, so each run starts from the same
# disk.
set -euo pipefail
if [[ $# -ne 2 || ! $1 =~ ^(4g|5g)$ ]]; then
  echo "Usage: run_uml.sh <4g|5g> <output directory>" >&2
  exit 2
fi
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
repo="$(cd "$here/../.." && pwd)"
cache="${LAB_CACHE:-$HOME/.cache/psim-lab}"
mkdir -p "$2"
out="$(cd "$2" && pwd)"
rm -f "$out/status" "$out/console.log"
cow="$(mktemp -u "$cache/cow.XXXXXX")"
trap 'rm -f "$cow"' EXIT
TMPDIR=/dev/shm timeout --foreground --kill-after=10 "${LAB_TIMEOUT:-900}" "$cache/linux-uml" \
  mem="${LAB_MEM:-8G}" ncpus="${LAB_CPUS:-$(nproc)}" seccomp=auto \
  ubd0="$cow,$cache/disk.img" root=/dev/ubda rw init=/sbin/lab-init \
  con=null con0=fd:0,fd:1 "lab_job=$1" \
  "lab_repo=$repo" "lab_out=$out" "lab_stop_after=${LAB_STOP_AFTER:-2a}" < /dev/null
status="$(cat "$out/status" 2> /dev/null || echo 1)"
echo "$1: exit status $status"
exit "$status"
