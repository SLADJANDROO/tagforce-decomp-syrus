#!/usr/bin/env python3
import os
"""Host-check Lua helpers in the real TF1 worker bridge and resolve(ctx)."""
from pathlib import Path
import subprocess
import sys
root = Path(__file__).resolve().parents[1]

def run(args):
    subprocess.run(args, cwd=root, check=True, timeout=90)

run([sys.executable, 'tools/embed_lua_collections.py', '--check'])
if os.environ.get("TF1_BATCH_METADATA_READY") != "1":
    run([sys.executable, 'tools/generate_lua_original_groups.py'])
    run(['make', 'LUA_NATIVE_V2=1', 'ACTIVE_CARD_IDS=', 'prepare-metadata'])
cmd = ['cc', '-std=gnu99','-O0','-g','-Wall','-Wextra','-Werror',
       '-fno-pie','-no-pie','-pthread',
       '-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2','-DTF1_LUA_RUNTIME_CTX',
       '-Iinclude','-Ibuild', 'src/tf1_lua_engine.c','src/tf1_lua_native.c',
       'src/tf1_registry.c','tests/test_5g6_collections.c']
vendor = root / 'vendor/lua54'
if (vendor/'lua.h').exists():
    cmd += ['-Ivendor/lua54']
    names = 'lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(vendor/(name+'.c')) for name in names]
else:
    library = Path('/usr/lib/x86_64-linux-gnu/liblua5.4.so.0')
    if not library.exists():
        sys.exit('Lua 5.4 not found: run make lua-setup')
    cmd += ['-Itests/host_lua_headers',str(library)]
cmd += ['-lm','-o','build/5g6_collections_host_test']
run(cmd)
run(['build/5g6_collections_host_test'])
print('5G6 helper integration PASS; PSP runtime not executed')
