#!/usr/bin/env python3
"""Original registry lookup, Watapon admission and pending insertion; gates controlled."""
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
STOP, STACK = 0x203000, 0x208000
calls=[];snapshots=[];insertions=[];capacity=1;permission=1;blocked=0;cost=0
CTX=0x201100;ROW=0x1082F4
assert struct.unpack('<6I',u.mem_read(ROW,24))==(6092,0x9A8BC,0,0x678B8,0x5C4D8,0xA8C30)
def hook(uc,pc,size,data):
 regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
 endpoints=(0x64C28,0x5B564,0xFC150,0xE2BB0,0xD8574,0xF7644)
 if pc in endpoints:
  args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
  if pc==0x64C28:value=blocked
  elif pc==0x5B564:value=cost
  elif pc==0xFC150:value=1
  elif pc==0xE2BB0:value=capacity
  elif pc==0xD8574:value=permission
  elif pc==0xF7644:
   assert args[1]==24
   uc.mem_write(args[0],b'\0'*args[1]);value=args[0]
  else:value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 if pc==0x48D74:snapshots.append(bytes(uc.mem_read(uc.reg_read(UC_MIPS_REG_A0),24)))
 if pc==0x49BB0:insertions.append(tuple(uc.reg_read(r) for r in regs))
 if not any(lo<=pc<hi for lo,hi in ((0x65AE0,0x65BF0),(0x654B0,0x65804),(0x49520,0x49644),(0x678B8,0x67910),(0x6779C,0x677A4),(0x48D74,0x48E78),(0x49BB0,0x49ECC))):raise AssertionError(hex(pc))
def write(uc,access,addr,size,value,data):
 assert 0x200000<=addr<0x210000 or 0x10C9E0<=addr<0x10CCE0 or addr in (0x10CE6C,0x10CFA0,0x10CF94,0x111CB4,0x111CEC,0x10CE70),hex(addr)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
u.reg_write(UC_MIPS_REG_CP0_STATUS,u.reg_read(UC_MIPS_REG_CP0_STATUS)|(1<<29))
def invoke(pc,args):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 saved=((UC_MIPS_REG_S0,0x1234),(UC_MIPS_REG_S1,0x5678),(UC_MIPS_REG_S2,0x9ABC),(UC_MIPS_REG_S3,0xDEF0),(UC_MIPS_REG_S4,0x9876),(UC_MIPS_REG_S5,0x2468))
 for r,v in saved:u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
 calls.clear();snapshots.clear();insertions.clear();u.emu_start(pc,STOP,count=3000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
 assert all(u.reg_read(r)==v for r,v in saved)
 return u.reg_read(UC_MIPS_REG_V0)
def reset():
 for p in (0,1):
  put(0x10E4EC+p*0xFAC,8000);put(0x10C088+p*4,0)
 put(0x10CE6C,0xABCDEF01);put(0x10CF94,0);put(0x111CB4,0)
 put(0x111C7C,0);put(0x10CE70,0);put(0x10CE60,0)
 u.mem_write(0x10C9E0,b'\xA5'*0x300)

# Lookup uses unmodified original sorted tables. Exhaust all13-bit card IDs
# for each group and event25/event35 (group2 event35 deliberately routes group0).
lookup_cases=0
for group,base,n in ((0,0x100644,764),(1,0x104DFC,454),(2,0x1078A4,175),(3,0x108924,213)):
 for event in (25,35):
  source,last=(0x100644,764) if group==2 and event==35 else (base,n)
  count=last+1
  expected={word(source+i*24):source+i*24 for i in range(count)}
  assert len(expected)==count
  for cid in range(8192):
   u.mem_write(CTX,struct.pack('<HH',cid,(group<<12)|(event<<6))+b'\0'*20)
   actual=invoke(0x48D74,(CTX,));assert actual==expected.get(cid,0),(group,event,cid,hex(actual),hex(expected.get(cid,0)))
   lookup_cases+=1
count=0
for p in (0,1):
 for flip in (0,1):
  for key in (2,258,511):
   for failure in range(6):
    reset();capacity=int(failure!=1);permission=int(failure!=2);blocked=int(failure==3);cost=8000 if failure==4 else 8001 if failure==5 else 0
    raw=0x325017CC|(p<<31)|(flip<<24);payload=0xA5A50E01
    assert invoke(0x49E40,(raw,key,payload))==int(failure==0)
    assert word(0x10CE70)==int(failure==0)
    if failure==0:
     assert insertions==[(0,raw,key,payload)]
     assert len(snapshots)==1
     assert bytes(u.mem_read(0x10C9E0,24))==snapshots[0]
     assert struct.unpack_from('<I',snapshots[0],20)[0]==payload
     assert (struct.unpack_from('<H',snapshots[0],4)[0]>>6)&511==key
     assert bytes(u.mem_read(0x10C9E0+24,24))==b'\xA5'*24
    else:
     assert not insertions and bytes(u.mem_read(0x10C9E0,48))==b'\xA5'*48
    assert word(0x10CE6C)==0xABCDEF01 and word(0x10CE60)==0
    count+=1
# Sequential same-ID physical requests retain separate payloads; reject in
# between must not overwrite or increment the previous queue entry.
for p in (0,1):
 reset();capacity=1;permission=1;blocked=0;cost=0
 first=[]
 for key,payload in ((258,0x11112222),(511,0x33334444)):
  assert invoke(0x49E40,(0x325017CC|(p<<31),key,payload))==1
  first.append(bytes(u.mem_read(0x10C9E0+(len(first))*24,24)))
 assert word(0x10CE70)==2 and first[0]!=first[1]
 capacity=0
 assert invoke(0x49E40,(0x325017CC|(p<<31),3,0xFFFFFFFF))==0
 assert word(0x10CE70)==2 and bytes(u.mem_read(0x10C9E0,48))==b''.join(first)
print(f'PASS actual registry lookup:{lookup_cases} group/event/ID cases; original49E40/admission/lookup/condition/49BB0:{count} cases plus2 same-ID queue sequences; full24-byte key/payload preserved,negative insert isolation; resource/type/gates/memclear controlled,no game proof')
