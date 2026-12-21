#!/usr/bin/env python3
"""Original frame states100..104 and47D40, on explicit MIPS32r2 CPU24Kc.

No code rewriting or Allegrex/VFPU emulation. Busy/queue/record/DB endpoints
remain controlled. Both native EXT sites execute unchanged.
"""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import (UC_CPU_MIPS32_24KC,UC_MIPS_REG_A0,UC_MIPS_REG_A1,
 UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_V0)
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
a,o,n=text_section(blob)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_MIPS32_24KC)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,blob[o:o+n])
STOP=0x203000;busy=0;snapshot=0;calls=[];ext_seen=set()
CONSUME39="--consume39" in sys.argv
assert struct.unpack_from("<I",blob,0x10A27C+4*0x39)[0]==0xCDC8C
assert struct.unpack_from("<I",blob,0xCDCEC)[0]==0x0C0345E5
def word(a,v):u.mem_write(a,struct.pack('<I',v&0xffffffff))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def field(p,z):return 0x10E4EC+p*0xFAC+20*z
def hook(uc,pc,size,data):
 args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
 if pc in (0x4DB84,0x4DCC0):ext_seen.add(pc)
 if pc in (0xBCCF4,0x47BB0,0xCD700,0xCA8C8,0xDF3F0,0xC16C8,0xF7588):
  calls.append((pc,args))
  if pc==0xBCCF4:value=busy
  elif pc==0x47BB0:value=snapshot
  elif pc==0xDF3F0:value=struct.unpack('<H',uc.mem_read(field(args[0],args[1])+0x30,2))[0]&0x1fff
  else:value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0x4BA48<=pc<0x4BB4C or 0x4DB38<=pc<0x4DE54 or
           0x47D40<=pc<0x47E70 or 0xC0B88<=pc<0xC0C38 or 0xD8044<=pc<0xD80D8 or (CONSUME39 and 0xD1794<=pc<0xD183C)):
  raise AssertionError(f'Unexpected original branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
def reset(depth=1,state=100,position=11,player=0):
 global busy,snapshot
 busy=0;snapshot=0;calls.clear()
 u.mem_write(0x10CCE0,b'\0'*120);u.mem_write(0x10E4EC,b'\0'*0x1F58)
 ctx=0x10CCE0+24*(depth-1)
 u.mem_write(ctx,struct.pack('<HBB',4348,player|(position<<1),0x10))
 word(0x10CE60,depth);word(0x10CE68,0);word(0x10CF84,state);word(0x10CF80,1)
 word(0x10CF88,0);word(0x10CF8C,33);word(0x10CF90,44);word(0x10CFB4,0)
 word(0x111C7C,0);word(0x10C084,player);word(0x111C60,player);word(0x110454,0)
 return ctx
def invoke(entry=0x4BA48):
 u.reg_write(UC_MIPS_REG_RA,STOP);u.reg_write(UC_MIPS_REG_SP,0x208000)
 u.emu_start(entry,STOP,count=10000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
 if entry==0x4BA48:assert u.reg_read(UC_MIPS_REG_V0)==1
 assert (read(0x10CF88),read(0x10CF8C),read(0x10CF90))==(0,33,44)

# State100: source bit1 queues action39; it is not an automatic one-shot.
for depth in (1,2,4):
 for p in (0,1):
  for pos in (0,4,10,11):
   reset(depth,100,pos,p)
   if pos<11:
    word(field(p,pos)+0x40,2)
    if CONSUME39:u.mem_write(field(p,pos)+0x30,struct.pack('<H',6312))
   invoke()
   if pos<11:
    assert read(0x10CF84)==100
    assert calls==[(0xCD700,(0x39|(p<<15),pos,0,0))]
    if CONSUME39:
     u.mem_write(0x10D0C0,struct.pack('<4H',*calls[0][1]))
     word(0x111C5C,0xFFFFFFFF);word(0x10D8CC,77)
     invoke(0xD1794)
     assert read(field(p,pos)+0x40)==0 and read(0x111C5C)==0
     assert struct.unpack('<H',u.mem_read(field(p,pos)+0x34,2))[0]==0
     assert calls[-1]==(0xF7588,(36,0,0,0)) and read(0x10D8CC)==0
     invoke();assert read(0x10CF84)==101 and calls[-1][0]==0xBCCF4
    else:
     invoke();assert len(calls)==2 and calls[-1]==calls[0]
   else:
    assert read(0x10CF84)==101 and [pc for pc,_ in calls]==[0xBCCF4]
# Busy/idle barrier without marked source.
for state in (100,103):
 reset(state=state);word(0x10CFB4,1 if state==103 else 0);busy=1
 invoke();assert read(0x10CF84)==state
 busy=0;invoke();assert read(0x10CF84)==state+1
 if state==103:assert read(0x10CFB4)==0
# Pop preserves shared scratch, restarts remaining frame at1, not its old phase6.
for depth in (2,4):
 reset(depth,101);before=bytes(u.mem_read(0x10CCE0,120));invoke()
 assert read(0x10CE60)==depth-1 and read(0x10CF84)==1 and read(0x10CFB4)==0
 assert bytes(u.mem_read(0x10CCE0,120))==before
 assert [pc for pc,_ in calls]==[0x47BB0,0x47BB0]
# Last pop falls through empty state102 in the SAME call, then103/104/default.
reset(1,101);invoke()
assert read(0x10CE60)==0 and read(0x10CF84)==103 and read(0x10CFB4)==1
invoke();assert read(0x10CF84)==104 and read(0x10CFB4)==0 and read(0x10CF80)==1
invoke();assert read(0x10CF80)==0
# Nonempty102: reverse source-frame order, then both-player11-position scan.
reset(1,102);word(0x10CE60,0);word(0x10CE68,2)
u.mem_write(0x10CCE2,b'\0');u.mem_write(0x10CCFA,bytes([1|(4<<1)]))
for p,z,cid,extra in ((0,0,6312,0),(1,4,5528,1)):
 f=field(p,z);u.mem_write(f+0x30,struct.pack('<H',cid));word(f+0x40,4)
 u.mem_write(f+0x38,struct.pack('<H',extra))
invoke();assert read(0x10CF84)==103 and read(0x10CFB4)==1
assert read(field(0,0)+0x40)==0 and read(field(1,4)+0x40)==4
selected=[(pc,args) for pc,args in calls if pc in (0xCA8C8,0xCD700)]
assert selected==[(0xCA8C8,(1,4,0,0)),(0xCD700,(0x2A,0,2,0))]
records=[args for pc,args in calls if pc==0xC16C8]
assert records==[(0,0,5658,1),(0,0,5400,1),(1,4,5526,1),(1,4,5658,1),(1,4,5400,1)]
assert ext_seen=={0x4DB84,0x4DCC0}
print('PASS original frame100..104:24 source cases,action39 boundary,busy barriers,pop depths2/4,last-pop fallthrough,nonempty102 reverse sources/native bit clear/record requests,shared scratch unchanged; CPU24Kc executes original EXT,queue/busy/DB/record/snapshot controlled,no full game scheduler proof')

if CONSUME39:
 # Occupied consumer has no already-clear suppression; a second replay stamps again.
 reset();word(field(0,0)+0x40,2);u.mem_write(field(0,0)+0x30,struct.pack('<H',6312))
 u.mem_write(0x10D0C0,struct.pack('<4H',0x39,0,0,0));word(0x111C5C,0xFFFF)
 invoke(0xD1794)
 assert read(0x111C5C)==0x10000 and struct.unpack('<H',u.mem_read(field(0,0)+0x34,2))[0]==0
 invoke(0xD1794);assert read(0x111C5C)==0x10001
 # Empty slot: no stamp/bit clear/signal, but state10D8CC still clears.
 reset();word(field(0,0)+0x40,2);word(0x111C5C,7);word(0x10D8CC,77)
 u.mem_write(0x10D0C0,struct.pack('<4H',0x39,0,0,0));invoke(0xD1794)
 assert read(field(0,0)+0x40)==2 and read(0x111C5C)==7 and not calls and read(0x10D8CC)==0
 print('PASS action39 integration:actual D1794/D8044 clears occupied source bit1 and allows100->101,32-bit global/16-bit stamp wrap,replay restamps,empty-slot negative; dequeue/signal controlled,no full queue proof')
