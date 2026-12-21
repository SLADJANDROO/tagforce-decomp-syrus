#!/usr/bin/env python3
"""Real Lua worker -> native callback action dispatch, host-only."""
from pathlib import Path
import os, subprocess, tempfile
ROOT=Path(__file__).resolve().parents[1]
def run(args):subprocess.run(args,cwd=ROOT,check=True,timeout=150)
if os.environ.get('TF1_BATCH_METADATA_READY')!='1':
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
with tempfile.TemporaryDirectory(prefix='tf1-field-actions-') as tmp:
    cmd=['cc','-std=gnu99','-O0','-g','-Wall','-Wextra','-Werror','-fno-pie','-no-pie','-pthread',
         '-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-DTF1_LUA_NATIVE_V2','-DTF1_LUA_RUNTIME_CTX',
         '-DTF1_LUA_COST_V1','-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION',
         '-Iinclude','-Ibuild','-Ivendor/lua54','src/tf1_lua_engine.c','src/tf1_lua_native.c',
         'src/tf1_registry.c','tests/test_lua_allocation_boundaries.c']
    names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(ROOT/'vendor/lua54'/f'{name}.c') for name in names]
    cmd += ['-lm','-o',tmp+'/field-actions']
    run(cmd)
    for mode in ('runtime','load','observer'):
        for after in range(40):run([tmp+'/field-actions',mode,str(after)])
    print('PASS Lua allocation boundaries: 120 deterministic loader/runtime/observer allocation boundaries without panic or partial publication')
