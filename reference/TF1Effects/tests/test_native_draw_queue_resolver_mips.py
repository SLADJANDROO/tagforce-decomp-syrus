#!/usr/bin/env python3
"""Original pending->active->Watapon resolver association; imports controlled."""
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
calls=[];summons=[];capacity=1;permission=1;blocked=0;cost=0
ROW=0x1082F4
BASE=0x10E4EC
assert struct.unpack('<6I',u.mem_read(ROW,24))==(6092,0x9A8BC,0,0x678B8,0x5C4D8,0xA8C30)
def hook(uc,pc,size,data):
 regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
 endpoints=(0x64C28,0x5B564,0xFC150,0xE2BB0,0xD8574,0xF7644,0xF7650,0x21BE4,0xDBB0C)
 if pc in endpoints:
  args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
  if pc==0x64C28:value=blocked
  elif pc==0x5B564:value=cost
  elif pc==0xFC150:value=1
  elif pc==0xE2BB0:value=capacity
  elif pc==0xD8574:value=permission
  elif pc==0xDBB0C:value=int(args[0]==6092)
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
 if not any(lo<=pc<hi for lo,hi in ((0x65AE0,0x65BF0),(0x654B0,0x65804),(0x49520,0x49644),(0x678B8,0x67910),(0x6779C,0x677A4),(0x48D74,0x48E78),(0x49BB0,0x49ECC),(0x4DE54,0x4E0A0),(0x49744,0x49808),(0x9A8BC,0x9A980),(0xDF088,0xDF0FC))):raise AssertionError(hex(pc))
def write(uc,access,addr,size,value,data):
 assert 0x200000<=addr<0x210000 or 0x10C9E0<=addr<0x10CE60 or addr in (0x10CE6C,0x10CFA0,0x10CF94,0x111CB4,0x111CEC,0x10CE70,0x10CE60,0x10CF78,0x10CF7C),hex(addr)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
u.reg_write(UC_MIPS_REG_CP0_STATUS,u.reg_read(UC_MIPS_REG_CP0_STATUS)|(1<<29))
def invoke(pc,args):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 saved=((UC_MIPS_REG_S0,0x1234),(UC_MIPS_REG_S1,0x5678),(UC_MIPS_REG_S2,0x9ABC),(UC_MIPS_REG_S3,0xDEF0),(UC_MIPS_REG_S4,0x9876),(UC_MIPS_REG_S5,0x2468))
 for r,v in saved:u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
 calls.clear();summons.clear();u.emu_start(pc,STOP,count=40000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
 assert all(u.reg_read(r)==v for r,v in saved)
 return u.reg_read(UC_MIPS_REG_V0)
def reset():
 for p in (0,1):
  put(0x10E4EC+p*0xFAC,8000);put(0x10C088+p*4,0)
 put(0x10CE6C,0xABCDEF01);put(0x10CF94,0);put(0x111CB4,0)
 put(0x111C7C,0);put(0x10CE70,0);put(0x10CE60,0)
 u.mem_write(0x10C9E0,b'\xA5'*0x300)


def descriptor(key,cid=6092):return cid|((key&1)<<13)|((key>>1)<<22)
def hand(p,keys):
 put(BASE+p*0xFAC+12,len(keys))
 u.mem_write(BASE+p*0xFAC+0x120,b'\0'*32)
 for i,k in enumerate(keys):put(BASE+p*0xFAC+0x120+4*i,descriptor(k))
count=0
for p in (0,1):
 for mode in range(9):
  reset();capacity=1;permission=1;blocked=0;cost=0
  payloads=(0x11112222,0x33334444)
  for key,payload in zip((258,511),payloads):
   assert invoke(0x49E40,(0x325017CC|(p<<31),key,payload))==1
  pending=bytes(u.mem_read(0x10C9E0,48))
  assert invoke(0x4DE54,())==1
  assert word(0x10CE60)==2 and word(0x10CE70)==0
  assert bytes(u.mem_read(0x10CCE0,48))==pending
  keys=[258,511] if mode==0 else [511,258] if mode==1 else [511] if mode==2 else [2,511] if mode==3 else [] if mode==4 else [258,511]
  hand(p,keys);hand(1-p,[258,511])
  if mode==5:put(BASE+p*0xFAC+0x120,descriptor(258,6312))
  if mode==6:capacity=0
  if mode==7:permission=0
  for i,key in enumerate((258,511)):
   if mode==8 and i==1:
    keys.reverse();hand(p,keys) # index changes between the two resolutions
   entry=0x10CCE0+24*i
   before=bytes(u.mem_read(entry,24))
   assert struct.unpack_from('<I',before,20)[0]==payloads[i]
   # Direct dispatcher call, not a full outer scheduler invocation. Its a1
   # is caller-supplied and is distinct from the entry's opaque payload+20.
   assert invoke(0x49744,(entry,0xDEADCAFE))==0
   allowed=key in keys and mode not in (6,7)
   assert len(summons)==int(allowed)
   if allowed:
    args,word_at_request=summons[0]
    index=keys.index(key)
    assert args==(p,BASE+p*0xFAC+0x120+4*index,1,6092<<16)
    assert word_at_request==descriptor(key,6312 if mode==5 and key==258 else 6092)
   assert bytes(u.mem_read(entry,24))==before
  count+=1
# Native key-only lookup does not verify printed-ID on a matching key (mode5).
# This artificial state is not evidence that key reuse occurs in an actual duel.
# Missing original row finishes0 without invoking a constructor; no fallbacks.
reset();hand(0,[258]) # original lookup has no card0 row
u.mem_write(0x201000,struct.pack('<HHHH',0,(2<<12)|(25<<6)|(16<<1),258<<6,0)+b'\0'*16)
assert invoke(0x49744,(0x201000,0))==0 and not summons
# Filtered promotion selects at most ONE matching card per call, then compacts.
# DBB0C classification is controlled, not inferred from card type/name.
filter_cases=0
for cards in ([6092,6312,6092],[6312,6092,6312],[6312,6312],[6092,6092]):
 reset();capacity=1;permission=1;blocked=0;cost=0
 records=[]
 for i,cid in enumerate(cards):
  assert invoke(0x49E40,(0x32500000|cid,258+i,0xA0000000+i))==1
  records.append(bytes(u.mem_read(0x10C9E0+24*i,24)))
 matches=[i for i,cid in enumerate(cards) if cid==6092]
 selected=matches[0] if matches else None
 assert invoke(0x4DF78,())==1
 assert [a[0] for pc,a in calls if pc==0xDBB0C]==list(cards[:selected+1] if selected is not None else cards)
 assert word(0x10CE60)==int(selected is not None)
 expected_pending=[r for i,r in enumerate(records) if i!=selected]
 assert word(0x10CE70)==len(expected_pending)
 assert bytes(u.mem_read(0x10C9E0,24*len(expected_pending)))==b''.join(expected_pending)
 if selected is not None:assert bytes(u.mem_read(0x10CCE0,24))==records[selected]
 assert word(0x10CF78)==int(selected is not None) and word(0x10CF7C)==0
 filter_cases+=1
print(f'PASS original queue->promotion->registry dispatch->Watapon Hand lookup: {count} two-copy scenarios,physical reindex/missing/replaced/gate cases,payload separation,ID-mismatch key-only counterexample;{filter_cases} one-at-a-time filtered promotions; native gates/constructor/copy/filter predicate controlled,no scheduler/game proof')
