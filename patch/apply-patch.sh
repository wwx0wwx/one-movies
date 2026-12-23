#!/usr/bin/env bash
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
DLL="${1:-/opt/onemovies/system/Emby.Server.Implementations.dll}"

if [[ "$(id -u)" -ne 0 ]]; then
  echo "请使用 root 或 sudo 运行：sudo $0"
  exit 1
fi

if [[ ! -f "$DLL" && -f /opt/emby-server/system/Emby.Server.Implementations.dll ]]; then
  DLL="/opt/emby-server/system/Emby.Server.Implementations.dll"
fi

if [[ ! -f "$DLL" ]]; then
  echo "找不到 DLL：$DLL"
  echo "请确认已安装 OneMovies Server 4.10.3.0，或手动传入 DLL 路径。"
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

service_name=""
if command -v systemctl >/dev/null 2>&1; then
  if systemctl list-unit-files 2>/dev/null | grep -q '^onemovies'; then
    service_name="onemovies"
  elif systemctl list-unit-files 2>/dev/null | grep -q '^emby-server'; then
    service_name="emby-server"
  fi
fi

if [[ -n "$service_name" ]]; then
  systemctl restart "$service_name"
  sleep 3
  systemctl is-active "$service_name" && echo "服务已重启：$service_name"
fi

echo
echo "完成。验证：bash $HERE/verify.sh"
