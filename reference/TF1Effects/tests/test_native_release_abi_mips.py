#!/usr/bin/env python3
"""Original CA854 release ABI versus synthetic CA7A4 cost wrapper; no movement."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,
 UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC,UC_MIPS_REG_V0)
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n])
CTX,STOP=0x201000,0x203000;calls=[];result=0
raw=struct.pack('<HHHBB5HHI',4348,1,0,0,0,0,0,0,0,0,0,0)
assert len(raw)==24;u.mem_write(CTX,raw)
def hook(uc,pc,n,data):
 if pc==0xC9D80:
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
  calls.append((args,bytes(uc.mem_read(args[0],24))))
  uc.reg_write(UC_MIPS_REG_V0,result);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0xCA854<=pc<0xCA898 or 0xCA7A4<=pc<0xCA7FC):raise AssertionError(hex(pc))
u.hook_add(UC_HOOK_CODE,hook)
def call(entry,args):
 calls.clear()
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2),args):u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,STOP)
 u.emu_start(entry,STOP,count=500)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
 return u.reg_read(UC_MIPS_REG_V0)
for p in (0,1):
 for z in range(5):
  mask=1<<(16*p+z)
  for result in (0,mask,mask<<1):
   assert call(0xCA854,(CTX,p,z))==int(bool(result&mask))
   assert calls==[((CTX,mask,14,0x1000),raw)]
result=1<<20
assert call(0xCA7A4,(1,4))==1
args,descriptor=calls[0];expected=bytearray(24);expected[2]=1
assert args[0]!=CTX and args[1:]==(result,14,0x1000) and descriptor==expected
print('PASS original CA854:30 mask/side/position/result cases,actual context unchanged,dest14/flags1000; CA7A4 synthetic-cost-context counterexample; C9D80 controlled,no game movement proof')
