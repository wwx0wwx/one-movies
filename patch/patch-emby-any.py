#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Emby Premiere 通用破解补丁 —— 跨平台（macOS / Linux / Windows）

原理（macOS 真机实测）：
  Emby 判定 Premiere 靠读「feature 列表」里有没有某 feature id。
  改法统一：把 bool 方法的返回常量翻成目标值，或把同步 getter 的
  「是否还需 Premiere」翻成 false。

关键：**只改返回类型为 bool 的方法**。返回 Task<T> 的异步方法不能直接
写 ldc.i4.1; ret —— 那会让 CLR 抛 invalid program（实测踩过）。

用法:
  python3 patch-emby-any.py <dll>
  python3 patch-emby-any.py <dll> --restore
  python3 patch-emby-any.py <dll> --dry-run
  python3 patch-emby-any.py --dir /opt/emby-server/system

依赖: pip install dnfile
"""
import os
import struct
import sys
import shutil
import glob

try:
    import dnfile
except ImportError:
    sys.exit("缺少依赖，先执行: python3 -m pip install dnfile")

# 期望值: True => ldc.i4.1(0x17); False => ldc.i4.0(0x16)
FORCE = {
    "IsSupporter": True,
    "UpdateSupporterKey": True,
    "IsFeatureAllowed": True,
    "GetRegistrationStatus": True,
    "get_registered": True,
    "get_isValid": True,
    "get_HardwareAccelerationRequiresPremiere": False,
}

ELEM_BOOL = 0x02


def rva2off(pe, rva):
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + max(s.SizeOfRawData, s.Misc_VirtualSize):
            return s.PointerToRawData + (rva - s.VirtualAddress)
    raise ValueError(f"rva {rva:#x} 未映射")


def sig_bytes(sig):
    for attr in ("value", "data", "raw"):
        if hasattr(sig, attr):
            v = getattr(sig, attr)
            if isinstance(v, str):
                try:
                    return bytes.fromhex(v)
                except ValueError:
                    continue
            if isinstance(v, (bytes, bytearray)):
                return bytes(v)
    return None


def returns_bool(sig):
    raw = sig_bytes(sig)
    if not raw or len(raw) < 3:
        return None
    i = 1
    conv = raw[0]
    if conv & 0x10:  # 泛型方法
        i += 1
    i += 1  # argc
    if i >= len(raw):
        return None
    return raw[i] == ELEM_BOOL


def body(d, off):
    f = d[off]
    if (f & 0x3) == 0x2:
        return off + 1, f >> 2
    if (f & 0x3) == 0x3:
        _fl, _ms, cs, _lv = struct.unpack_from("<HHII", d, off)
        return off + 12, cs
    return None, 0


def patch_dll(dll, dry=False):
    pe = dnfile.dnPE(dll, fast_load=False)
    d = bytearray(open(dll, "rb").read())
    report, seen = [], set()
    for t in pe.net.mdtables.tables_list:
        if t.name != "MethodDef":
            continue
        for r in t.rows:
            nm = str(r.Name)
            if nm not in FORCE or not r.Rva:
                continue
            want = FORCE[nm]
            isbool = returns_bool(r.Signature)
            key = (nm, r.Rva)
            if key in seen:
                continue
            seen.add(key)
            if isbool is False:
                report.append((nm, "返回非 bool（异步），跳过以免崩"))
                continue
            off = rva2off(pe, r.Rva)
            co, cs = body(d, off)
            if not co or cs < 2:
                report.append((nm, f"方法体异常 cs={cs}"))
                continue
            code = d[co:co + cs]
            target = 0x17 if want else 0x16
            # 从后往前找 ldc.i4.x ; ret
            pos = None
            for i in range(cs - 2, -1, -1):
                if code[i] in (0x16, 0x17) and code[i + 1] == 0x2A:
                    pos = i
                    break
            if pos is None:
                # 退路：ldfld;ret 这类纯字段 getter，改成 ldc.i4.1;ret
                if len(code) >= 6 and code[-6] == 0x7B and code[-1] == 0x2A:
                    # tiny 方法要把 code size 缩到 2；只在 ret 后补 nop 会让
                    # CLR 在部分 getter 上报 invalid program（4.10.2 实测）。
                    if (d[off] & 0x3) == 0x2:
                        d[off] = (2 << 2) | 0x2
                        d[co:co + 2] = bytes([target, 0x2A])
                    else:
                        d[co:co + 2] = bytes([target, 0x2A])
                        for k in range(co + 2, co + cs):
                            d[k] = 0x00
                    report.append((nm, f"ldfld-getter -> {target:#04x};ret"))
                    continue
                report.append((nm, "无可识别结尾"))
                continue
            if code[pos] == target:
                report.append((nm, f"已是 {target:#04x}"))
                continue
            d[co + pos] = target
            report.append((nm, f"IL[{pos:#x}] {code[pos]:#04x}->{target:#04x}"))
    if not dry:
        bk = dll + ".orig"
        if not os.path.exists(bk):
            shutil.copy2(dll, bk)
        open(dll, "wb").write(d)
    return report


def main():
    argv = sys.argv[1:]
    restore = "--restore" in argv
    dry = "--dry-run" in argv
    dirs = []
    if "--dir" in argv:
        dirs.append(argv[argv.index("--dir") + 1])
    files = [a for a in argv if a.endswith(".dll")]
    for dd in dirs:
        files += glob.glob(os.path.join(dd, "**", "Emby.Server.Implementations.dll"), recursive=True)
    files = [f for f in files if os.path.isfile(f)]
    if not files:
        print(__doc__)
        return 1
    for dll in files:
        print(f"\n=== {dll}")
        if restore:
            if os.path.exists(dll + ".orig"):
                shutil.copy2(dll + ".orig", dll)
                print("  已还原（.orig 保留，可反复回滚）")
            else:
                print("  无 .orig 备份")
            continue
        for nm, msg in patch_dll(dll, dry):
            mark = "[OK]" if "->" in msg else "[--]"
            print(f"  {mark}  {nm:42s} {msg}")
        if dry:
            print("  (dry-run 未写入)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
