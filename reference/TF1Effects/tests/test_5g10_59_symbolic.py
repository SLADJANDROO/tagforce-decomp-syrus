#!/usr/bin/env python3
"""5G10.59 independent original-PRX audit plus real host Lua5.4 integration.
No PSPDEV/PPSSPP claim. Old four vanilla test cards remain unchanged.
"""
import argparse,hashlib,struct,shutil,tempfile,zipfile,sys
from pathlib import Path
from test_5g10_50_multi import run,lua_link_args,ROOT,HASH
from test_5g10_52_flip import FLAGS,SRC
sys.path.insert(0,str(ROOT/'tools'))
from check_vanilla_custom_ids import original_tables

def verify_native(path:Path):
 d=path.read_bytes();assert hashlib.sha256(d).hexdigest()==HASH
 sig={0x3FDD4:0x0C037CFC,0x3FE30:0x240317D1,0x3FE34:0x10430003,
      0x3FE3C:0x10000025,0x3FE40:0x00000000,0x3FE44:0x00111880,
      0x3FE54:0x94C30038,0x3FE58:0x1060001E,0x3FE60:0x00122FC0,
      0x3FE70:0x00A32825,0x3FEAC:0x00003021,0x3FEB0:0x0C012790,
      0x3FEB4:0x3045FFFF,0x3FED4:0x3C020011}
 for a,w in sig.items():
  got=struct.unpack_from('<I',d,a+0x60)[0]
  assert got==w,(hex(a),hex(got),hex(w))
 # MIPS branch displacement and native Group1 request sink
 assert 0x3FE40+((sig[0x3FE3C]&0xffff)<<2)==0x3FED4
 assert (sig[0x3FEB0]&0x03ffffff)<<2==0x49E40
 bad=bytearray(d);bad[0x60+0x3FE3C]^=1
 assert hashlib.sha256(bad).hexdigest()!=HASH
 print('PASS original Standby: exact original hash, 14 opcode signatures, branch and queue gate')

def verify_vanilla(archive):
 with zipfile.ZipFile(archive) as z:
  for lang in ('eng','ita','fra','ger','spa','jpn'):
   d=original_tables(z.read('duelsys/cardinfo_'+lang+'.ehp'))
   for hero in (6310,6311,6312,6313,6478):
    index=struct.unpack_from('<H',d['CARD_IntID.bin'],2*(hero-4000))[0]
    assert index
    prop1,prop2=struct.unpack_from('<II',d['CARD_Prop.bin'],index*8)
    assert prop1&0x1fff==hero and (prop2&15)==(1 if hero==6478 else 0) and ((prop2>>8)&15)==(3 if hero in (6310,6311) else 4)
 print('PASS five original level-3/4 Elemental HERO (two Normal, Wildheart Effect) in all six EU locales')

def test_host():
 run(['make','LUA_NATIVE_V2=1','ACTIVE_CARD_IDS=','prepare-metadata'])
 shared=ROOT/'build/5g10_59_heroes/cards'
 if shared.exists(): shutil.rmtree(shared)
 shared.mkdir(parents=True)
 for folder in [ROOT/'examples/5G10_59_symbolic_hero_batch/cards']:
  for child in folder.iterdir():
   if child.is_dir():shutil.copytree(child,shared/child.name)
 inc,libs=lua_link_args()
 flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH','-DTF1_NATIVE_STANDBY_TRIGGER']
 with tempfile.TemporaryDirectory(prefix='tf1-5g1057-') as tmp:
  run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION','-DTF1_LUA_R5_LUA_BRIDGE',*inc,
       'src/tf1_card_manifest.c','src/tf1_lua_engine.c','src/tf1_lua_native.c',*SRC,
       'src/tf1_standby_trigger_probe.c','tests/test_5g10_59_symbolic_lua.c',*libs,'-lm','-o',tmp+'/lua'])
  run([tmp+'/lua'])
 # All source assets staged without duplicate-id collisions.
 from stage_cards import stage_cards
 with tempfile.TemporaryDirectory(prefix='tf1-5g1057-stage-') as td:
  staged=stage_cards(ROOT,Path(td)/'cards',True,True,True,False,True)
  assert len(staged)>=7 and (6478,'hero-wildheart') in staged
  assert not (Path(td)/'cards/hero-neos').exists()
  assert (Path(td)/'cards/hero-wildheart/effect.lua').exists()
 print('PASS host Lua 5 level-3/4 HERO, 40 event-context cases, shared G1, packaging')

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--original',type=Path);p.add_argument('--archive',type=Path);a=p.parse_args()
 if a.original:verify_native(a.original)
 if a.archive:verify_vanilla(a.archive)
 test_host()
