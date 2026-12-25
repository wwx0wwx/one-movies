#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Strict, read-only verifier for the Linux Emby Premiere patch."""

import argparse
import glob
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR_DIR = os.path.join(HERE, "vendor")
if os.path.isdir(VENDOR_DIR) and VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)

try:
    import dnfile
except ImportError:
    sys.exit("Missing dependency. Keep vendor/ next to this script or run: python3 -m pip install dnfile")


CLASS_TARGETS = {
    "ApplicationHost": {
        "get_HardwareAccelerationRequiresPremiere": False,
    },
    "RegRecord": {
        "get_registered": True,
        "get_isValid": True,
    },
    "AppStoreRegRecord": {
        "get_registered": True,
    },
    "ToneMapOptions": {
        "get_FeatureRequiresPremiere": False,
    },
}

TARGET_DLL_NAMES = (
    "Emby.Server.Implementations.dll",
    "Emby.Server.MediaEncoding.dll",
    "Emby.Server.CinemaMode.dll",
)


def rva_to_file_offset(pe, rva):
    for section in pe.sections:
        virtual_size = max(section.SizeOfRawData, section.Misc_VirtualSize)
        if section.VirtualAddress <= rva < section.VirtualAddress + virtual_size:
            return section.PointerToRawData + rva - section.VirtualAddress
    raise ValueError("RVA 0x%x is not mapped" % rva)


def body_location(data, offset):
    first = data[offset]
    if first & 0x03 == 0x02:
        return offset + 1, first >> 2, False
    if first & 0x03 == 0x03:
        flags, _max_stack, code_size, _locals = struct.unpack_from("<HHII", data, offset)
        header_size = ((flags >> 12) & 0x0F) * 4
        return offset + header_size, code_size, bool(flags & 0x0008)
    raise ValueError("unknown IL method header at 0x%x" % offset)


def type_owners(pe):
    owners = {}
    for type_row in pe.net.mdtables.TypeDef.rows:
        full_name = "%s.%s" % (type_row.TypeNamespace, type_row.TypeName)
        for method_index in type_row.MethodList:
            owners[id(method_index.row)] = full_name
    return owners


def expected_body(code_size, value):
    return bytes([0x17 if value else 0x16]) + bytes([0x00]) * (code_size - 2) + bytes([0x2A])


def classify(code, expected):
    if expected_body(len(code), expected) == code:
        return "patched"
    if expected_body(len(code), not expected) == code:
        return "opposite constant"
    if code.startswith(bytes([0x17 if expected else 0x16, 0x2A])):
        return "ret is not the final byte (invalid on .NET 8)"
    return "not a constant method"


def check_dll(path):
    pe = dnfile.dnPE(path, fast_load=False)
    with open(path, "rb") as stream:
        data = stream.read()
    owners = type_owners(pe)
    results = []

    for table in pe.net.mdtables.tables_list:
        if table.name != "MethodDef":
            continue
        for row in table.rows:
            owner = owners.get(id(row))
            if not owner or not row.Rva:
                continue
            short_owner = owner.rsplit(".", 1)[-1]
            expected = CLASS_TARGETS.get(short_owner, {}).get(str(row.Name))
            if expected is None:
                continue
            label = "%s::%s" % (owner, row.Name)
            try:
                offset = rva_to_file_offset(pe, row.Rva)
                code_offset, code_size, has_extra = body_location(data, offset)
                code = data[code_offset:code_offset + code_size]
                if has_extra:
                    status = "has exception sections"
                else:
                    status = classify(code, expected)
            except Exception as error:
                status = "error: %s" % error
            results.append((label, expected, status))

    results.sort()
    return results


def collect_dlls(explicit, directories):
    paths = [os.path.abspath(path) for path in explicit if path.endswith(".dll")]
    for directory in directories:
        for name in TARGET_DLL_NAMES:
            paths.extend(glob.glob(os.path.join(directory, "**", name), recursive=True))
    unique = []
    seen = set()
    for path in paths:
        real = os.path.realpath(path)
        if os.path.isfile(path) and real not in seen:
            unique.append(path)
            seen.add(real)
    return unique


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dll", nargs="*")
    parser.add_argument("--dir", action="append", default=[])
    args = parser.parse_args()
    dlls = collect_dlls(args.dll, args.dir)
    if not dlls:
        parser.error("no target Emby assemblies found")

    failed = False
    checked_methods = 0
    for path in dlls:
        print("\n=== %s" % path)
        results = check_dll(path)
        if not results:
            print("  [FAIL] no known Premiere target methods found")
            failed = True
            continue
        for label, expected, status in results:
            checked_methods += 1
            ok = status == "patched"
            print(
                "  [%s] %-76s expected=%-5s %s"
                % ("OK" if ok else "FAIL", label, str(expected).lower(), status)
            )
            failed |= not ok

    if failed:
        print("\nFAIL: Emby Premiere patch is incomplete or invalid.")
        return 1
    print("\nOK: %d methods verified; Emby Premiere patch is active." % checked_methods)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
