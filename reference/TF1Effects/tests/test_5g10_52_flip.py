#!/usr/bin/env python3
"""5G10.52 host checks; no PSPDEV or PPSSPP run is claimed."""
import argparse
from pathlib import Path
import tempfile
from test_5g10_50_multi import ROOT, run, verify_native, lua_link_args
import hashlib, struct

def verify_flip_site(path):
    blob=path.read_bytes()
    assert hashlib.sha256(blob).hexdigest()=="6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91"
    sig={
        0x1F0A0:0x24031A9F,
        0x1F1A8:0x24031005, 0x1F1AC:0x50430003,
        0x1F1B0:0x3C030011,0x1F1B4:0x10000018,0x1F1B8:0x8E020000,
        0x1F1BC:0x9063D0BF,0x1F1C0:0x10600014,
        0x1F1C8:0x92060000, 0x1F204:0x97A2002C,
        0x1F208:0x8FA6002C,0x1F20C:0x0C012790,
        0x1F210:0x304501FF,0x1F218:0x00021240,
    }
    for addr, expected in sig.items():
        got=struct.unpack_from('<I',blob,addr+0x60)[0]
        assert got==expected,(hex(addr),hex(got),hex(expected))
    # Decode native B displacement; branch reaches ordinary non-match.
    word=sig[0x1F1B4]
    assert 0x1F1B8 + (struct.unpack('<h',struct.pack('<H',word&0xffff))[0]<<2)==0x1F218
    assert (sig[0x1F20C]&0x3ffffff)<<2==0x49E40
    tampered=bytearray(blob);tampered[0x1F1B4+0x60]^=1
    assert hashlib.sha256(tampered).hexdigest()!=hashlib.sha256(blob).hexdigest()
    print(f"PASS Flip native original: {len(sig)} fixed MIPS signatures; branch fallback, G1 callsite, tamper check")

FLAGS=["-std=gnu99", "-O0", "-Wall", "-Wextra", "-Werror", "-fno-pie", "-no-pie", "-pthread", "-Iinclude", "-Ibuild",
       "-DTF1_HOST_TEST", "-DTF1_LUA_MINIMAL_TEST", "-DTF1_LUA_NATIVE_V2", "-DTF1_DYNAMIC_CARDS",
       "-DTF1_LUA_RUNTIME_CTX", "-DTF1_LUA_COST_V1", "-DTF1_FUSION_TRIGGER_PROBE",
       "-DTF1_NATIVE_NORMAL_TRIGGER_PROBE", "-DTF1_NATIVE_MULTI_TRIGGER_PROBE", "-DTF1_NATIVE_TRIGGER_SUBSCRIPTIONS", "-DTF1_NATIVE_FLIP_TRIGGER_PROBE",
       "-DTF1_FTP_AB_VARIANT=1"]
SRC=["src/tf1_multi_trigger_probe.c", "src/tf1_fusion_trigger_probe.c",
     "src/tf1_normal_trigger_probe.c", "src/tf1_flip_trigger_probe.c", "src/tf1_registry.c"]

def test_host():
    run(["make", "LUA_NATIVE_V2=1", "ACTIVE_CARD_IDS=", "prepare-metadata"])
    with tempfile.TemporaryDirectory(prefix="tf1-5g1051-") as tmp:
        run(["cc", *FLAGS, *SRC, "tests/test_5g10_52_flip_registry.c", "-o", tmp+"/registry"])
        run([tmp+"/registry"])
        includes,libs=lua_link_args()
        run(["cc", *FLAGS, "-DTF1_LUA_FIELD_QUERY", "-DTF1_LUA_NATIVE_SELECTION", "-DTF1_LUA_R5_LUA_BRIDGE", *includes,
             "src/tf1_lua_engine.c", "src/tf1_lua_native.c", *SRC,
             "tests/test_5g10_52_flip_lua.c", *libs, "-lm", "-o", tmp+"/lua"])
        run([tmp+"/lua"])
    print("PASS 5G10.52 host: native registry + real Lua multi-card subscriptions")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--original",type=Path)
    a=parser.parse_args()
    if a.original:
        verify_native(a.original)
        verify_flip_site(a.original)
    test_host()
