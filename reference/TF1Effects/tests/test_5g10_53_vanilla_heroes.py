#!/usr/bin/env python3
"""5G10.53 original vanilla Hero coverage + real Lua/C host verification."""
import argparse
import hashlib
import struct
from pathlib import Path
import zipfile
from test_5g10_52_flip import FLAGS, SRC, verify_flip_site
from test_5g10_50_multi import ROOT, run, verify_native, lua_link_args
from test_5g10_51_subscriptions import test_host as regression_51
import tempfile
import tomllib
import csv

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = [("hero-avian",6310),("hero-burstinatrix",6311),
           ("hero-clayman",6312),("hero-sparkman",6313)]

def verify_samples(original_zip: Path):
    from sys import path
    path.insert(0,str(ROOT/'tools'))
    from check_vanilla_custom_ids import original_tables
    with zipfile.ZipFile(original_zip) as z:
        resources=original_tables(z.read('duelsys/cardinfo_ita.ehp'))
        for folder,cid in SAMPLES:
            file=ROOT/'examples/5G10_53_vanilla_heroes/cards'/folder/'card.toml'
            data=tomllib.loads(file.read_text())
            assert data=={'schema_version':2,'id':cid,'mode':'vanilla_effect'}
            script=file.parent/'effect.lua'
            assert script.exists() and 'card_id' not in script.read_text()
            idx=struct.unpack_from('<H',resources['CARD_IntID.bin'],(cid-4000)*2)[0]
            assert idx, cid
            p1,p2=struct.unpack_from('<II',resources['CARD_Prop.bin'],idx*8)
            assert p1&0x1fff==cid
            assert p2&0xf==0, f'expected vanilla Normal Monster id={cid}'
    rows=list(csv.DictReader((ROOT/'coverage/native_registration_review.csv').open()))
    for _,cid in SAMPLES:
        assert not any(r['family']=='main' and r['table_group']=='1' and int(r['card_id'])==cid for r in rows),cid
    print('PASS native cardinfo: four existing original Normal Monsters with NO original G1 registrations')

def test_host():
    run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
    with tempfile.TemporaryDirectory(prefix='tf1-5g1053-') as tmp:
        inc,lib=lua_link_args()
        flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH']
        run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION','-DTF1_LUA_R5_LUA_BRIDGE',*inc,
             'src/tf1_card_manifest.c','src/tf1_lua_engine.c','src/tf1_lua_native.c',*SRC,
             'tests/test_5g10_53_vanilla_heroes_lua.c',*lib,'-lm','-o',tmp+'/lua'])
        run([tmp+'/lua'])
    print('PASS 5G10.53 real C/Lua authoring + registry and 12 event cases')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--original-archive',type=Path);p.add_argument('--original',type=Path);a=p.parse_args()
    if a.original_archive:verify_samples(a.original_archive)
    if a.original:verify_native(a.original);verify_flip_site(a.original)
    test_host()
