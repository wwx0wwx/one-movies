#!/usr/bin/env bash
set -euo pipefail

URL="${ONEMOVIES_URL:-${EMBY_URL:-http://127.0.0.1:8096}}"
INFO="$(curl -fsS --max-time 10 "$URL/System/Info")"

python3 - "$INFO" <<'PY'
import json
import sys

data = json.loads(sys.argv[1])
value = data.get("HardwareAccelerationRequiresPremiere")
print("Version:", data.get("Version"))
print("HardwareAccelerationRequiresPremiere:", value)
if value is not False:
    raise SystemExit("补丁未生效：期望 false")
print("OK：硬件转码不再要求 Premiere")
PY

curl -fsSL --max-time 15 -o /dev/null "$URL/"
echo "OK：Web 首页可访问"
