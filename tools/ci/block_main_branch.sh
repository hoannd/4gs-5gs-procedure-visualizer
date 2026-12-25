#!/usr/bin/env bash
# Block a commit on main and a push to main (EXC-002). The Git hooks call it.
# pre-commit sets PRE_COMMIT_REMOTE_BRANCH only before a push.
set -euo pipefail

if [[ -n "${PRE_COMMIT_REMOTE_BRANCH:-}" ]]; then
  target="$PRE_COMMIT_REMOTE_BRANCH"
else
  target="$(git symbolic-ref --quiet HEAD || true)"
fi

if [[ "$target" == "refs/heads/main" ]]; then
  echo "block_main_branch.sh: main changes only through a pull request" >&2
  exit 1
fi
