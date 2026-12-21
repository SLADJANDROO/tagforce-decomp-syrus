#!/usr/bin/env python3
"""Original Watapon packed admission/condition/modal prepare; controlled imports."""
from pathlib import Path
import hashlib, struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.mips_const import *
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/codex'))
from inventory_native_queue import EU_SHA256
binary = (ROOT / 'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(binary).hexdigest() == EU_SHA256
sh = struct.unpack_from('<I', binary, 32)[0]
sections = [struct.unpack_from('<10I', binary, sh + 40*i) for i in range(struct.unpack_from('<H', binary, 48)[0])]
u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_MIPS32_24KF)
u.mem_map(0, 0x120000)
u.mem_map(0x200000, 0x10000)
for s in sections:
    if s[2] & 2 and s[1] != 8:
        u.mem_write(s[3], binary[s[4]:s[4]+s[5]])
def word(addr): return struct.unpack('<I', u.mem_read(addr, 4))[0]
def put(addr, value): u.mem_write(addr, struct.pack('<I', value))
assert word(0x10A21C+0x55*4)==0xCDE4C
assert word(0xCDE4C)==0x0C03532F and word(0xCDE50)==0
STOP, STACK = 0x203000, 0x208000
calls=[];snapshots=[];capacity=1;permission=1;blocked=0;cost=0;row_present=True
prep_block=0
CTX=0x201100;ROW=0x1082F4
assert struct.unpack('<6I',u.mem_read(ROW,24))==(6092,0x9A8BC,0,0x678B8,0x5C4D8,0xA8C30)
def hook(uc,pc,size,data):
 regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
 endpoints=(0x64C28,0x5B564,0xFC150,0x48D74,0xE2BB0,0xD8574,0x65EE4,0x4589C,0x45960,0x3B24,0xBD268)
 if pc in endpoints:
  args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
  if pc==0x48D74:
   snapshots.append(bytes(uc.mem_read(args[0],24)))
   value=ROW if row_present else 0
  elif pc==0x64C28:value=blocked
  elif pc==0x5B564:value=cost
  elif pc==0xFC150:value=1
  elif pc==0xE2BB0:value=capacity
  elif pc==0xD8574:value=permission
  elif pc==0x65EE4:value=prep_block
  else:value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 if not any(lo<=pc<hi for lo,hi in ((0x65AE0,0x65BF0),(0x654B0,0x65804),(0x49520,0x49644),(0x678B8,0x67910),(0x6779C,0x677A4),(0x5C4D8,0x5C6D4),(0xA8C30,0xA8C58))):raise AssertionError(hex(pc))
def write(uc,access,addr,size,value,data):
 assert 0x200000<=addr<0x210000 or addr in (0x10CE6C,0x10CFA0,0x10CF94,0x111CB4,0x111CEC),hex(addr)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
u.reg_write(UC_MIPS_REG_CP0_STATUS,u.reg_read(UC_MIPS_REG_CP0_STATUS)|(1<<29))
def invoke(pc,args):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 saved=((UC_MIPS_REG_S0,0x1234),(UC_MIPS_REG_S1,0x5678),(UC_MIPS_REG_S2,0x9ABC),(UC_MIPS_REG_S3,0xDEF0),(UC_MIPS_REG_S4,0x9876))
 for r,v in saved:u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
 calls.clear();snapshots.clear();u.emu_start(pc,STOP,count=3000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
 assert all(u.reg_read(r)==v for r,v in saved)
 return u.reg_read(UC_MIPS_REG_V0)
def context(p,flip,key):
 u.mem_write(CTX,struct.pack('<HHHH',6092,p|(16<<1)|(25<<6)|(2<<12)|(flip<<14),key<<6,0)+b'\0'*16)
def reset():
 for p in (0,1):
  put(0x10E4EC+p*0xFAC,8000);put(0x10C088+p*4,0)
 put(0x10CE6C,0xABCDEF01);put(0x10CF94,0);put(0x111CB4,0)
count=0
for p in (0,1):
 for flip in (0,1):
  for key in (1,258,511):
   for failure in range(6):
    reset();capacity=int(failure!=1);permission=int(failure!=2);blocked=int(failure==3);cost=8001 if failure==4 else 0;row_present=failure!=5
    raw=0x325017CC|(p<<31)|(flip<<24);payload=0xA5A50E01
    result=invoke(0x65AE0,(raw,key,payload))
    assert result==int(failure in (0,5))
    if snapshots:
     ctx=snapshots[0];flags=struct.unpack_from('<H',ctx,2)[0]
     assert struct.unpack_from('<H',ctx)[0]==6092
     assert flags&1==p and (flags>>1)&31==16 and (flags>>6)&63==25
     assert (flags>>12)&3==2 and (flags>>14)&1==flip
     assert (struct.unpack_from('<H',ctx,4)[0]>>6)&511==key
     assert struct.unpack_from('<I',ctx,20)[0]==payload
    if failure in (0,1,2):
     assert [a[0] for pc,a in calls if pc==0xE2BB0]==[p^flip]
     assert [a[0] for pc,a in calls if pc==0xD8574]==([] if failure==1 else [p^flip])
    assert word(0x10CE6C)==0xABCDEF01
    count+=1
# Resource threshold is strict: equal cost does not pass this native layer.
capacity=1;permission=1;blocked=0;row_present=True
for p in (0,1):
 for cost in (7999,8000,8001):
  reset()
  assert invoke(0x65AE0,(0x325017CC|(p<<31),511,0xDEADBEEF))==int(cost<8000)
# Shared prepare function: real admission check and original modal prepare. Global
# prepare phase is separate from event code and native action command phase.
capacity=1;permission=1;blocked=0;cost=0;row_present=True
prepare_cases=0
for p in (0,1):
 for flip in (0,1):
  for key in (1,511):
   reset();context(p,flip,key)
   assert invoke(0x5C4D8,(CTX,0))==0 and word(0x10CF94)==1
   assert [(a[0],a[1]) for pc,a in calls if pc==0x45960]==[(250,key)]
   put(0x111CB4,1);assert invoke(0x5C4D8,(CTX,0))==1 and word(0x10CF94)==1
   put(0x111CB4,0);assert invoke(0x5C4D8,(CTX,0))==0 and word(0x10CF94)==2
   assert invoke(0x5C4D8,(CTX,0))==0xFFFFFFFF
   prepare_cases+=1
# Native stage4 callback forwards card/player, not draw selector/admission.
for p in (0,1):
 reset();context(p,0,511)
 assert invoke(0xA8C30,(CTX,))==1
 assert [(a[0],a[1]) for pc,a in calls if pc==0xBD268]==[(p,6092)]
# Prepare cancellation paths retain stage0 and do not launch modal UI.
for mode in (0,1):
 reset();context(0,0,1);prep_block=int(mode==0);capacity=int(mode!=1)
 assert invoke(0x5C4D8,(CTX,0))==0xFFFFFFFF and word(0x10CF94)==0
 assert not any(pc in (0x45960,0x3B24) for pc,_ in calls)
print(f'PASS Watapon admission/condition/prepare: {count} original context/admission chains,{prepare_cases} modal phase chains,cancellation/stage4 callback; exact group2/event25/location16/physical key/payload,effective player XOR,missing-row native accept,6 resource-boundary cases; lookup/gates/UI controlled,no game/custom-G1 proof')
