#!/usr/bin/env bash
set -euo pipefail

DLL="${1:-/opt/emby-server/system/Emby.Server.Implementations.dll}"
BACKUP="${DLL}.orig"

if [[ "$(id -u)" -ne 0 ]]; then
  echo "请使用 root 或 sudo 运行：sudo $0"
  exit 1
fi

if [[ ! -f "$BACKUP" ]]; then
  echo "找不到备份：$BACKUP"
  exit 1
fi

cp -a "$BACKUP" "$DLL"
if command -v systemctl >/dev/null 2>&1 && systemctl list-unit-files 2>/dev/null | grep -q '^emby-server'; then
  systemctl restart emby-server
fi
echo "已还原官方 DLL 并重启 Emby。"
