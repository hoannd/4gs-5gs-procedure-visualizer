#!/usr/bin/env bash
# Refuse a change of the expected golden results on a branch that is not for
# them (test/golden/CLAUDE.md). A person must see such a change by itself.
# Usage: check_expected_results.sh <base commit> <branch name>
set -euo pipefail

base="$1"
branch="$2"

changed="$(git diff --name-only "$base...HEAD" -- ':(glob)test/golden/**/expected/**')"
if [[ -z "$changed" ]]; then
  exit 0
fi
if [[ "$branch" =~ ^test/PSIM-[1-9][0-9]*-update-golden- ]]; then
  exit 0
fi
echo "check_expected_results.sh: expected/ changes only on a branch" \
  "test/PSIM-<n>-update-golden-<name>:" >&2
echo "$changed" >&2
exit 1
