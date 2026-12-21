#!/usr/bin/env python3
"""Original active-selector stages0..3 and prepare outcome interpretation."""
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
calls=[];prepares=[];selector_block=0;capacity=1;permission=1;blocked=0;cost=0
ROW=0x1082F4
BASE=0x10E4EC
assert struct.unpack('<6I',u.mem_read(ROW,24))==(6092,0x9A8BC,0,0x678B8,0x5C4D8,0xA8C30)
def hook(uc,pc,size,data):
 regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
 endpoints=(0x64C28,0x5B564,0xFC150,0xE2BB0,0xD8574,0xF7644,0xF7650,0x47D40,0xB9924,0xAA018,0x4A42C,0x65EE4,0x45960,0xFC1E8,0xBD268,0xBCCF4,0xCD700)
 if pc in endpoints:
  args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
  if pc==0x64C28:value=blocked
  elif pc==0x5B564:value=cost
  elif pc==0xFC150:value=1
  elif pc==0xE2BB0:value=capacity
  elif pc==0xD8574:value=permission
  elif pc==0xB9924:value=selector_block
  elif pc in (0x47D40,0xAA018,0x4A42C,0x65EE4,0x45960,0xFC1E8,0xBD268,0xBCCF4,0xCD700):value=0
  elif pc==0xF7650:
   assert args[2]==24
   uc.mem_write(args[0],bytes(uc.mem_read(args[1],24)));value=args[0]
  elif pc==0xF7644:
   assert args[1]==24
   uc.mem_write(args[0],b'\0'*args[1]);value=args[0]
  else:value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 if pc==0x49644:prepares.append(tuple(uc.reg_read(r) for r in regs[:2]))
 if not any(lo<=pc<hi for lo,hi in ((0x65AE0,0x65BF0),(0x654B0,0x65804),(0x49520,0x49744),(0x678B8,0x67910),(0x6779C,0x677A4),(0x48D74,0x48E78),(0x49BB0,0x49ECC),(0x4DE54,0x4DF78),(0x49B6C,0x49BB0),(0x5C4D8,0x5C6D4),(0x4AC60,0x4AE24),(0x4B028,0x4B658),(0xA8C30,0xA8C58),(0x4B9D4,0x4BA48))):raise AssertionError(hex(pc))

def write(uc,access,addr,size,value,data):
 assert 0x200000<=addr<0x210000 or 0x10C9E0<=addr<0x10CE60 or addr in (0x10CE6C,0x10CFA0,0x10CF94,0x111CB4,0x111CEC,0x10CE70,0x10CE60,0x10CF78,0x10CF7C,0x10CF80,0x10CF84,0x10CF88,0x10CF8C,0x10CF90,0x10CFB4,0x10CFB0,0x10CE64,0x10CE68,0x10C9D1,0x10CF98,0x10CF9C,0x10D064),hex(addr)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
u.reg_write(UC_MIPS_REG_CP0_STATUS,u.reg_read(UC_MIPS_REG_CP0_STATUS)|(1<<29))
def invoke(pc,args):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 saved=((UC_MIPS_REG_S0,0x1234),(UC_MIPS_REG_S1,0x5678),(UC_MIPS_REG_S2,0x9ABC),(UC_MIPS_REG_S3,0xDEF0),(UC_MIPS_REG_S4,0x9876),(UC_MIPS_REG_S5,0x2468),(UC_MIPS_REG_S6,0x1357),(UC_MIPS_REG_S7,0x8642),(UC_MIPS_REG_FP,0xACE0))
 for r,v in saved:u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
 calls.clear();prepares.clear();u.emu_start(pc,STOP,count=40000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
 assert all(u.reg_read(r)==v for r,v in saved)
 return u.reg_read(UC_MIPS_REG_V0)
def reset():
 for p in (0,1):
  put(0x10E4EC+p*0xFAC,8000);put(0x10C088+p*4,0)
 put(0x10CE6C,0xABCDEF01);put(0x10CF94,0);put(0x111CB4,0)
 put(0x111C7C,0);put(0x10CE70,0);put(0x10CE60,0)
 u.mem_write(0x10C9E0,b'\xA5'*0x300)




def fixture(p,flip):
 reset();put(0x10CE68,0)
 for key,payload in ((258,0x11112222),(511,0x33334444)):
  assert invoke(0x49E40,(0x325017CC|(p<<31)|(flip<<24),key,payload))==1
 assert invoke(0x4DE54,())==1
 u.mem_write(0x10C9D1,b'\0');put(0x111CB4,0)
count=0
for p in (0,1):
 for flip in (0,1):
  for cursor in (0,1):
   for positive in (0,1):
    capacity=1;permission=1;blocked=0;cost=0;selector_block=0
    fixture(p,flip)
    # Native selector stage0 sets cursor0. Entry advancement stages4..8 are
    # not executed; cursor1 is deliberately arranged after stage0.
    assert invoke(0x4AC60,())==1
    assert word(0x10CF7C)==1 and word(0x10CE64)==0 and word(0x10CFB4)==1
    put(0x10CE64,cursor)
    assert invoke(0x4AC60,())==1 and word(0x10CF7C)==2
    entry=0x10CCE0+24*cursor;previous=entry-24 if cursor else 0
    assert invoke(0x4AC60,())==1
    assert word(0x10CF7C)==3 and word(0x10CF94)==1
    assert word(0x10CE6C)==entry and prepares==[(entry,previous)]
    assert [(a[0],a[1]) for pc,a in calls if pc==0x45960]==[(250,(258,511)[cursor])]
    # Actual ownership gate holds selector3 without invoking prepare again.
    put(0x111C7C,1);put(0x10C084,1-(p^flip))
    for _ in range(2):
     assert invoke(0x4AC60,())==1 and word(0x10CF7C)==3 and not prepares
     assert word(0x10CF94)==1
    put(0x10C084,p^flip);put(0x111CB4,positive)
    assert invoke(0x4AC60,())==1
    if positive:
     assert word(0x10CF7C)==4 and word(0x10CF94)==1
     assert u.mem_read(entry+3,1)[0]&128
    else:
     assert word(0x10CF7C)==3 and word(0x10CF94)==2
     assert invoke(0x4AC60,())==1 and word(0x10CF7C)==6
     assert not u.mem_read(entry+3,1)[0]&128
    assert u.mem_read(0x10C9D1,1)[0]&32
    assert word(entry+20)==(0x11112222,0x33334444)[cursor]
    count+=1
# Native stage0 blockers do not initialize cursor or advance selector state.
selector_block=1;fixture(0,0);put(0x10CE64,1)
assert invoke(0x4AC60,())==1 and word(0x10CF7C)==0 and word(0x10CE64)==1
# Native terminal/default selector paths hand control to frame0; stages4..8,
#11..14 are explicitly not exercised by these arranged-state boundary cases.
selector_block=0
for phase in (9,10,15,0xFFFFFFFF):
 fixture(0,0);put(0x10CF7C,phase);put(0x10CFB0,99);put(0x10D064,99)
 assert invoke(0x4AC60,())==1
 assert word(0x10CF78)==0 and word(0x10CF80)==1 and word(0x10CF84)==0
 assert word(0x10CE68)==2 and word(0x10CFB4)==word(0x10CFB0)==word(0x10D064)==0
print(f'PASS original4AC60 stages0..3:{count} controller/route/cursor/prepare-outcome cases,physical key/previous-pointer/payload,owner hold,positive1 vs negative-1;1 blocker+4 arranged terminal handoffs; gates/UI/bookkeeping controlled,initial subtest stops before4..8/11..14,no full scheduler/game proof')

# Continue naturally through0..8 without arranging cursor or terminal state.
# Constructor/resolver is not called by these selector-only cases; stop at11.
natural_cases=0
for p in (0,1):
 for flip in (0,1):
  for choices in ((1,1),(0,1),(1,0),(0,0)):
   selector_block=0;fixture(p,flip)
   visited=[];post_callbacks=[];commands=[]
   for step in range(100):
    phase=word(0x10CF7C)
    if phase==11 or (word(0x10CF78)==0 and word(0x10CF80)==0):break
    visited.append(phase)
    if phase==3 and word(0x10CF94)==1:
     current=0x10CCE0+24*word(0x10CE64)
     key=(word(current+4)>>6)&511
     put(0x111CB4,choices[(258,511).index(key)])
    assert invoke(0x4AC60,())==1
    post_callbacks.extend(a for pc,a in calls if pc==0xBD268)
    commands.extend(a for pc,a in calls if pc==0xCD700)
   else:raise AssertionError('selector failed to reach bounded exit')
   selected=[(k,v) for k,v in zip((258,511),choices) if v]
   assert word(0x10CE60)==len(selected)
   assert len(post_callbacks)==len(selected)
   assert all(a[:2]==(p,6092) for a in post_callbacks)
   for i,(key,_) in enumerate(selected):
    entry=0x10CCE0+24*i
    assert (word(entry+4)>>6)&511==key
    assert u.mem_read(entry+3,1)[0]&128 and u.mem_read(entry+4,1)[0]&1
    assert word(entry+20)==(0x11112222 if key==258 else 0x33334444)
   if selected:
    assert word(0x10CF7C)==11 and 6 in visited
    assert commands==([(0x12|(p<<15),16,1,0),(0x12|(p<<15),16,2,0)] if len(selected)==2 else [])
    assert (8 in visited)==(len(selected)==2)
   else:
    assert not commands and word(0x10CF78)==word(0x10CF80)==word(0x10CFB4)==0
   natural_cases+=1
print(f'PASS natural selector continuation:{natural_cases} two-request outcome patterns,both players/routebits,original0..8,cursor advancement,reject compaction,postprepare flags/payload,stop11 or all-rejected exit; command12 capture/barriers/UI/gates controlled,no full scheduler/game proof')
