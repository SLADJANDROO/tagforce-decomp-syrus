#!/usr/bin/env python3
"""Compile the real Lua bridge with the pinned vendor source when present."""
from pathlib import Path
import subprocess
import sys
R = Path(__file__).resolve().parents[1]
V = R/'vendor/lua54'
LIB = Path('/usr/lib/x86_64-linux-gnu/liblua5.4.so.0')
cmd=['cc','-std=gnu99','-O1','-g','-Wall','-Wextra','-Werror',
     '-DTF1_HOST_TEST','-DTF1_LUA_MINIMAL_TEST','-Iinclude',
     'src/tf1_lua_engine.c','tests/test_5g2_minimal.c']
if (V/'lua.h').exists():
    cmd+=['-Ivendor/lua54']
    names='lapi lcode lctype ldebug ldo ldump lfunc lgc llex lmem lobject lopcodes lparser lstate lstring ltable ltm lundump lvm lzio lauxlib lbaselib ltablib lstrlib lmathlib lutf8lib'.split()
    cmd += [str(V/(x+'.c')) for x in names]
    print('5G2 host: pinned Lua vendor sources')
else:
    if not LIB.exists(): sys.exit('Missing host liblua5.4; run make lua-setup for vendor')
    cmd += ['-Itests/host_lua_headers',str(LIB)]
    print('5G2 host: system Lua 5.4 (PSP source still pinned 5.4.9)')
cmd += ['-lm','-o','build/5g2_minimal_host_test']
(R/'build').mkdir(exist_ok=True)
subprocess.run(cmd,cwd=R,check=True)
subprocess.run(['build/5g2_minimal_host_test'],cwd=R,check=True,timeout=15)
# Build the actual registration metadata from the original EU lookup map.
subprocess.run(['make','LUA_NATIVE_V2=0','CARD_DIR=src/cards_lua','ACTIVE_CARD_IDS=4348',
    'prepare-metadata'],cwd=R,check=True)
# Registry and card callback are compiled and linked with native calls mocked,
# validating the fail-closed publication and the previously reverse-engineered
# effect_gain_lifepoints() call without executing a PSP binary.
subprocess.run(['cc','-std=gnu99','-Wall','-Wextra','-Werror',
    '-fno-pie','-no-pie','-DTF1_LUA_MINIMAL_TEST','-Iinclude','-Ibuild',
    'tests/test_5g2_registry.c','src/tf1_registry.c',
    'src/cards_lua/card_4348.c','-o','build/test_5g2_registry'],cwd=R,check=True)
subprocess.run(['build/test_5g2_registry'],cwd=R,check=True,timeout=15)
print('5G2 Lua manifest and native registry validation PASS')
