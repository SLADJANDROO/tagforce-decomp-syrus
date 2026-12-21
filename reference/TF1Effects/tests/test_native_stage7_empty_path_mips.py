#!/usr/bin/env python3
"""Full native frame function at stage7 on explicit no-scan/no-target paths."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_V0,UC_MIPS_REG_SP,UC_MIPS_REG_RA,UC_MIPS_REG_PC
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n]);STOP=0x203000
queries=[];cases=0

def word(a,v):u.mem_write(a,struct.pack('<I',v))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def hook(uc,pc,n,data):
 if pc in (0xFC150,0xFC108):
  assert uc.reg_read(UC_MIPS_REG_A0)==4348
  queries.append(pc);uc.reg_write(UC_MIPS_REG_V0,1 if pc==0xFC150 else 0)
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0x4BA48<=pc<0x4BB0C or 0x4D240<=pc<0x4D314 or
           0x4D754<=pc<0x4D798 or 0x4D868<=pc<0x4D958 or
           0x4DA18<=pc<0x4DA30 or 0x4DB24<=pc<0x4DB38 or
           0x4DE24<=pc<0x4DE54 or 0x4A6AC<=pc<0x4A800):
  raise AssertionError(f'Unexpected stage7 execution{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
for depth in (1,2,4):
 for player in (0,1):
  for position in (0,11):
   for flags in (0,2):
    queries.clear();ctx=0x10CCE0+24*(depth-1)
    raw=bytearray(24);struct.pack_into('<H',raw,0,4348)
    raw[2]=player|(position<<1);raw[3]=0x10 # group1 skips the first field scan
    struct.pack_into('<H',raw,4,(18<<6)|flags) # byte6 remains0: no target scan
    u.mem_write(ctx,bytes(raw));word(0x10CE60,depth);word(0x10CF84,7)
    word(0x10CF88,0);word(0x10CF8C,33);word(0x10CF90,44)
    field=0x10E4EC+player*0xFAC+position*20
    u.mem_write(field+0x31,b'\0');u.mem_write(field+0x32,struct.pack('<H',9<<6))
    u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,STOP)
    u.emu_start(0x4BA48,STOP,count=1000)
    assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
    assert u.reg_read(UC_MIPS_REG_V0)==1 and read(0x10CF84)==100
    assert (read(0x10CE60),read(0x10CF88),read(0x10CF8C),read(0x10CF90))==(depth,0,33,44)
    assert bytes(u.mem_read(ctx,24))==raw
    assert queries==([0xFC150] if position==0 else [])+[0xFC108,0xFC108]
    cases+=1
print(f'PASS original full stage7 no-scan/no-target path:{cases} cases,depth1/2/4,both sides,positions0/11,flagbit1,stage7->100,phase/scratch/count preserved; DB imports controlled,other scans/card branches/stage100 teardown not executed')
