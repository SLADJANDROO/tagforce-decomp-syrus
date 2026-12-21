#!/usr/bin/env python3
import os
"""Build/link actual 5G6.1 C bridge with mock SDK natives and the real Lua engine."""
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[1]
def run(a): subprocess.run(a,cwd=root,check=True,timeout=90)
run([sys.executable,'tools/embed_lua_collections.py','--check'])
if os.environ.get("TF1_BATCH_METADATA_READY") != "1":
    run([sys.executable,'tools/generate_lua_original_groups.py'])
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
cmd=['cc','-std=gnu99','-O0','-g','-Wall','-Wextra','-Werror','-fno-pie','-no-pie','-pthread',
     '-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2','-DTF1_LUA_RUNTIME_CTX','-DTF1_LUA_FIELD_QUERY',
     '-Iinclude','-Ibuild','src/tf1_lua_engine.c','src/tf1_lua_native.c','src/tf1_lua_field.c','src/tf1_registry.c',
     'tests/test_5g6_1_monsters.c']
v=root/'vendor/lua54'
if (v/'lua.h').exists():
    cmd+=['-Ivendor/lua54']
    names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(v/(x+'.c')) for x in names]
else:
    lib=Path('/usr/lib/x86_64-linux-gnu/liblua5.4.so.0')
    if not lib.exists(): sys.exit('no system Lua or vendored sources')
    cmd+=['-Itests/host_lua_headers',str(lib)]
cmd+=['-lm','-o','build/5g61_monsters_host']
run(cmd);run(['build/5g61_monsters_host'])
print('5G6.1 host PASS (PSP runtime remains untested)')
