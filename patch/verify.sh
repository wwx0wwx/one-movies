#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SYSTEM_DIR="${1:-/opt/onemovies/system}"
PLUGIN_DIR="${2:-/var/lib/onemovies/plugins}"

DIRS=(--dir "$SYSTEM_DIR")
if [[ -d "$PLUGIN_DIR" ]]; then
  DIRS+=(--dir "$PLUGIN_DIR")
fi

python3 "$HERE/check-emby-patch.py" "${DIRS[@]}"
