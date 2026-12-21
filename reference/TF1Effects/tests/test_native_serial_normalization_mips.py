#!/usr/bin/env python3
"""Original zero/one serial fallback and queue insertion; identity table controlled."""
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
calls=[];snapshots=[];insertions=[];normalizations=[];capacity=1;permission=1;blocked=0;cost=0
ROW=0x1082F4
assert struct.unpack('<6I',u.mem_read(ROW,24))==(6092,0x9A8BC,0,0x678B8,0x5C4D8,0xA8C30)
def hook(uc,pc,size,data):
 regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
 endpoints=(0x64C28,0x5B564,0xFC150,0xE2BB0,0xD8574,0xF7644,0xF7650)
 if pc in endpoints:
  args=tuple(uc.reg_read(r) for r in regs);calls.append((pc,args))
  if pc==0x64C28:value=blocked
  elif pc==0x5B564:value=cost
  elif pc==0xFC150:value=1
  elif pc==0xE2BB0:value=capacity
  elif pc==0xD8574:value=permission
  elif pc==0xF7650:
   assert args[2]==24
   uc.mem_write(args[0],bytes(uc.mem_read(args[1],24)));value=args[0]
  elif pc==0xF7644:
   assert args[1]==24
   uc.mem_write(args[0],b'\0'*args[1]);value=args[0]
  else:value=0
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 if pc==0x48D74:snapshots.append(bytes(uc.mem_read(uc.reg_read(UC_MIPS_REG_A0),24)))
 if pc==0xDEDA4:normalizations.append(tuple(uc.reg_read(r) for r in regs[:2]))
 if pc==0x49BB0:insertions.append(tuple(uc.reg_read(r) for r in regs))
 if not any(lo<=pc<hi for lo,hi in ((0x65AE0,0x65BF0),(0x654B0,0x65804),(0x49520,0x49644),(0x678B8,0x67910),(0x6779C,0x677A4),(0x48D74,0x48E78),(0x49BB0,0x49ECC),(0xDEDA4,0xDEE08),(0x4DE54,0x4DF78))):raise AssertionError(hex(pc))
def write(uc,access,addr,size,value,data):
 assert 0x200000<=addr<0x210000 or 0x10C9E0<=addr<0x10CE60 or addr in (0x10CE6C,0x10CFA0,0x10CF94,0x111CB4,0x111CEC,0x10CE70,0x10CE60,0x10CF78,0x10CF7C),hex(addr)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
u.reg_write(UC_MIPS_REG_CP0_STATUS,u.reg_read(UC_MIPS_REG_CP0_STATUS)|(1<<29))
def invoke(pc,args):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 saved=((UC_MIPS_REG_S0,0x1234),(UC_MIPS_REG_S1,0x5678),(UC_MIPS_REG_S2,0x9ABC),(UC_MIPS_REG_S3,0xDEF0),(UC_MIPS_REG_S4,0x9876),(UC_MIPS_REG_S5,0x2468))
 for r,v in saved:u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
 calls.clear();snapshots.clear();insertions.clear();normalizations.clear();u.emu_start(pc,STOP,count=40000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
 assert all(u.reg_read(r)==v for r,v in saved)
 return u.reg_read(UC_MIPS_REG_V0)
def reset():
 for p in (0,1):
  put(0x10E4EC+p*0xFAC,8000);put(0x10C088+p*4,0)
 put(0x10CE6C,0xABCDEF01);put(0x10CF94,0);put(0x111CB4,0)
 put(0x111C7C,0);put(0x10CE70,0);put(0x10CE60,0)
 u.mem_write(0x10C9E0,b'\xA5'*0x300)

TABLE=0x110458
CID=6092
def populate(keys):
 u.mem_write(TABLE,b'\0'*(512*4))
 for k in keys:
  assert 0<=k<512
  put(TABLE+4*k,CID|0xE000) # native lookup masks stored low13 bits

def reference(p,keys):
 for side in (p,p^1):
  candidates=[k for k in keys if k&1==side]
  if candidates:return min(candidates)
 return 0
# Exhaust every possible table index for both preferred sides; no identity
# function is replaced or patched. Side preference precedes global index order.
search_cases=0
for p in (0,1):
 for key in range(512):
  populate([key]);assert invoke(0xDEDA4,(p,CID))==key
  search_cases+=1
sets=[[],[0],[1],[2],[3],[510],[511],[258,511],[2,258],[510,3],[0,511],[0,1,258,511]]
queue_cases=0
for p in (0,1):
 for flip in (0,1):
  for keys in sets:
   expected=reference(p,keys)
   for supplied in (0,1):
    reset();populate(keys)
    result=invoke(0x49E40,(0x325017CC|(p<<31)|(flip<<24),supplied,0xCAFEBABE))
    assert result==1 and word(0x10CE70)==1
    assert (word(0x10C9E4)>>6)&511==expected
    assert word(0x10C9F4)==0xCAFEBABE
    assert normalizations==[(p,CID)]*(2 if expected<2 else 1)
    assert insertions[0][2]==expected
    assert len(snapshots)==1 and bytes(u.mem_read(0x10C9E0,24))==snapshots[0]
    queue_cases+=1
# Explicit serial>=2 bypasses ID-based derivation, even if the controlled
# identity table contains no matching ID. No liveness validation invented.
for p in (0,1):
 reset();populate([])
 assert invoke(0x49E40,(0x325017CC|(p<<31),511,0x12345678))==1
 assert not normalizations and (word(0x10C9E4)>>6)&511==511
# Derived key may point at a different same-ID copy than the caller intended.
for p in (0,1):
 reset();populate([2,258])
 assert invoke(0x49E40,(0x325017CC|(p<<31),1,0xDEADBEEF))==1
 assert (word(0x10C9E4)>>6)&511==2
 assert invoke(0x49E40,(0x325017CC|(p<<31),258,0x11223344))==1
 assert (word(0x10C9E0+24+4)>>6)&511==258
# Mask applies to stored card field, not caller's supplied comparison ID.
for p in (0,1):
 populate([258,511]);assert invoke(0xDEDA4,(p,CID|0x2000))==0
# Wrapper fallback tests low16>>1, while stored key separately masks9 bits.
# Out-of-domain serials are native behavior, not a public custom contract.
boundary_cases=0
for p in (0,1):
 for supplied in (0x10000,0x10001,0x10002,512,513,0xFFFF,0xFFFFFFFF):
  reset();populate([258,511])
  derived=(supplied&0xFFFF)<2
  expected=reference(p,[258,511]) if derived else supplied&511
  assert invoke(0x49E40,(0x325017CC|(p<<31),supplied,0x12345678))==1
  assert (word(0x10C9E4)>>6)&511==expected
  assert len(normalizations)==int(derived)
  boundary_cases+=1
print(f'PASS original DEDA4 normalization: {search_cases} full-index/side searches,{queue_cases} serial0/1 queue cases;duplicate preference,no-match0 and second derivation,explicit-key bypass,payload isolation,{boundary_cases} low16/9-bit boundary cases; identity table/gates/memclear controlled,no game proof')

# Real pending promotion preserves full contexts; at16 it intentionally retains
# the last copied pending index. Verify native behavior without "repairing" it.
for n in (0,1,2,15,16,17,32):
 reset();capacity=1;permission=1;blocked=0;cost=0
 before=[]
 for i in range(n):
  assert invoke(0x49E40,(0x325017CC|((i&1)<<31),i+2,0xA0000000+i))==1
  before.append(bytes(u.mem_read(0x10C9E0+24*i,24)))
 put(0x10CF78,0xDEAD);put(0x10CF7C,0xBEEF)
 assert invoke(0x4DE54,())==1
 copied=min(n,16);consumed=n if n<16 else 15
 assert word(0x10CE60)==copied and word(0x10CE70)==n-consumed
 assert bytes(u.mem_read(0x10CCE0,24*copied))==b''.join(before[:copied])
 assert bytes(u.mem_read(0x10C9E0,24*(n-consumed)))==b''.join(before[consumed:])
 assert word(0x10CF78)==int(copied>0) and word(0x10CF7C)==0
print('PASS original4DE54 promotion:7 boundary scenarios0/1/2/15/16/17/32,actual constructed entries,full key/payload copy,native16-bound last-entry retention;memcopy controlled,no scheduler/game proof')
