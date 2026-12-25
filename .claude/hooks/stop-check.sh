#!/usr/bin/env bash
# .claude/hooks/stop-check.sh — không cho dừng khi make check còn trượt, nhưng chỉ chặn một lần
INPUT=$(cat)
if [ "$(echo "$INPUT" | jq -r '.stop_hook_active')" = "true" ]; then
  exit 0
fi
cd "$CLAUDE_PROJECT_DIR" || exit 0

# Chỉ chạy khi có file mã đã đổi so với commit gần nhất
if [ -z "$(git status --porcelain -- packages apps tools content schemas)" ]; then
  exit 0
fi
if ! OUT=$(make check 2>&1); then
  echo "make check còn trượt. Sửa, hoặc báo cho Owner vì sao chưa sửa được." >&2
  echo "$OUT" | tail -n 40 >&2
  exit 2
fi
exit 0
