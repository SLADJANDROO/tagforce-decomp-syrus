#!/usr/bin/env python3
"""Original shared Spell-GY enumerator; imported type getter/insert mocked."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC,UC_MIPS_REG_V0
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
for a,w in {0xAD624:0x0C03F03C,0xAD62C:0x24030016,0xAD630:0x54430006,0xAD640:0x0C02E22D}.items():
 assert struct.unpack_from('<I',blob,offset+a-address)[0]==w
assert struct.unpack_from('<II',blob,0x10B0B8)==(4434,0xAD5E0)
assert struct.unpack_from('<II',blob,0x10B350)==(5354,0xAD5E0)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size]);inserts=[];owner=0
cards={0:[6312,4348,6312,4348],1:[4348,6312,4348,6312]}
def hook(uc,pc,n,data):
 if pc in (0xFC0F0,0xB88B4):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2))
  if pc==0xFC0F0:value=22 if args[0]==4348 else 1
  else:inserts.append(args);value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xAD5E0<=pc<0xAD674:raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
for p,ids in cards.items():
 base=0x10E4EC+p*0xFAC;u.mem_write(base+20,struct.pack('<I',len(ids)))
 u.mem_write(base+0x710,b''.join(struct.pack('<I',x) for x in ids))
for owner in (0,1):
 inserts.clear();u.reg_write(UC_MIPS_REG_A0,owner);u.reg_write(UC_MIPS_REG_RA,0x300000);u.reg_write(UC_MIPS_REG_SP,0x208000)
 u.emu_start(0xAD5E0,0x300000,count=1000)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
 assert inserts==[(owner,14,i) for i,id in enumerate(cards[owner]) if id==4348]
print('PASS original Spell enumerator MIPS:own GY,both controllers,mixed positive/negative,FC0F0 type22,bindings4434/5354; external property/insert mocked')
