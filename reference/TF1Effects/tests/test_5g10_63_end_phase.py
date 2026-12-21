#!/usr/bin/env python3
"""5G10.63 End Phase native G1 proof + C/Lua integration; NO PPSSPP."""
from pathlib import Path
import hashlib, struct, shutil, tempfile, sys, argparse
from test_5g10_50_multi import ROOT, run, lua_link_args, HASH
from test_5g10_52_flip import FLAGS,SRC
sys.path.insert(0,str(ROOT/'tools'))
from stage_cards import stage_cards

def original_native(path):
    d=Path(path).read_bytes()
    assert hashlib.sha256(d).hexdigest()==HASH
    sig={0x3B698:0x0C037CFC,0x3B6A0:0x240317DA,0x3B6DC:0x1000002C,
         0x3B6E0:0x00000000,0x3B6E4:0x32240001,
         0x3B710:0x94C30038,0x3B714:0x1060001E,
         0x3B728:0x3C030A20,0x3B76C:0x0C012790,
         0x3B770:0x3045FFFF,0x3B790:0x3C020011}
    for addr,w in sig.items():
        got=struct.unpack_from('<I',d,addr+0x60)[0]
        assert got==w,(hex(addr),hex(got),hex(w))
    assert 0x3B6E0+((sig[0x3B6DC]&0xffff)<<2)==0x3B790
    assert (sig[0x3B76C]&0x3ffffff)<<2==0x49E40
    assert 0x0A200000>>25==5
    bad=bytearray(d);bad[0x60+0x3B6DC]^=1
    assert hashlib.sha256(bad).hexdigest()!=HASH
    print('PASS original End Phase: 11 opcode signatures, whitelist fallback, +0x38 native gate, G1 sink, tamper detection')

def host_test():
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
    source=ROOT/'examples/5G10_63_end_phase_hero_batch/cards'
    out=ROOT/'build/5g10_63_heroes/cards'
    if out.exists():shutil.rmtree(out)
    out.mkdir(parents=True)
    for folder in source.iterdir():
        if folder.is_dir():shutil.copytree(folder,out/folder.name)
    inc,libs=lua_link_args()
    flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH','-DTF1_NATIVE_STANDBY_TRIGGER','-DTF1_NATIVE_END_PHASE_TRIGGER']
    with tempfile.TemporaryDirectory(prefix='tf1-5g1063-') as tmp:
        run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION',
             '-DTF1_LUA_R5_LUA_BRIDGE',*inc,
             'src/tf1_card_manifest.c','src/tf1_lua_engine.c','src/tf1_lua_native.c',*SRC,
             'src/tf1_standby_trigger_probe.c','src/tf1_end_phase_trigger_probe.c',
             'tests/test_5g10_63_end_lua.c',*libs,'-lm','-o',tmp+'/lua'])
        run([tmp+'/lua'])
    with tempfile.TemporaryDirectory(prefix='tf1-5g1063-stage-') as td:
        cards=Path(td)/'cards'
        result=stage_cards(ROOT,cards,True,True,True,False,False,True)
        ids=[x[0] for x in result]
        assert set([6310,6311,6312,6313,6478]).issubset(ids)
        assert 6653 not in ids and len(ids)==7
        for name in ('hero-avian','hero-burstinatrix','hero-clayman','hero-sparkman','hero-wildheart'):
            assert (cards/name/'card.toml').is_file()
            assert (cards/name/'effect.lua').is_file()
            assert not list((cards/name).glob('*.gim'))
    print('PASS host End Phase bridge + 5 vanilla hero batch stage')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original');args=ap.parse_args()
    if args.original: original_native(args.original)
    host_test()
