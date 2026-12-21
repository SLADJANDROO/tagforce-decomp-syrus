#!/usr/bin/env python3
import os
from pathlib import Path
import subprocess
import sys
R=Path(__file__).resolve().parents[1]
def run(cmd): subprocess.run(cmd,cwd=R,check=True,timeout=60)
if os.environ.get("TF1_BATCH_METADATA_READY") != "1":
    run(['python3','tools/generate_lua_original_groups.py'])
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
cmd=['cc','-std=gnu99','-O0','-g','-Wall','-Wextra','-Werror','-fno-pie','-no-pie','-pthread',
 '-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2','-DTF1_LUA_RUNTIME_CTX',
 '-Iinclude','-Ibuild','src/tf1_lua_engine.c','src/tf1_lua_native.c','src/tf1_registry.c','tests/test_5g5_runtime_context.c']
V=R/'vendor/lua54'
if (V/'lua.h').exists():
    cmd+=['-Ivendor/lua54']
    names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(V/(x+'.c')) for x in names]
else:
    lib=Path('/usr/lib/x86_64-linux-gnu/liblua5.4.so.0')
    if not lib.exists(): sys.exit('No host Lua 5.4 library; run make lua-setup')
    cmd+=['-Itests/host_lua_headers',str(lib)]
cmd+=['-lm','-o','build/5g5_runtime_context_host_test']
run(cmd)
run(['build/5g5_runtime_context_host_test'])
cmd.insert(cmd.index('-Iinclude'),'-DTF1_LUA_COST_V1')
cmd[cmd.index('build/5g5_runtime_context_host_test')]='build/5g5_runtime_context_with_cost_host_test'
run(cmd)
run(['build/5g5_runtime_context_with_cost_host_test'])
# Explicit feature-off check: runtime functions are rejected and never registered.
off=[x for x in cmd if x not in ('-DTF1_LUA_RUNTIME_CTX','-DTF1_LUA_COST_V1')]
off=[x.replace('tests/test_5g5_runtime_context.c','tests/test_5g5_feature_off.c')
       .replace('build/5g5_runtime_context_with_cost_host_test','build/5g5_feature_off_host_test') for x in off]
off.remove('src/tf1_lua_native.c')
off.remove('src/tf1_registry.c')
run(off)
run(['build/5g5_feature_off_host_test'])
print('5G5 host suite PASS (runtime on/off, LP cost on/off); PSP runtime not executed')
