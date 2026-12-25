#!/usr/bin/env bash
# Rebuild the environment at the start of a cloud session.
# Threads of a claude.ai project do not run this hook: CLAUDE.md tells them to
# run the script. On a developer machine the script does nothing.
exec "$CLAUDE_PROJECT_DIR"/tools/cloud/setup_cloud_environment.sh
