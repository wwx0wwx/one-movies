#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
DLL="${1:-/opt/emby-server/system/Emby.Server.Implementations.dll}"

if [[ "$(id -u)" -ne 0 ]]; then
  echo "请使用 root 或 sudo 运行：sudo $0"
  exit 1
fi

if [[ ! -f "$DLL" ]]; then
  echo "找不到 Emby DLL：$DLL"
  echo "请确认已安装 Emby Server 4.10.3.0，或手动传入 DLL 路径。"
  exit 1
fi

if ! python3 -c 'import dnfile' >/dev/null 2>&1; then
  echo "安装 Python 依赖 dnfile..."
  python3 -m pip install --quiet dnfile || {
    echo "安装 dnfile 失败，请先执行：python3 -m pip install dnfile"
    exit 1
  }
fi

echo "目标 DLL：$DLL"
python3 "$HERE/patch-emby-any.py" "$DLL"
python3 "$HERE/check-emby-patch.py" "$DLL"

if command -v systemctl >/dev/null 2>&1 && systemctl list-unit-files 2>/dev/null | grep -q '^emby-server'; then
  systemctl restart emby-server
  sleep 3
  systemctl is-active emby-server && echo "Emby 服务已重启"
fi

echo
echo "完成。验证：bash $HERE/verify.sh"
