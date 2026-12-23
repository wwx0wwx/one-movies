#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Emby 破解状态检查器（跨平台只读，不改任何文件）

用法:
  python3 check-emby-patch.py /opt/emby-server/system/Emby.Server.Implementations.dll
  python3 check-emby-patch.py --dir /opt/emby-server/system

输出每个目标方法当前的返回常量，判断补丁是否生效。
"""
import os
import sys
import glob
import struct

try:
    import dnfile
except ImportError:
    sys.exit("缺依赖: python3 -m pip install dnfile")

# 方法名 -> (期望返回值, 语义)
EXPECT = {
    "get_HardwareAccelerationRequiresPremiere": (False, "硬件转码是否仍需 Premiere"),
    "IsSupporter": (True, "是否已付费用户"),
    "UpdateSupporterKey": (True, "更新授权"),
    "IsFeatureAllowed": (True, "feature 是否放行"),
    "GetRegistrationStatus": (True, "注册状态"),
    "get_registered": (True, "缓存记录已注册"),
    "get_isValid": (True, "授权记录有效"),
}


def rva2off(pe, rva):
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + max(s.SizeOfRawData, s.Misc_VirtualSize):
            return s.PointerToRawData + (rva - s.VirtualAddress)
    raise ValueError(hex(rva))


def body(d, off):
    f = d[off]
    if (f & 0x3) == 0x2:
        return off + 1, f >> 2
    if (f & 0x3) == 0x3:
        _fl, _ms, cs, _lv = struct.unpack_from("<HHII", d, off)
        return off + 12, cs
    return off, 0


def check(dll):
    pe = dnfile.dnPE(dll, fast_load=False)
    d = open(dll, "rb").read()
    rows = []
    for t in pe.net.mdtables.tables_list:
        if t.name != "MethodDef":
            continue
        for r in t.rows:
            nm = str(r.Name)
            if nm not in EXPECT:
                continue
            off = rva2off(pe, r.Rva) if r.Rva else None
            if off is None:
                continue
            co, cs = body(d, off)
            code = d[co:co + cs]
            # 找最后的 ldc.i4 + ret
            val = None
            for i in range(len(code) - 2, -1, -1):
                if code[i] in (0x16, 0x17) and code[i + 1] == 0x2A:
                    val = code[i] == 0x17
                    break
            want, desc = EXPECT[nm]
            got = "未知" if val is None else ("true" if val else "false")
            ok = "" if val is None else ("✅" if val == want else "❌")
            rows.append((nm, desc, got, ok))
    return rows


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("dll", nargs="?")
    ap.add_argument("--dir")
    a = ap.parse_args()
    targets = []
    if a.dll:
        targets.append(a.dll)
    if a.dir:
        targets += glob.glob(os.path.join(a.dir, "**", "Emby.Server.Implementations.dll"), recursive=True)
    targets = [t for t in targets if os.path.isfile(t)]
    if not targets:
        ap.print_help()
        return 1
    for dll in targets:
        print(f"\n=== {dll}")
        rows = check(dll)
        if not rows:
            print("  未找到目标方法")
            continue
        print(f"  {'方法':44s} {'当前':6s} {'期望':6s} {'语义'}")
        print("  " + "-" * 92)
        for nm, desc, got, ok in rows:
            want = "true" if EXPECT[nm][0] else "false"
            print(f"  {nm:44s} {got:6s} {want:6s} {ok}  {desc}")
        bad = [r for r in rows if r[3] == "❌"]
        if not bad:
            print("\n  ✅ 补丁生效，Premiere 已解锁")
        else:
            print(f"\n  ❌ 有 {len(bad)} 个方法未达期望值: " + ", ".join(r[0] for r in bad))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
