#!/usr/bin/env python3
"""Original begin/end notification batching; no public Lua batch operations."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size]);captured=[]
def word(a,v):u.mem_write(a,struct.pack('<I',v))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def hook(uc,pc,n,data):
 if pc==0xEFA80:
  a,b,c,d=[uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)]
  assert (a,b,d)==(10,0xFFFFFFFF,2);captured.append(struct.unpack('<H',uc.mem_read(c,2))[0])
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0xC08C4<=pc<0xC0974 or 0xC0A10<=pc<0xC0A94):raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
def call(entry):
 u.reg_write(UC_MIPS_REG_RA,0x300000);u.reg_write(UC_MIPS_REG_SP,0x208000)
 u.emu_start(entry,0x300000,count=400)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
for p in (0,1):
 word(0x111C60,p);word(0x111C7C,0);word(0x10CFB4,0);word(0x10CFA8,0)
 word(0x10CFB0,3);word(0x10CFAC,10);word(0x10D064,1)
 call(0xC08C4)
 assert read(0x10CFA8)==1 and read(0x10CFB0)==0 and read(0x10CFAC)==11 and read(0x10D064)==0
 word(0x10CFB0,2);call(0xC08C4)
 assert read(0x10CFA8)==2 and read(0x10CFB0)==2 and read(0x10CFAC)==11
 call(0xC0A10);assert read(0x10CFA8)==1
 call(0xC0A10);assert read(0x10CFA8)==0 and read(0x10CFB0)==2
 # Deferred batch changes are serialized, not applied to local depth yet.
 word(0x111C7C,1);word(0x10C088+4*p,2);captured.clear()
 call(0xC08C4);call(0xC0A10)
 assert captured==[1,0] and read(0x10CFA8)==0
 # Unlike A9E94 notification publication, batch endpoints check block first.
 word(0x10CFB4,1);captured.clear();call(0xC08C4);call(0xC0A10)
 assert not captured and read(0x10CFA8)==0
 word(0x111C7C,0);word(0x10CFB4,0)
 call(0xC0A10);assert read(0x10CFA8)==0xFFFFFFFF # invalid unmatched close: original underflow
 word(0x10CFA8,0)
print('PASS original batch MIPS:nesting,first-open reset,pending preservation,deferred10 payloads,block precedence,both players; unmatched close underflows natively,no public Lua begin/end')
