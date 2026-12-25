#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
SYSTEM_DIR="${1:-/opt/onemovies/system}"
PLUGIN_DIR="${2:-/var/lib/onemovies/plugins}"

if [[ "$(id -u)" -ne 0 ]]; then
  echo "Please run as root: sudo $0"
  exit 1
fi

if [[ ! -d "$SYSTEM_DIR" ]]; then
  echo "System directory not found: $SYSTEM_DIR"
  exit 1
fi

DIRS=(--dir "$SYSTEM_DIR")
if [[ -d "$PLUGIN_DIR" ]]; then
  DIRS+=(--dir "$PLUGIN_DIR")
fi

if command -v systemctl >/dev/null 2>&1 && systemctl list-unit-files 2>/dev/null | grep -q '^onemovies'; then
  systemctl stop onemovies || true
fi

python3 "$HERE/patch-emby-any.py" "${DIRS[@]}"
python3 "$HERE/check-emby-patch.py" "${DIRS[@]}"

if command -v systemctl >/dev/null 2>&1 && systemctl list-unit-files 2>/dev/null | grep -q '^onemovies'; then
  systemctl start onemovies
  sleep 3
  systemctl is-active onemovies && echo "Service restarted: onemovies"
fi

echo "Compatibility update applied."
