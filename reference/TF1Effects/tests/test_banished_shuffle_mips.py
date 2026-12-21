#!/usr/bin/env python3
"""Original C41B0 leaf, identity validation and native alternate destination."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_V0,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_SP
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
for a,w in {0xC41C4:0x0C037C05,0xC41CC:0x04420019,0xC41E8:0x0C03F072,
0xC41F4:0x2405000D,0xC41F8:0x2405000C,0xC4214:0x3463001E,
0xC4228:0x0C0335C0,0xF31D4:0x0C03106C,0xF31E4:0x0C03017E}.items():
 assert struct.unpack_from('<I',blob,offset+a-address)[0]==w
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size]);calls=[];player=serial=alternate=0;present=True
regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
def hook(uc,pc,n,data):
 if pc in (0xDF014,0xFC1C8,0xCD700):
  args=tuple(uc.reg_read(r) for r in regs)
  if pc==0xDF014:assert args[:2]==(player,serial);value=0 if present else 0xFFFFFFFF
  elif pc==0xFC1C8:assert args[0]==6312;value=alternate
  else:calls.append(args);value=1
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xC41B0<=pc<0xC4248:raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
def run():
 u.mem_write(0x10E4EC+0x1F6C+serial*4,struct.pack('<I',6312))
 for r,v in ((UC_MIPS_REG_A0,player),(UC_MIPS_REG_A1,serial),(UC_MIPS_REG_RA,0x300000),(UC_MIPS_REG_SP,0x208000)):u.reg_write(r,v)
 calls.clear();u.emu_start(0xC41B0,0x300000,count=200)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
count=0
for player in (0,1):
 for alternate in (0,1):
  for serial in range(512):
   run();assert u.reg_read(UC_MIPS_REG_V0)==1
   assert calls==[(63,(serial<<6)|player|30,player|(24 if alternate else 26),0)];count+=1
 present=False;run();assert not calls and u.reg_read(UC_MIPS_REG_V0)==0;present=True;count+=1
print(f'PASS original Banished-to-Deck MIPS:{count} calls;512 keys,both players,alternate route,missing key; native enqueue mocked,no implicit shuffle')
