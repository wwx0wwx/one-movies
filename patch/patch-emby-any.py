#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Patch Emby Server Premiere checks in a Linux installation or package tree.

Only bool-returning methods are rewritten. Their code size and method header
stay unchanged, while the body becomes:

    ldc.i4.0/1; nop...; ret

The final RET must remain the last byte of the method body. Putting NOPs
after RET makes .NET 8 reject the tiny getter with InvalidProgramException.

Typical usage:
  python3 patch-emby-any.py --dir /opt/emby-server/system
  python3 patch-emby-any.py --dry-run --dir /opt/emby-server/system
  python3 patch-emby-any.py --restore --dir /opt/emby-server/system

Dependencies: bundled in vendor/ (dnfile + pefile); falls back to `pip install dnfile`
"""

import argparse
import glob
import os
import shutil
import struct
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
VENDOR_DIR = os.path.join(HERE, "vendor")
if os.path.isdir(VENDOR_DIR) and VENDOR_DIR not in sys.path:
    sys.path.insert(0, VENDOR_DIR)

try:
    import dnfile
except ImportError:
    sys.exit("Missing dependency. Keep vendor/ next to this script or run: python3 -m pip install dnfile")


# short type name -> {method name: desired bool return value}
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

# Assemblies present in the bundled Emby 4.10.2 package that contain checks.
TARGET_DLL_NAMES = (
    "Emby.Server.Implementations.dll",
    "Emby.Server.MediaEncoding.dll",
    "Emby.Server.CinemaMode.dll",
)

ELEM_BOOL = 0x02
OP_LDC_I4_0 = 0x16
OP_LDC_I4_1 = 0x17
OP_NOP = 0x00
OP_RET = 0x2A


def read_compressed_uint(data, offset):
    first = data[offset]
    if first & 0x80 == 0:
        return (first, offset + 1)
    if first & 0xC0 == 0x80:
        return (((first & 0x3F) << 8) | data[offset + 1], offset + 2)
    if first & 0xE0 == 0xC0:
        value = ((first & 0x1F) << 24) | (data[offset + 1] << 16)
        value |= data[offset + 2] << 8 | data[offset + 3]
        return (value, offset + 4)
    raise ValueError("invalid compressed unsigned integer")


def signature_bytes(signature):
    for attribute in ("value", "data", "raw"):
        value = getattr(signature, attribute, None)
        if isinstance(value, (bytes, bytearray)):
            return bytes(value)
        if isinstance(value, str):
            try:
                return bytes.fromhex(value)
            except ValueError:
                pass
    return None


def returns_bool(signature):
    raw = signature_bytes(signature)
    if not raw:
        return False
    try:
        offset = 1
        calling_convention = raw[0]
        if calling_convention & 0x10:
            _generic_count, offset = read_compressed_uint(raw, offset)
        _argument_count, offset = read_compressed_uint(raw, offset)
        return offset < len(raw) and raw[offset] == ELEM_BOOL
    except (IndexError, ValueError):
        return False


def rva_to_file_offset(pe, rva):
    for section in pe.sections:
        virtual_size = max(section.SizeOfRawData, section.Misc_VirtualSize)
        if section.VirtualAddress <= rva < section.VirtualAddress + virtual_size:
            return section.PointerToRawData + rva - section.VirtualAddress
    raise ValueError("RVA 0x%x is not mapped to a file section" % rva)


def method_body_location(data, offset):
    first = data[offset]
    if first & 0x03 == 0x02:
        return offset + 1, first >> 2, False
    if first & 0x03 == 0x03:
        flags, _max_stack, code_size, _locals = struct.unpack_from("<HHII", data, offset)
        header_size = ((flags >> 12) & 0x0F) * 4
        return offset + header_size, code_size, bool(flags & 0x0008)
    raise ValueError("unknown IL method header at 0x%x" % offset)


def metadata_mvid(pe):
    try:
        return bytes(pe.net.mdtables.Module.rows[0].Mvid.data).hex()
    except (AttributeError, IndexError, TypeError):
        return None


def file_mvid(path):
    try:
        return metadata_mvid(dnfile.dnPE(path, fast_load=False))
    except Exception:
        return None


def type_owners(pe):
    owners = {}
    for type_row in pe.net.mdtables.TypeDef.rows:
        full_name = "%s.%s" % (type_row.TypeNamespace, type_row.TypeName)
        for method_index in type_row.MethodList:
            owners[id(method_index.row)] = full_name
    return owners


def find_targets(pe):
    owners = type_owners(pe)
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
            yield owner, str(row.Name), expected, row


def constant_body(code_size, value):
    if code_size < 2:
        raise ValueError("method code is too small")
    opcode = OP_LDC_I4_1 if value else OP_LDC_I4_0
    return bytes([opcode]) + bytes([OP_NOP]) * (code_size - 2) + bytes([OP_RET])


def is_constant_body(code, value):
    return len(code) >= 2 and code == constant_body(len(code), value)


def backup_is_current(dll, backup):
    if not os.path.exists(backup):
        return False
    current_mvid = file_mvid(dll)
    backup_mvid = file_mvid(backup)
    return current_mvid is None or backup_mvid == current_mvid


def write_atomic(path, data):
    directory = os.path.dirname(os.path.abspath(path))
    stat = os.stat(path)
    handle, temporary = tempfile.mkstemp(prefix=".emby-patch-", dir=directory)
    try:
        with os.fdopen(handle, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temporary, stat.st_mode)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def patch_dll(path, dry_run):
    pe = dnfile.dnPE(path, fast_load=False)
    with open(path, "rb") as stream:
        original = stream.read()
    data = bytearray(original)
    report = []
    failures = []

    for owner, name, expected, row in find_targets(pe):
        label = "%s::%s" % (owner, name)
        if not returns_bool(row.Signature):
            failures.append((label, "return type is not bool"))
            continue
        try:
            offset = rva_to_file_offset(pe, row.Rva)
            code_offset, code_size, has_extra_sections = method_body_location(data, offset)
        except (IndexError, struct.error, ValueError) as error:
            failures.append((label, str(error)))
            continue
        if has_extra_sections:
            failures.append((label, "exception sections are present; refusing unsafe rewrite"))
            continue
        if code_size < 2:
            failures.append((label, "code size is smaller than 2 bytes"))
            continue

        old_code = bytes(data[code_offset:code_offset + code_size])
        new_code = constant_body(code_size, expected)
        if old_code == new_code:
            report.append((label, "already %s" % str(expected).lower()))
            continue
        data[code_offset:code_offset + code_size] = new_code
        report.append((
            label,
            "IL[0x0] -> %s; nop x%d; ret"
            % ("ldc.i4.1" if expected else "ldc.i4.0", code_size - 2),
        ))

    report.sort()
    failures.sort()
    if not dry_run and data != original:
        backup = path + ".orig"
        if not backup_is_current(path, backup):
            shutil.copy2(path, backup)
        write_atomic(path, bytes(data))
    return report, failures


def restore_dll(path, dry_run):
    backup = path + ".orig"
    if not os.path.exists(backup):
        return False, "backup not found: %s" % backup
    if not dry_run:
        with open(backup, "rb") as stream:
            write_atomic(path, stream.read())
    return True, "restored from %s" % backup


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
    parser.add_argument("dll", nargs="*", help="explicit Emby assembly path")
    parser.add_argument("--dir", action="append", default=[], help="search this directory recursively")
    parser.add_argument("--restore", action="store_true", help="restore .orig backups")
    parser.add_argument("--dry-run", action="store_true", help="report without writing")
    args = parser.parse_args()

    dlls = collect_dlls(args.dll, args.dir)
    if not dlls:
        parser.error("no target Emby assemblies found")

    failed = False
    for path in dlls:
        print("\n=== %s" % path)
        if args.restore:
            ok, message = restore_dll(path, args.dry_run)
            print("  [%s] %s" % ("OK" if ok else "FAIL", message))
            failed |= not ok
            continue

        try:
            report, failures = patch_dll(path, args.dry_run)
        except Exception as error:
            print("  [FAIL] %s" % error)
            failed = True
            continue
        if not report and not failures:
            print("  [FAIL] no known Premiere target methods found")
            failed = True
        for label, message in report:
            print("  [OK]   %-76s %s" % (label, message))
        for label, message in failures:
            print("  [FAIL] %-76s %s" % (label, message))
        if args.dry_run:
            print("  (dry-run: no files were written)")
        failed |= bool(failures)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
