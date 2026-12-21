#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
root=Path(__file__).resolve().parents[1]
def run(args,timeout=130):
    subprocess.run(args,cwd=root,check=True,timeout=timeout)
if os.environ.get('TF1_BATCH_METADATA_READY')!='1':
    (root/'build').mkdir(exist_ok=True)
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
cmd=['cc','-std=gnu99','-O0','-g','-Wall','-Wextra','-Werror','-fno-pie','-no-pie','-pthread',
'-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2','-DTF1_DYNAMIC_CARDS',
'-DTF1_LUA_RUNTIME_CTX','-DTF1_LUA_COST_V1','-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION','-DTF1_LUA_R5_LUA_BRIDGE','-DTF1_FUSION_TRIGGER_PROBE',
'-Iinclude','-Ibuild','src/tf1_lua_engine.c','src/tf1_lua_native.c','src/tf1_registry.c','src/tf1_fusion_trigger_probe.c','tests/test_5g10_6_explicit_on.c']
V=root/'vendor/lua54'
if (V/'lua.h').exists():
    cmd+=['-Ivendor/lua54'];names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(V/(x+'.c')) for x in names]
else:
    lib=Path('/usr/lib/x86_64-linux-gnu/liblua5.4.so.0');assert lib.exists()
    cmd+=['-Itests/host_lua_headers',str(lib)]
cmd+=['-lm','-o','build/5g106_explicit_on_host']
run(cmd);run(['build/5g106_explicit_on_host'])
print('5G10.6 explicit on event Group 1 only PASS (PPSSPP pending)')
