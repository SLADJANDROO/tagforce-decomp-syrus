#!/usr/bin/env python3
import os
"""Docker-free host native cost regression test; never claims PSP runtime."""
from pathlib import Path
import subprocess
root=Path(__file__).resolve().parents[1]
def run(args, timeout=120):
    subprocess.run(args,cwd=root,check=True,timeout=timeout)
if os.environ.get("TF1_BATCH_METADATA_READY") != "1":
    run(['python3','tools/generate_lua_original_groups.py'])
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
cmd=['cc','-std=gnu99','-O0','-g','-Wall','-Wextra','-Werror','-fno-pie','-no-pie','-pthread',
     '-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2',
     '-DTF1_LUA_RUNTIME_CTX','-DTF1_LUA_COST_V1','-DTF1_LUA_FIELD_QUERY',
     '-Iinclude','-Ibuild','src/tf1_lua_engine.c','src/tf1_lua_native.c',
     'src/tf1_registry.c','tests/test_5g7_1_dynamic_costs.c']
V=root/'vendor/lua54'
if (V/'lua.h').exists():
    cmd+=['-Ivendor/lua54']
    names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(V/(x+'.c')) for x in names]
else:
    lib=Path('/usr/lib/x86_64-linux-gnu/liblua5.4.so.0')
    if not lib.exists(): raise SystemExit('Lua 5.4 library missing')
    cmd+=['-Itests/host_lua_headers',str(lib)]
cmd+=['-lm','-o','build/5g71_dynamic_costs_host']
run(cmd)
run(['build/5g71_dynamic_costs_host'])
print('5G7.1 dynamic cost host tests PASS (PSP runtime NOT tested)')
