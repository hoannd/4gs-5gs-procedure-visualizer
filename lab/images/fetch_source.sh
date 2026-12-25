#!/bin/sh
# Clone one tag of a Git repository and check that the tag is the commit that
# the lab was tested with. Usage: fetch_source.sh <url> <tag> <commit> <dir>
# A proxy that ends TLS needs its CA: pass it as the build secret "ca".
set -eu
if [ -f /run/secrets/ca ]; then
  export GIT_SSL_CAINFO=/run/secrets/ca
fi
git -c advice.detachedHead=false clone --quiet --depth 1 --branch "$2" "$1" "$4"
actual="$(git -C "$4" rev-parse HEAD)"
if [ "$actual" != "$3" ]; then
  echo "fetch_source.sh: $1 $2 is $actual, expected $3" >&2
  exit 1
fi
