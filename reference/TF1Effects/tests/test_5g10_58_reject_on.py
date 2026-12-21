#!/usr/bin/env python3
"""Reject invalid multi-family authoring with the real Lua 5.4 compiler."""
import shutil
import tempfile
from pathlib import Path
from test_5g10_50_multi import run, lua_link_args, ROOT
from test_5g10_52_flip import FLAGS, SRC

CASES = [
    '{"monster_summoned", "monster_summoned"}',
    '{"standby_phase", "standby_phase"}',
    '{"monster_summoned", "unsupported_phase"}',
    '{"monster_summoned", 2}',
    '{"monster_summoned", "standby_phase", unrelated = true}',
    '{"monster_summoned"}',
    '{"standby_phase", "monster_summoned", "monster_summoned"}',
    '{[1] = "monster_summoned", [3] = "standby_phase"}',
]

def main():
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
    inc,libs=lua_link_args()
    flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH','-DTF1_NATIVE_STANDBY_TRIGGER']
    with tempfile.TemporaryDirectory(prefix='tf1-58-reject-on-') as t:
        root=Path(t)
        program=root/'reject'
        run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION',
             '-DTF1_LUA_R5_LUA_BRIDGE',*inc,'src/tf1_card_manifest.c',
             'src/tf1_lua_engine.c','src/tf1_lua_native.c',*SRC,
             'src/tf1_standby_trigger_probe.c','tests/test_5g10_58_reject_on.c',
             *libs,'-lm','-o',str(program)])
        card=root/'cards/hero-clayman'
        card.mkdir(parents=True)
        shutil.copy2(ROOT/'examples/5G10_58_level4_multi_event/cards/hero-clayman/card.toml',card/'card.toml')
        for i,spec in enumerate(CASES):
            (card/'effect.lua').write_text('return effect { on = '+spec+', '
                'condition = function(ctx,event) return true end, '
                'resolve = function(ctx) ctx:gain_lp(1) end }\n')
            run([str(program),str(root/'cards')])
        print(f'PASS: {len(CASES)} malformed/duplicate on-lists fail closed in Lua 5.4')

if __name__=='__main__': main()
