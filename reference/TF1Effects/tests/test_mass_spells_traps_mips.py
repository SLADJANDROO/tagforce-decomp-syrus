#!/usr/bin/env python3
"""Original generic callbacks/wrappers; mask collector and C9D80 controlled."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_V0
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n]);calls=[]
mask=0
CTX,STOP=0x201000,0x203000
# Original main-table rows: Tempesta Potente and Ritorno Totale.
assert struct.unpack_from('<2I',b,0x101574)==(4891,0x7837C)
assert struct.unpack_from('<2I',b,0x1016F4)==(4910,0x81EB0)
def hook(uc,pc,size,data):
 if pc in (0x4901C,0xC9D80):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
  calls.append((pc,args));uc.reg_write(UC_MIPS_REG_V0,mask if pc==0x4901C else 0x12345678)
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not any(lo<=pc<hi for lo,hi in ((0x7837C,0x783B0),(0x81EB0,0x81EE4),(0xCA0C0,0xCA0CC),(0xCA5FC,0xCA608))):raise AssertionError(hex(pc))
u.hook_add(UC_HOOK_CODE,hook)
count=0
for mode,callback,wrapper,dest,flags in ((0,0x81EB0,0xCA5FC,11,0),(1,0x7837C,0xCA0C0,14,2)):
 for mask in (0,1<<5,1<<10,1<<21,1<<26,0x07E007E0,1,1<<20):
  for entry in (callback,wrapper):
   for r,v in ((UC_MIPS_REG_A0,CTX),(UC_MIPS_REG_A1,mask),(UC_MIPS_REG_A2,99),(UC_MIPS_REG_A3,88),
               (UC_MIPS_REG_RA,STOP),(UC_MIPS_REG_SP,0x208000)):u.reg_write(r,v)
   calls.clear();u.emu_start(entry,STOP,count=80)
   assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
   assert [x for pc,x in calls if pc==0xC9D80]==[(CTX,mask,dest,flags)]
   assert (any(pc==0x4901C for pc,_ in calls))==(entry==callback)
   assert u.reg_read(UC_MIPS_REG_V0)==(0 if entry==callback else 0x12345678)
   count+=1
print(f'PASS original mass callbacks/wrappers:{count} mask/policy/entry cases,real context forwarding,Hand11/flags0 vsGY14/flags2,delay slots,callback0 vs wrapper result;Monster/zero-mask counterexamples;collector/C9D80 controlled')
