#!/usr/bin/env python3
"""Original C440C packet producer; captures action41, not game consumer."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_RA,UC_MIPS_REG_PC,UC_MIPS_REG_SP,UC_MIPS_REG_T0,UC_MIPS_REG_T1,UC_MIPS_REG_T2
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n]);calls=[]
def hook(uc,pc,n,data):
 if pc==0xCD700:
  calls.append(tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)))
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xC440C<=pc<0xC445C:raise AssertionError(hex(pc))
u.hook_add(UC_HOOK_CODE,hook)
count=0
for p in (0,1):
 for key in range(512):
  for pos in range(5,10):
   for r,v in ((UC_MIPS_REG_A0,p),(UC_MIPS_REG_A1,13),(UC_MIPS_REG_A2,key),(UC_MIPS_REG_A3,p),
               (UC_MIPS_REG_T0,pos),(UC_MIPS_REG_T1,0),(UC_MIPS_REG_T2,0),
               (UC_MIPS_REG_SP,0x208000),(UC_MIPS_REG_RA,0x203000)):u.reg_write(r,v)
   calls.clear();u.emu_start(0xC440C,0x203000,count=40)
   assert u.reg_read(UC_MIPS_REG_PC)==0x203000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
   assert calls==[(0x41,p|(13<<1)|(key<<6),p|(pos<<1),0)]
   count+=1
print(f'PASS original C440C:{count} cases,512 physical keys,both controllers,all five S/T slots,sourceDeck13,zero face/flags;queue controlled,no consumer/game proof')
