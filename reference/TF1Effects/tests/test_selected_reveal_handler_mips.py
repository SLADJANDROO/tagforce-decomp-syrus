#!/usr/bin/env python3
"""Original command2B dispatch entry/handler: controlled UI endpoint, not rendering."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_SP
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
sh=struct.unpack_from('<I',b,32)[0]
def word_at(va):
 for i in range(struct.unpack_from('<H',b,48)[0]):
  s=struct.unpack_from('<10I',b,sh+40*i)
  if s[1]!=8 and s[3]<=va<s[3]+s[5]:return struct.unpack_from('<I',b,s[4]+va-s[3])[0]
 raise AssertionError(hex(va))
assert word_at(0x10A21C+0x2B*4)==0xCDBAC
assert word_at(0xCDBAC)==0x0C035960 and word_at(0xCDBB0)==0
assert word_at(0xD6598)==0x0C03DD62 and word_at(0xD659C)==0x00003821
# Same literal in an unrelated UI-message call is explicitly a counterexample.
assert word_at(0xCFCF8)==0x2404002B and word_at(0xCFCFC)==0x0C0121A2
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);a,o,n=text_section(b)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n]);calls=[]
def hook(uc,pc,size,data):
 if pc==0xF7588:
  calls.append(tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)))
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xD6580<=pc<0xD65B4:raise AssertionError(hex(pc))
def write(uc,access,address,size,value,data):
 assert address==0x10D8CC or 0x200000<=address<0x210000,hex(address)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
for key in range(512):
 u.mem_write(0x10D0C2,struct.pack('<H',key));u.mem_write(0x10D8CC,struct.pack('<I',1))
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,0x203000)
 calls.clear();u.emu_start(0xD6580,0x203000,count=40)
 assert u.reg_read(UC_MIPS_REG_PC)==0x203000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
 assert calls==[(0x36,key,0,0)] and bytes(u.mem_read(0x10D8CC,4))==b'\0'*4
print('PASS original command2B table/dispatch and D6580:512 keys ->UI event36,exact parameters,work-flag clear,stack restoration;unrelated literal2B counterexample;UI/render/queue decoder controlled or excluded')
