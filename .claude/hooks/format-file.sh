#!/usr/bin/env bash
# Format the file that Claude Code has just changed.
FILE_PATH=$(jq -r '.tool_input.file_path // empty')
cd "$CLAUDE_PROJECT_DIR" || exit 0
[[ -f "$FILE_PATH" ]] || exit 0

case "$FILE_PATH" in
  *.py)
    uv run --locked ruff format --quiet "$FILE_PATH"
    ;;
  "$CLAUDE_PROJECT_DIR"/apps/web/*.ts | "$CLAUDE_PROJECT_DIR"/apps/web/*.tsx)
    # R0-12 installs prettier.
    if [[ -x apps/web/node_modules/.bin/prettier ]]; then
      apps/web/node_modules/.bin/prettier --write --log-level warn "$FILE_PATH"
    fi
    ;;
esac
exit 0
