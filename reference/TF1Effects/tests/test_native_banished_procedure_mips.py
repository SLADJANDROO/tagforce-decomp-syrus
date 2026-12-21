#!/usr/bin/env python3
"""Original Electrum phase machine and native batch depth; queue application modeled."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_V0,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_SP
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
assert struct.unpack_from('<6I',blob,0x1074B4)==(6639,0xF30E4,0,0x76C34,0,0)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size]);piles=[[],[]];pending=[];events=[]
regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
def word(a,v):u.mem_write(a,struct.pack('<I',v))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def sync():
 for p,keys in enumerate(piles):
  base=0x10E4EC+p*0xFAC;word(base+28,len(keys))
  u.mem_write(base+0xA80,b''.join(struct.pack('<I',6312|((k&1)<<13)|((k>>1)<<22)) for k in keys)+b'\0'*8)
  for k in keys:word(0x10E4EC+0x1F6C+4*k,6312)
def hook(uc,pc,n,data):
 if pc in (0xDF014,0xFC1C8,0xCD700):
  a,b,c,d=[uc.reg_read(r) for r in regs]
  if pc==0xDF014:value=piles[a].index(b) if b in piles[a] else 0xFFFFFFFF
  elif pc==0xFC1C8:assert a==6312;value=0
  else:
   if (a&0x7FFF)==63:
    p=b&1;k=b>>6;assert b&62==30 and k in piles[p]
    pending.append((p,k));events.append(('move',p,k))
   elif (a&0x7FFF)==84:
    p=(a>>15)&1;assert not piles[p];events.append(('shuffle',p))
   else:raise AssertionError(f'Unexpected command{a:#x}')
   value=1
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not any(lo<=pc<hi for lo,hi in ((0xF30E4,0xF3228),(0xC08C4,0xC0974),(0xC0A10,0xC0A94),(0xC41B0,0xC4248),(0xC05F8,0xC0650))):
  raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
def invoke(phase):
 word(0x10CF88,phase);u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,0x300000)
 u.emu_start(0xF30E4,0x300000,count=3000)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
 return u.reg_read(UC_MIPS_REG_V0)
cases=0
for active in (0,1):
 for original in (([],[]),([18],[]),([],[19]),([18,30],[19,31])):
  piles=[list(x) for x in original];pending.clear();events.clear();sync()
  word(0x111C60,active);word(0x111C58,0x12345678);word(0x111C7C,0)
  word(0x10CFB4,0);word(0x10CFA8,0);word(0x10CFB0,2)
  phase=0x80;steps=0
  while True:
   phase=invoke(phase);steps+=1;assert steps<30
   # Explicit model: native queued movement completes between resolver callbacks.
   for p,k in pending:piles[p].remove(k)
   pending.clear();sync()
   if phase==0:break
  assert not piles[0] and not piles[1] and read(0x10CFA8)==0 and read(0x10CFB0)==0
  expected=[]
  for p in (active,1-active):
   expected += [('move',p,k) for k in reversed(original[p])]
   if original[p]:expected.append(('shuffle',p))
  assert events==expected;cases+=1
# Counterexample: phase reentry without consuming the queued move repeats it.
piles=[[18],[]];pending.clear();events.clear();sync();word(0x111C60,0);word(0x10CFA8,0)
assert invoke(0x80)==0x7F
assert invoke(0x7F)==0x7E and invoke(0x7E)==0x7E
assert pending==[(0,18),(0,18)]
print(f'PASS original phased Banished procedure:{cases} complete controlled scenarios + no-completion counterexample; native batch bodies executed, imported lookups/queue completion modeled; no gameplay proof')
