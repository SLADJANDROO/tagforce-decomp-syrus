#!/usr/bin/env python3
"""5G10.64: 80 host native G1 + actual Lua, binary-sourced producer audit.

A call to 0x49E40 is a verified enqueue site, NOT PPSSPP callback admission.
"""
import argparse, hashlib, struct, shutil, tempfile, sys
from pathlib import Path
from test_5g10_63_end_phase import ROOT, FLAGS, SRC, run, lua_link_args
from test_5g10_50_multi import HASH
sys.path.insert(0,str(ROOT/'tools'))
from stage_cards import stage_cards

CODES=(0x12,0x14,0x16)
PRODUCERS={0x12:(0x34600,0x34658),0x14:(0x34df0,None),0x16:(0x37fbc,None)}

def audit_original(path):
    data=Path(path).read_bytes()
    assert hashlib.sha256(data).hexdigest()==HASH
    for code,(offset,jal) in PRODUCERS.items():
        opcode=struct.unpack_from('<I',data,offset+0x60)[0]
        assert opcode&0xfc00ffff == (0x3c000000 | ((code<<9)+0x20)),(hex(code),hex(offset),hex(opcode))
        window=[struct.unpack_from('<I',data,k+0x60)[0] for k in range(offset, min(offset+0x180,0xfa218),4)]
        assert 0x0c012790 in window,(hex(code),hex(offset),'no native Group1 queue call in search window')
        if jal is not None:
            assert struct.unpack_from('<I',data,jal+0x60)[0]==0x0c012790
    print('PASS: original EU byte-hash, native codes 0x12/0x14/0x16 and G1 queue callsites')

def run_host():
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
    src=ROOT/'examples/5G10_64_battle_hero_batch/cards'
    out=ROOT/'build/5g10_64_heroes/cards'
    if out.exists():shutil.rmtree(out)
    out.mkdir(parents=True)
    for folder in src.iterdir():
        if folder.is_dir():shutil.copytree(folder,out/folder.name)
    inc, libs=lua_link_args()
    flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH','-DTF1_NATIVE_STANDBY_TRIGGER',
                 '-DTF1_NATIVE_END_PHASE_TRIGGER','-DTF1_NATIVE_BATTLE_SUBSCRIPTIONS']
    with tempfile.TemporaryDirectory(prefix='tf1-5g1064-') as tmp:
        run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION',
             '-DTF1_LUA_R5_LUA_BRIDGE',*inc,
             'src/tf1_card_manifest.c','src/tf1_lua_engine.c','src/tf1_lua_native.c',*SRC,
             'src/tf1_standby_trigger_probe.c','src/tf1_end_phase_trigger_probe.c',
             'tests/test_5g10_64_battle_lua.c',*libs,'-lm','-o',tmp+'/lua'])
        run([tmp+'/lua'])
    with tempfile.TemporaryDirectory(prefix='tf1-5g1064-stage-') as tmp:
        ids=stage_cards(ROOT,Path(tmp)/'cards',True,True,True,False,False,False,True)
        assert len(ids)==7 and {6310,6311,6312,6313,6478}.issubset(x[0] for x in ids)
        assert 6653 not in [x[0] for x in ids]
    print('PASS 5G10.64: 80 host G1 cases, release staging and 8-event OR')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original');args=ap.parse_args()
    if args.original:audit_original(args.original)
    run_host()
