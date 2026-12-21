#!/usr/bin/env python3
"""Original C0B88, D8044 and command2A consumer; queue/sync imports controlled."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,
 UC_MIPS_REG_A3,UC_MIPS_REG_SP,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_V0)
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n])
STOP=0x203000;commands,signals=[],[]
# Original table: action2A routes through CDB9C to D5E0C.
assert struct.unpack_from('<I',b,0x10A27C+4*0x2A)[0]==0xCDB9C
assert struct.unpack_from('<I',b,0xCDBFC)[0]==0x0C035783

def word(a,v):u.mem_write(a,struct.pack('<I',v))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def hook(uc,pc,n,data):
 if pc in (0xCD700,0xF7588):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
  (commands if pc==0xCD700 else signals).append(args)
  uc.reg_write(UC_MIPS_REG_V0,0) # controlled queue return, producer doesn't roll back
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0xC0B88<=pc<0xC0C38 or 0xD8044<=pc<0xD80D8 or 0xD5E0C<=pc<0xD5E68):
  raise AssertionError(f'Unexpected execution{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
def call(entry,args=()):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,STOP)
 u.emu_start(entry,STOP,count=500)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000

cases=0
for player in (0,1):
 for position in (0,4,10):
  addr=0x10E52C+player*0xFAC+position*20
  for bit in (0,2,31):
   for desired in (0,1):
    for prior in (0,1):
     mask=1<<bit;initial=(0xA5A5A5A5&~mask)|(prior<<bit)
     result=(initial&~mask)|(desired<<bit)
     word(addr,initial);commands.clear();signals.clear()
     call(0xC0B88,(player,position,bit,desired))
     assert read(addr)==result
     expected=[] if prior==desired else [(0x2A|(player<<15),position,bit,desired)]
     assert commands==expected and not signals
     # Producer sees its immediate write and suppresses a duplicate request.
     call(0xC0B88,(player,position,bit,desired));assert commands==expected
     if expected:
      # Controlled dequeue into native command argument buffer; no native queue claim.
      u.mem_write(0x10D0C0,struct.pack('<4H',*expected[0]))
      word(addr,initial);word(0x10D8CC,77)
      call(0xD5E0C)
      assert read(addr)==result and read(0x10D8CC)==0
      assert signals==[(36,0,0,0)]
      # Consumer always emits its completion signal, even if bit already agrees.
      call(0xD5E0C);assert signals==[(36,0,0,0)]*2
     cases+=1
# Queue consumer addresses position, not the source serial revalidated in stage7.
# Change the physical metadata before consuming; original consumer still sets bit2.
addr=0x10E52C;word(addr,0)
u.mem_write(0x10E51C,struct.pack('<H',6312))
u.mem_write(0x10E51D,b'\x38');u.mem_write(0x10E51E,struct.pack('<H',255<<6))
u.mem_write(0x10D0C0,struct.pack('<4H',0x2A,0,2,1))
call(0xD5E0C);assert read(addr)==4
print(f'PASS original C0B88/D8044/D5E0C:{cases} producer/consumer cases,both sides,positions0/4/10,bits0/2/31,set/clear/equal,immediate write despite queue0,duplicate producer suppression,unconditional consumer signal,no serial revalidation; queue/sync controlled,no gameplay bit meaning claimed')
