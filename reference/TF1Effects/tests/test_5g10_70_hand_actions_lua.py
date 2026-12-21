#!/usr/bin/env python3
"""Real Lua + existing SDK adapters, no PPSSPP or game execution."""
from pathlib import Path
import os, subprocess, tempfile
ROOT=Path(__file__).resolve().parents[1]
def run(args):subprocess.run(args,cwd=ROOT,check=True,timeout=150)
if os.environ.get('TF1_BATCH_METADATA_READY')!='1':run(['make','prepare-metadata'])
with tempfile.TemporaryDirectory(prefix='tf1-hand-actions-') as tmp:
    flags=['-std=gnu99','-O0','-Wall','-Wextra','-Werror','-fno-pie','-no-pie','-pthread',
      '-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2','-DTF1_LUA_RUNTIME_CTX',
      '-DTF1_LUA_COST_V1','-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION','-Iinclude','-Ibuild','-Ivendor/lua54']
    sources=['src/tf1_lua_engine.c','src/tf1_lua_native.c','src/tf1_registry.c',
      'src/tf1_resolution_inputs.c','tests/test_5g10_70_hand_actions_lua.c']
    names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    run(['cc',*flags,*sources,*[str(ROOT/'vendor/lua54'/f'{n}.c') for n in names],'-lm','-o',tmp+'/test'])
    run([tmp+'/test'])
