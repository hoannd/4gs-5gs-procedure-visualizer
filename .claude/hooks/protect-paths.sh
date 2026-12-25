#!/usr/bin/env bash
# .claude/hooks/protect-paths.sh — chặn sửa các đường dẫn được bảo vệ
INPUT=$(cat)
FILE_PATH=$(echo "$INPUT" | jq -r '.tool_input.file_path // empty')
BRANCH=$(git -C "$CLAUDE_PROJECT_DIR" rev-parse --abbrev-ref HEAD 2>/dev/null)

if [[ "$FILE_PATH" == *"/deploy/secrets/"* ]]; then
  echo "Bị chặn: $FILE_PATH nằm trong deploy/secrets." >&2
  exit 2
fi
if [[ "$FILE_PATH" == *"/test/golden/"*"/expected/"* && ! "$BRANCH" =~ ^test/PSIM-[1-9][0-9]*-update-golden- ]]; then
  echo "Bị chặn: expected của golden chỉ đổi trên nhánh test/PSIM-<n>-update-golden-<tên>. Báo khác biệt cho Owner." >&2
  exit 2
fi
exit 0
