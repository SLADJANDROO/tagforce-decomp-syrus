#!/usr/bin/env python3
"""Real Lua 5.4 compiler rejects malformed Normal observation scopes."""
from pathlib import Path
import shutil,tempfile
from test_5g10_65_identity import ROOT,FLAGS,SRC,run,lua_link_args
CASES=[
    ('{EVENT.NORMAL_SUMMON}', '{flip="other"}'),
    ('{EVENT.FLIP_SUMMON}', '{flip="all"}'),
    ('{EVENT.SPECIAL_SUMMON}', '{special=99}'),
    ('{EVENT.FLIP_SUMMON}', '{}'),
    ('{EVENT.NORMAL_SUMMON}', '{[1]="other"}'),
    ('{EVENT.NORMAL_SUMMON}', '{anything="self"}'),
    ('{EVENT.SPECIAL_SUMMON}', '{special="other",normal="self"}'),
    ('{EVENT.NORMAL_SUMMON}', '{normal="other",flip="other"}'),
    ('{EVENT.END_PHASE}', '{normal="other"}'),
    ('nil', '{special="other"}'),
    ('{EVENT.NORMAL_SUMMON}', '{normal=true}'),
    ('{EVENT.NORMAL_SUMMON}', '{normal="other",standby="self"}'),
]
def main():
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
    inc,libs=lua_link_args()
    flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH','-DTF1_NATIVE_STANDBY_TRIGGER',
                 '-DTF1_NATIVE_END_PHASE_TRIGGER','-DTF1_NATIVE_BATTLE_SUBSCRIPTIONS',
                 '-DTF1_NATIVE_NORMAL_OTHER']
    with tempfile.TemporaryDirectory(prefix='tf1-5g1067-reject-') as td:
        t=Path(td)
        run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION',
            '-DTF1_LUA_R5_LUA_BRIDGE',*inc,
            'src/tf1_card_manifest.c','src/tf1_lua_engine.c','src/tf1_lua_native.c',
            'src/tf1_normal_observe.c',*SRC,
            'src/tf1_standby_trigger_probe.c','src/tf1_end_phase_trigger_probe.c',
            'tests/test_5g10_65_reject_observe.c',*libs,'-lm','-o',str(t/'reject')])
        root=t/'cards/hero-clayman';root.mkdir(parents=True)
        shutil.copy2(ROOT/'examples/5G10_65_identity_hero_batch/cards/hero-clayman/card.toml', root/'card.toml')
        for on,observe in CASES:
            (root/'effect.lua').write_text('return effect { on = '+on+', observe = '+observe+', '
                'resolve = function(ctx) ctx:gain_lp(1) end }\n')
            run([str(t/'reject'),str(t/'cards')])
        print(f'PASS 5G10.67: {len(CASES)} invalid or wrongly scoped observe specs rejected')
if __name__=='__main__':main()
