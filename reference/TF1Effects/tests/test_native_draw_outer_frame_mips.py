#!/usr/bin/env python3
"""Original frame entry at selected stages; skipped stages remain explicit."""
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
calls=[];summons=[];dispatches=[];preflight=1;barrier=0;capacity=1;permission=1;blocked=0;cost=0
ROW=0x1082F4
BASE=0x10E4EC
assert struct.unpack('<6I',u.mem_read(ROW,24))==(6092,0x9A8BC,0,0x678B8,0x5C4D8,0xA8C30)
def hook(uc,pc,size,data):
 regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
 endpoints=(0x64C28,0x5B564,0xFC150,0xE2BB0,0xD8574,0xF7644,0xF7650,0x21BE4,0x486FC,0x65BF0,0x47D40,0xBCCF4)
 if pc in endpoints:
  args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
  if pc==0x64C28:value=blocked
  elif pc==0x5B564:value=cost
  elif pc==0xFC150:value=1
  elif pc==0xE2BB0:value=capacity
  elif pc==0xD8574:value=permission
  elif pc==0x65BF0:value=preflight
  elif pc==0xBCCF4:value=barrier
  elif pc==0x21BE4:
   summons.append((args,word(args[1])));value=0
  elif pc==0xF7650:
   assert args[2]==24
   uc.mem_write(args[0],bytes(uc.mem_read(args[1],24)));value=args[0]
  elif pc==0xF7644:
   assert args[1]==24
   uc.mem_write(args[0],b'\0'*args[1]);value=args[0]
  else:value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 if pc==0x49744:dispatches.append(tuple(uc.reg_read(r) for r in regs[:2]))
 if not any(lo<=pc<hi for lo,hi in ((0x65AE0,0x65BF0),(0x654B0,0x65804),(0x49520,0x49644),(0x678B8,0x67910),(0x6779C,0x677A4),(0x48D74,0x48E78),(0x49BB0,0x49ECC),(0x4DE54,0x4DF78),(0x49744,0x49808),(0x9A8BC,0x9A980),(0xDF088,0xDF0FC),(0x4BA48,0x4BB4C),(0x4D0BC,0x4D240),(0x4DBEC,0x4DE54),(0x49B6C,0x49BB0))):raise AssertionError(hex(pc))
def write(uc,access,addr,size,value,data):
 assert 0x200000<=addr<0x210000 or 0x10C9E0<=addr<0x10CE60 or addr in (0x10CE6C,0x10CFA0,0x10CF94,0x111CB4,0x111CEC,0x10CE70,0x10CE60,0x10CF78,0x10CF7C,0x10CF80,0x10CF84,0x10CF88,0x10CF8C,0x10CF90,0x10CFB4),hex(addr)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
u.reg_write(UC_MIPS_REG_CP0_STATUS,u.reg_read(UC_MIPS_REG_CP0_STATUS)|(1<<29))
def invoke(pc,args):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 saved=((UC_MIPS_REG_S0,0x1234),(UC_MIPS_REG_S1,0x5678),(UC_MIPS_REG_S2,0x9ABC),(UC_MIPS_REG_S3,0xDEF0),(UC_MIPS_REG_S4,0x9876),(UC_MIPS_REG_S5,0x2468),(UC_MIPS_REG_S6,0x1357),(UC_MIPS_REG_S7,0x8642),(UC_MIPS_REG_FP,0xACE0))
 for r,v in saved:u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
 calls.clear();summons.clear();dispatches.clear();u.emu_start(pc,STOP,count=40000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
 assert all(u.reg_read(r)==v for r,v in saved)
 return u.reg_read(UC_MIPS_REG_V0)
def reset():
 for p in (0,1):
  put(0x10E4EC+p*0xFAC,8000);put(0x10C088+p*4,0)
 put(0x10CE6C,0xABCDEF01);put(0x10CF94,0);put(0x111CB4,0)
 put(0x111C7C,0);put(0x10CE70,0);put(0x10CE60,0)
 u.mem_write(0x10C9E0,b'\xA5'*0x300)



def descriptor(key):return 6092|((key&1)<<13)|((key>>1)<<22)
def hand(p,keys):
 put(BASE+p*0xFAC+12,len(keys));u.mem_write(BASE+p*0xFAC+0x120,b'\0'*32)
 for i,k in enumerate(keys):put(BASE+p*0xFAC+0x120+4*i,descriptor(k))
def fixture(p,flip):
 reset();put(0x10CE68,0);put(0x10CF80,1)
 for q in (0,1):u.mem_write(BASE+q*0xFAC+0x30,b'\0'*(11*20))
 for key,payload in ((258,0x11112222),(511,0x33334444)):
  assert invoke(0x49E40,(0x325017CC|(p<<31)|(flip<<24),key,payload))==1
 assert invoke(0x4DE54,())==1
 assert word(0x10CE60)==2
count=0
for p in (0,1):
 for flip in (0,1):
  for mode in range(3):
   preflight=1;capacity=1;permission=1;blocked=0;cost=0;barrier=0
   fixture(p,flip)
   keys=[258,511] if mode==0 else [511,258] if mode==1 else [258]
   hand(p,keys)
   entries=bytes(u.mem_read(0x10CCE0,48))
   # Earlier selection/prepare stages0..4 are fixture-controlled, not executed.
   put(0x10CF84,5);put(0x10CF8C,0xBAD);put(0x10CF90,0xBAD)
   assert invoke(0x4BA48,())==1
   assert word(0x10CF84)==6 and word(0x10CF88)==128
   assert word(0x10CE6C)==0x10CCF8 # LAST active entry, selected by real prologue
   assert word(0x10CF8C)==word(0x10CF90)==0 and not summons
   # Actual ownership gate defers stage6, then admits at effective owner.
   put(0x111C7C,1);put(0x10C084,1-(p^flip))
   for _ in range(2):
    assert invoke(0x4BA48,())==1
    assert word(0x10CF84)==6 and word(0x10CF88)==128 and not dispatches and not summons
   put(0x10C084,p^flip)
   assert invoke(0x4BA48,())==1
   assert dispatches==[(0x10CCF8,0x10CCE0)] # previous-entry pointer, NOT payload
   assert word(0x10CF88)==0 and word(0x10CF84)==7
   assert len(summons)==int(511 in keys)
   if summons:assert summons[0][0][1]==BASE+p*0xFAC+0x120+4*keys.index(511)
   assert bytes(u.mem_read(0x10CCE0,48))==entries
   # Jump to101 only as a bounded fixture: stages7..100 not claimed executed.
   put(0x10CF84,101);put(0x111C7C,0)
   assert invoke(0x4BA48,())==1
   assert word(0x10CE60)==1 and word(0x10CF84)==1
   assert word(0x10CF88)==0 # no previous per-entry phase restored
   # Likewise explicitly arrange the next frame at5 after its untested1..4.
   keys=list(reversed(keys));hand(p,keys);put(0x10CF84,5)
   assert invoke(0x4BA48,())==1 and word(0x10CE6C)==0x10CCE0
   assert invoke(0x4BA48,())==1
   assert dispatches==[(0x10CCE0,0)]
   assert len(summons)==1 and summons[0][0][1]==BASE+p*0xFAC+0x120+4*keys.index(258)
   assert word(0x10CF84)==7 and word(0x10CF88)==0
   # Empty-source final cleanup102 and busy barrier103 execute originally.
   put(0x10CF84,101)
   assert invoke(0x4BA48,())==1 and word(0x10CE60)==0 and word(0x10CF84)==103
   assert word(0x10CFB4)==1
   barrier=1;assert invoke(0x4BA48,())==1 and word(0x10CF84)==103
   barrier=0;assert invoke(0x4BA48,())==1 and word(0x10CF84)==104 and word(0x10CFB4)==0
   invoke(0x4BA48,());assert word(0x10CF80)==0
   count+=1
# Selected-stage preflight failure clears callback phase and skips resolver.
for p in (0,1):
 capacity=1;permission=1;blocked=0;cost=0;preflight=0;barrier=0
 fixture(p,0);hand(p,[258,511]);put(0x10CF84,5)
 assert invoke(0x4BA48,())==1 and word(0x10CF84)==7 and word(0x10CF88)==0
 assert not dispatches and not summons
print(f'PASS real4BA48 selected-stage frame: {count} two-entry cases,last-active selection,phase init/owner deferral,previous-entry argument,original resolver/reindex,pop101+empty cleanup102/barrier103/default104;2 preflight negatives. Stages0..4/7..100 explicitly skipped;preflight/pop-helper/barrier/constructor/gates controlled,no full scheduler/game proof')
