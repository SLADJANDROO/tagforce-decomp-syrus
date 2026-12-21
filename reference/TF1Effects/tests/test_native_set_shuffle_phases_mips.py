#!/usr/bin/env python3
"""Original Drill resolver phase order; external imports/queue controlled."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_CPU_MIPS32_24KC,UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_RA,UC_MIPS_REG_PC,UC_MIPS_REG_SP,UC_MIPS_REG_V0
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_MIPS32_24KC);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n])
CTX,CURSOR,STOP=0x201000,0x201100,0x203000
calls=[]
def hook(uc,pc,size,data):
 if pc in (0x47334,0xFC108,0xE381C,0xC14B4,0xC23E0,0xBD28C,0xC08B0,0xCD700):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
  calls.append((pc,args))
  uc.reg_write(UC_MIPS_REG_V0,CURSOR if pc==0x47334 else 5 if pc==0xE381C else 0)
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not any(lo<=pc<hi for lo,hi in ((0xF19E0,0xF1C0C),(0xC440C,0xC445C),(0xC05F8,0xC0628))):raise AssertionError(hex(pc))
u.hook_add(UC_HOOK_CODE,hook)
def run(phase,p):
 u.mem_write(0x10CF88,struct.pack('<I',phase));u.mem_write(CTX,struct.pack('<HH',6574,p)+b'\0'*20)
 for r,v in ((UC_MIPS_REG_A0,CTX),(UC_MIPS_REG_A1,0),(UC_MIPS_REG_SP,0x208000),(UC_MIPS_REG_RA,STOP)):u.reg_write(r,v)
 calls.clear();u.emu_start(0xF19E0,STOP,count=500)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
 return u.reg_read(UC_MIPS_REG_V0),list(calls)
for p in (0,1):
 for key in (0,1,18,255,510,511):
  # Synthetic native cursor input, not a claim about selector/candidate creation.
  u.mem_write(CURSOR,struct.pack('<HH',4348|((key&1)<<13),(key>>1)<<6))
  result,events=run(126,p)
  assert result==125
  assert [args for pc,args in events if pc==0xCD700]==[(0x41,p|26|(key<<6),p|10,0)],(p,key,events)
  assert not any(pc==0xC14B4 for pc,_ in events)
  result,events=run(125,p);assert result==100
  assert any(pc==0xC14B4 for pc,_ in events) and not any(pc==0xCD700 for pc,_ in events)
  result,events=run(100,p);assert result==0
  assert [args[0] for pc,args in events if pc==0xCD700]==[0x54|(p<<15)]
  result,events=run(124,p);assert result==0 and not events
print('PASS original F19E0+C440C+C05F8:12 key/owner scenarios,Set126->125,separate lock125->100,shuffle100->0,wrong-phase negative;cursor/native imports/queue controlled,no consumer/game proof')
