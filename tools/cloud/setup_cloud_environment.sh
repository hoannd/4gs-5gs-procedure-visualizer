#!/usr/bin/env bash
# Rebuild the development environment of a Claude Code cloud session.
#
# A cloud machine is temporary, so each session runs this script first
# (CLAUDE.md, EXC-013). It is safe to run again: it skips what is there.
# Outside a cloud session it does nothing.
set -euo pipefail

readonly TOOL_NAME="setup_cloud_environment.sh"
readonly DOCKER_LOG="/tmp/dockerd.log"
readonly DOCKER_WAIT_SECONDS=30

if [[ "${CLAUDE_CODE_REMOTE:-}" != "true" ]]; then
  echo "$TOOL_NAME: not a cloud session, nothing to do"
  exit 0
fi

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
readonly ROOT
cd "$ROOT"
# shellcheck source=deploy/versions.env
source deploy/versions.env

install_node() {
  local name="node-v${NODE_VERSION}-linux-x64"
  local target="/opt/${name}"
  if [[ ! -x "$target/bin/node" ]]; then
    local work
    work="$(mktemp -d)"
    curl -fsSL --retry 3 -o "$work/node.tar.xz" \
      "https://nodejs.org/dist/v${NODE_VERSION}/${name}.tar.xz"
    echo "${NODE_LINUX_X64_SHA256}  $work/node.tar.xz" \
      | sha256sum --check --quiet
    tar -xJf "$work/node.tar.xz" -C "$work"
    # The rename comes last, so a stopped run leaves no half installation.
    mv "$work/$name" "$target"
  fi
  # ~/.local/bin is in front of the Node.js 22 of the cloud image.
  mkdir -p "$HOME/.local/bin"
  local program
  for program in node npm npx; do
    ln -sfn "$target/bin/$program" "$HOME/.local/bin/$program"
  done
}

start_docker() {
  if docker info >/dev/null 2>&1; then
    return
  fi
  if ! pgrep -x dockerd >/dev/null; then
    setsid nohup dockerd >"$DOCKER_LOG" 2>&1 </dev/null &
  fi
  local second
  for ((second = 0; second < DOCKER_WAIT_SECONDS; second++)); do
    if docker info >/dev/null 2>&1; then
      return
    fi
    sleep 1
  done
  echo "$TOOL_NAME: the Docker daemon did not start, see $DOCKER_LOG" >&2
  return 1
}

echo "$TOOL_NAME: Node.js $NODE_VERSION"
install_node
echo "$TOOL_NAME: Python packages, JavaScript packages and Git hooks"
make setup
echo "$TOOL_NAME: Docker daemon"
start_docker

echo "$TOOL_NAME: ready"
echo "  python  $(uv run --locked python --version)"
echo "  node    $("$HOME/.local/bin/node" --version)"
echo "  docker  $(docker version --format '{{.Server.Version}}')"
echo "  branch  $(git branch --show-current)"
echo "The disk is lost after the session: commit and push often."
