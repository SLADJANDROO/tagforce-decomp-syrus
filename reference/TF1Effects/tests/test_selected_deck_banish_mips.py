#!/usr/bin/env python3
"""Original BF72C key producer; captures action33, not game consumer."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_RA,UC_MIPS_REG_PC,UC_MIPS_REG_SP
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n]);calls=[]
def hook(uc,pc,n,data):
 if pc==0xCD700:
  calls.append(tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)))
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xBF72C<=pc<0xBF750:raise AssertionError(hex(pc))
u.hook_add(UC_HOOK_CODE,hook)
for p in (0,1):
 for key in range(512):
  for flags in (0,1,0x80,0x81):
   for r,v in ((UC_MIPS_REG_A0,p),(UC_MIPS_REG_A1,key),(UC_MIPS_REG_A2,flags),(UC_MIPS_REG_SP,0x208000),(UC_MIPS_REG_RA,0x203000)):u.reg_write(r,v)
   calls.clear();u.emu_start(0xBF72C,0x203000,count=30)
   assert u.reg_read(UC_MIPS_REG_PC)==0x203000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
   assert calls==[(0x33|(p<<15),13,flags,key)]
print('PASS original BF72C:4096 cases,512 physical keys,both owners,rawflags0/1/80/81,sourceDeck13;queue controlled,no direct notification/delayed-return/game proof')
