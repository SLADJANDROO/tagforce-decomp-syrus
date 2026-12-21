#!/usr/bin/env python3
"""Original Monster Reborn enumerator: property predicate != revival legality."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC,UC_MIPS_REG_V0
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
assert struct.unpack_from('<I',blob,offset+0xADC20-address)[0]==0x0C03F054
assert struct.unpack_from('<I',blob,offset+0xADC38-address)[0]==0x0C03A6A2
assert struct.unpack_from('<6I',blob,0x10119C)==(4842,0x804F8,0,0x68F08,0,0xA45F8)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size]);owner=0;inserts=[];gates=[]
def hook(uc,pc,n,data):
 if pc in (0xFC150,0xE9A88,0xB88B4):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2))
  if pc==0xFC150:value=int(args[0]==6312)
  elif pc==0xE9A88:
   assert args[0]==owner;gates.append(args[1:]);value=int(args[2]!=2)
  else:inserts.append(args);value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xADBCC<=pc<0xADCA4:raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
for p,cards in ((0,[6312,4348,6312]),(1,[4348,6312,6312])):
 base=0x10E4EC+p*0xFAC
 u.mem_write(base+20,struct.pack('<I',len(cards)))
 u.mem_write(base+0x710,b''.join(struct.pack('<I',x) for x in cards))
for owner in (0,1):
 inserts.clear();gates.clear()
 u.reg_write(UC_MIPS_REG_A0,owner);u.reg_write(UC_MIPS_REG_RA,0x300000);u.reg_write(UC_MIPS_REG_SP,0x208000)
 u.emu_start(0xADBCC,0x300000,count=2000)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
 order=(owner,1-owner)
 assert inserts==[(p,14,0 if p==0 else 1) for p in order]
 assert gates==[(p,i) for p in order for i in ((0,2) if p==0 else (1,2))]
print('PASS original monster enumerator MIPS:both controllers,property positive/negative before separate revival gate; native4842 registration; external predicates/insert mocked')
