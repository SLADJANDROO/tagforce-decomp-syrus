#!/usr/bin/env python3
"""5G10.50 host verification. NO PPSSPP or PSP runtime is claimed.

Exercises the actual G1 registry, both native producer adapters, the existing
Lua 5.4 manifest loader and both callback phases with one ordinary monster.
A verified original PRX is optional to check both hook sites byte-for-byte.
"""
from __future__ import annotations
import argparse
import ctypes.util
import hashlib
import os
from pathlib import Path
import shutil
import struct
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
HASH = "6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91"
SIG = {
    0x1E684: 0x24031617, 0x1E688: 0x10430070, 0x1E68C: 0x00000000,
    0x1E84C: 0x92060000, 0x1E890: 0x0C012790,
    0x1FD74: 0x240419EF, 0x1FD78: 0x10440060, 0x1FD7C: 0x00000000,
    0x1FEFC: 0x3C020011, 0x1FE9C: 0x24030001, 0x200A0: 0x0C012790,
    0x20650: 0x0C007644, 0x20680: 0x0C007CC9,
}


def run(cmd: list[str]) -> None:
    subprocess.run(cmd, cwd=ROOT, check=True)


def verify_native(path: Path) -> None:
    blob = path.read_bytes()
    assert hashlib.sha256(blob).hexdigest() == HASH, "Wrong or patched PRX"
    for offset, expected in SIG.items():
        actual = struct.unpack_from("<I", blob, offset + 0x60)[0]
        assert actual == expected, f"MIPS signature at 0x{offset:X}: expected {expected:08X}, got {actual:08X}"
    assert (SIG[0x1E890] & 0x3FFFFFF) << 2 == 0x49E40
    assert (SIG[0x200A0] & 0x3FFFFFF) << 2 == 0x49E40
    print(f"PASS original PRX: {len(SIG)} fixed MIPS words, Normal and Special both reach 0x49E40")
    tampered = bytearray(blob)
    tampered[0x1E684 + 0x60] ^= 1
    assert hashlib.sha256(tampered).hexdigest() != HASH
    print("PASS original hash negative-control")


def lua_link_args() -> tuple[list[str], list[str]]:
    v = ROOT / "vendor" / "lua54"
    if (v / "lua.h").is_file():
        names = "lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib".split()
        return ["-Ivendor/lua54"], [str(v / (name + ".c")) for name in names]
    for package in ("lua5.4", "lua-5.4"):
        if shutil.which("pkg-config") and subprocess.run(["pkg-config", "--exists", package]).returncode == 0:
            flags = subprocess.check_output(["pkg-config", "--cflags", "--libs", package], text=True).split()
            return ["-Itests/host_lua_headers"], flags
    lib = ctypes.util.find_library("lua5.4") or ctypes.util.find_library("lua-5.4")
    if lib:
        return ["-Itests/host_lua_headers"], ["-l:" + lib]
    for absolute in ("/usr/lib/x86_64-linux-gnu/liblua5.4.so.0", "/usr/lib64/liblua-5.4.so"):
        if Path(absolute).exists():
            return ["-Itests/host_lua_headers"], [absolute]
    raise RuntimeError("Host Lua 5.4 not found; use the vendored Lua 5.4 source for tests")


def host_tests() -> None:
    run(["make", "LUA_NATIVE_V2=1", "ACTIVE_CARD_IDS=", "prepare-metadata"])
    cflags = ["-std=gnu99", "-O0", "-Wall", "-Wextra", "-Werror", "-fno-pie", "-no-pie", "-pthread", "-Iinclude", "-Ibuild",
              "-DTF1_HOST_TEST", "-DTF1_LUA_MINIMAL_TEST", "-DTF1_LUA_NATIVE_V2", "-DTF1_DYNAMIC_CARDS",
              "-DTF1_LUA_RUNTIME_CTX", "-DTF1_LUA_COST_V1", "-DTF1_FUSION_TRIGGER_PROBE",
              "-DTF1_NATIVE_NORMAL_TRIGGER_PROBE", "-DTF1_NATIVE_MULTI_TRIGGER_PROBE",
              "-DTF1_MULTI_PROBE_CARD_ID=6834", "-DTF1_NORMAL_PROBE_CARD_ID=6834",
              "-DTF1_FTP_AB_VARIANT=1"]
    with tempfile.TemporaryDirectory(prefix="tf1-5g1050-") as td:
        bare = str(Path(td) / "broker")
        run(["cc", *cflags,
             "src/tf1_multi_trigger_probe.c", "src/tf1_fusion_trigger_probe.c",
             "src/tf1_normal_trigger_probe.c", "src/tf1_registry.c",
             "tests/test_tf1_multi_trigger_probe.c", "-o", bare])
        run([bare])
        includes, lua_link = lua_link_args()
        executable = str(Path(td) / "lua")
        run(["cc", *cflags, "-DTF1_LUA_FIELD_QUERY", "-DTF1_LUA_NATIVE_SELECTION", "-DTF1_LUA_R5_LUA_BRIDGE",
             *includes,
             "src/tf1_lua_engine.c", "src/tf1_lua_native.c", "src/tf1_registry.c",
             "src/tf1_fusion_trigger_probe.c", "src/tf1_normal_trigger_probe.c", "src/tf1_multi_trigger_probe.c",
             "tests/test_5g10_50_multi_lua.c", *lua_link, "-lm", "-o", executable])
        run([executable])
    print("PASS 5G10.50: one G1 for native code 6 + 8; Lua script loaded as ordinary monster; resolves tested")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--original", type=Path, help="optional untouched EU libduel_eng.prx")
    parser.add_argument("--no-host", action="store_true", help="only check original PRX signatures")
    args = parser.parse_args()
    if args.original:
        verify_native(args.original)
    if not args.no_host:
        host_tests()
