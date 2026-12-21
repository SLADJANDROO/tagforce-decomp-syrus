#!/usr/bin/env python3
from pathlib import Path
import subprocess
import sys
R=Path(__file__).resolve().parents[1]
def run(args): subprocess.run(args,cwd=R,check=True,timeout=35)
run(['python3','tools/generate_lua_original_groups.py'])
run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
cmd=['cc','-std=gnu99','-O0','-g','-Wall','-Wextra','-Werror','-fno-pie','-no-pie',
'-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2','-DTF1_LUA_COST_V1',
'-Iinclude','-Ibuild',
'src/tf1_lua_engine.c','src/tf1_lua_native.c','src/tf1_registry.c','tests/test_5g3_native.c']
V=R/'vendor/lua54'
if (V/'lua.h').exists():
    cmd+=['-Ivendor/lua54']
    names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(V/(x+'.c')) for x in names]
else:
    lib=Path('/usr/lib/x86_64-linux-gnu/liblua5.4.so.0')
    if not lib.exists(): sys.exit('No host Lua 5.4 library; run make lua-setup')
    cmd+=['-Itests/host_lua_headers',str(lib)]
cmd+=['-lm','-o','build/5g4_lp_cost_host_test']
run(cmd)
run(['build/5g4_lp_cost_host_test'])
run(['python3','tests/test_5g2_2_boot_path.py'])
print('5G4 LP cost host tests PASS; PSP runtime not executed')
