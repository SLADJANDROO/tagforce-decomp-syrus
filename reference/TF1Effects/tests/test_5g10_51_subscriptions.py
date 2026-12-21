#!/usr/bin/env python3
"""5G10.51 host checks; no PSPDEV or PPSSPP run is claimed."""
import argparse
from pathlib import Path
import tempfile
from test_5g10_50_multi import ROOT, run, verify_native, lua_link_args

FLAGS=["-std=gnu99", "-O0", "-Wall", "-Wextra", "-Werror", "-fno-pie", "-no-pie", "-pthread", "-Iinclude", "-Ibuild",
       "-DTF1_HOST_TEST", "-DTF1_LUA_MINIMAL_TEST", "-DTF1_LUA_NATIVE_V2", "-DTF1_DYNAMIC_CARDS",
       "-DTF1_LUA_RUNTIME_CTX", "-DTF1_LUA_COST_V1", "-DTF1_FUSION_TRIGGER_PROBE",
       "-DTF1_NATIVE_NORMAL_TRIGGER_PROBE", "-DTF1_NATIVE_MULTI_TRIGGER_PROBE", "-DTF1_NATIVE_TRIGGER_SUBSCRIPTIONS",
       "-DTF1_FTP_AB_VARIANT=1"]
SRC=["src/tf1_multi_trigger_probe.c", "src/tf1_fusion_trigger_probe.c", "src/tf1_normal_trigger_probe.c", "src/tf1_registry.c"]

def test_host():
    run(["make", "LUA_NATIVE_V2=1", "ACTIVE_CARD_IDS=", "prepare-metadata"])
    with tempfile.TemporaryDirectory(prefix="tf1-5g1051-") as tmp:
        run(["cc", *FLAGS, *SRC, "tests/test_5g10_51_subscriptions.c", "-o", tmp+"/registry"])
        run([tmp+"/registry"])
        includes,libs=lua_link_args()
        run(["cc", *FLAGS, "-DTF1_LUA_FIELD_QUERY", "-DTF1_LUA_NATIVE_SELECTION", "-DTF1_LUA_R5_LUA_BRIDGE", *includes,
             "src/tf1_lua_engine.c", "src/tf1_lua_native.c", *SRC,
             "tests/test_5g10_51_subscriptions_lua.c", *libs, "-lm", "-o", tmp+"/lua"])
        run([tmp+"/lua"])
    print("PASS 5G10.51 host: native registry + real Lua multi-card subscriptions")

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--original",type=Path)
    a=parser.parse_args()
    if a.original: verify_native(a.original)
    test_host()
