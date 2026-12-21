#!/usr/bin/env python3
"""Original C9D80/C7A50/batch, optionally real C77F4 admission.

C7B2C preparation and C9564 final route are controlled boundaries, not complete
movement/replacement execution. Native batch bodies and original argument/order
computations execute unchanged. CPU24Kc supports shared standard EXT only.
"""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import (UC_CPU_MIPS32_24KC,UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,
 UC_MIPS_REG_A3,UC_MIPS_REG_T0,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC,UC_MIPS_REG_V0)
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_MIPS32_24KC);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n])
REAL='--native-admission' in sys.argv
CTX,STOP=0x201000,0x203000
POSITIONS=((0,0),(0,4),(0,5),(0,10),(1,0),(1,5),(1,10))
MASK=sum(1<<(16*p+z) for p,z in POSITIONS)
PROTECTED=(1<<0)|(1<<21)
prepares,routes,queries,events=[],[],[],[]
deny=False;destroy_allowed=True;banish_allowed=True;convert_property=False;admitted=0;route_marks=0;mark=True

def word(a,v):u.mem_write(a,struct.pack('<I',v&0xffffffff))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def field(p,z):return 0x10E4EC+p*0xFAC+20*z
def bit(p,z):return 1<<(16*p+z)
def hook(uc,pc,size,data):
 args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_T0))
 if pc==0xC77F4 and not REAL:
  value=int(bool(admitted&bit(args[1],args[2])))
 elif pc in (0xE7FD8,0xE8290,0xE858C,0xFC0F0):
  queries.append((pc,args))
  if pc==0xE7FD8:value=int(deny)
  elif pc==0xE8290:value=int(destroy_allowed)
  elif pc==0xE858C:value=int(banish_allowed)
  else:value=23 if args[0] in (4696,6312) else 0
 elif pc==0xC7B2C:
  prepares.append(args)
  if mark:word(0x110448,read(0x110448)|bit(args[0],args[1]))
  value=0
 elif pc in (0xD9CB8,0xDADC0):
  expected=6181 if pc==0xD9CB8 else 5395
  assert args[2]==expected
  queries.append((pc,args))
  if pc==0xDADC0 and REAL:return
  value=int(bool(PROTECTED&bit(args[0],args[1])))
 elif pc in (0x66700,0xD8700):
  events.append(pc);value=0xABCD1111 if pc==0xD8700 else 0
 elif pc==0xFC1C8:value=int(convert_property)
 elif pc==0xC9564:
  routes.append(args)
  assert not (read(0x110448)&bit(args[0],args[1]))
  if route_marks&bit(args[0],args[1]):word(0x110448,read(0x110448)|bit(args[0],args[1]))
  value=1
 elif not (0xC9D80<=pc<0xCA0C0 or 0xC7A50<=pc<0xC7B2C or
           (REAL and (0xC77F4<=pc<0xC7A50 or 0xDADC0<=pc<0xDAE10 or 0xDAAC8<=pc<0xDAB1C)) or 0xC08C4<=pc<0xC0974 or 0xC0A10<=pc<0xC0A94):
  raise AssertionError(f'Unexpected original branch{pc:#x}')
 else:return
 uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
u.hook_add(UC_HOOK_CODE,hook)
def call(entry,args):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_T0),args):u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,STOP)
 u.emu_start(entry,STOP,count=20000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
 return u.reg_read(UC_MIPS_REG_V0)
def reset(controller=0,flip=0,active=0,source=4348,old=(1<<3)|(1<<4)):
 global deny,destroy_allowed,banish_allowed,convert_property,mark
 deny=False;destroy_allowed=banish_allowed=True;convert_property=False;mark=True
 prepares.clear();routes.clear();queries.clear();events.clear()
 raw=bytearray(24);struct.pack_into('<H',raw,0,source);raw[2]=controller;raw[3]=flip<<6
 u.mem_write(CTX,bytes(raw));u.mem_write(0x10E4EC,b'\0'*0x1F58)
 for p,z in POSITIONS:u.mem_write(field(p,z)+0x30,struct.pack('<H',6312))
 # Original low-class5395 witness for the second special guard.
 u.mem_write(0x110C60,struct.pack('<HBBHH',5395,1,0,0,0))
 u.mem_write(field(1,5)+0x3A,struct.pack('<H',1))
 word(0x110448,old);word(0x111C60,active);word(0x111C7C,0)
 word(0x10CFB4,0);word(0x10CFA8,0);word(0x10CFB0,3);word(0x10D064,1)

cases=0
for controller in (0,1):
 for flip in (0,1):
  for active in (0,1):
   for dest in (11,13,14,15):
    for flags in (0,2,0x1000):
     for converted in (False,True):
      reset(controller,flip,active);convert_property=converted
      old=read(0x110448);admitted=MASK&~old
      protected=PROTECTED if flags&2 else 0
      route_marks=admitted&~protected
      result=call(0xC9D80,(CTX,0xffffffff,dest,flags))
      expected=[(p,z) for p in (active,1-active) for z in range(11) if admitted&bit(p,z)]
      assert [(r[0],r[1]) for r in prepares]==expected
      assert [(r[0],r[1]) for r in routes]==expected
      for r in prepares:assert r[2:]==(flags,4348,r[0]^controller)
      for r in routes:
       target_dest=12 if converted and dest in (11,13) else dest
       assert r[2:]==(target_dest,flags+0x10000+(r[0]^(controller^flip)),4348)
      assert result==route_marks and read(0x110448)==old|route_marks
      assert read(0x10CFA8)==0 and read(0x10CFB0)==0 and read(0x10D064)==0
      assert events==[0x66700,0xD8700] and read(0x11044C)==0xABCD1111
      cases+=1
# Zero source ID changes which record guard is queried under flag2.
for active in (0,1):
 for flags in (0,2):
  reset(active=active,source=0,old=0);admitted=MASK
  route_marks=MASK&~((1<<0) if flags&2 else 0)
  assert call(0xC9D80,(CTX,MASK,14,flags))==route_marks
  assert not [q for q in queries if q[0]==0xDADC0]
  assert all(r[4]==0 for r in routes)

# Prepared mask is not itself an applied result; no tracker marks => no routing.
reset(old=0);admitted=MASK;route_marks=MASK;mark=False
assert call(0xC9D80,(CTX,MASK,14,0))==0 and prepares and not routes and not events
assert read(0x10CFB0)==3 # batch was not entered
# Existing native tracker can enter/reset a batch even with no admitted targets.
reset(old=1<<3);admitted=0;route_marks=0;mark=False
if REAL:deny=True
assert call(0xC9D80,(CTX,MASK,14,0))==0 and not prepares and not routes
assert events==[0x66700,0xD8700] and read(0x10CFB0)==0 and read(0x110448)==1<<3

if REAL:
 # Actual admission: empty/preexisting/generic block/destruction and banish gates.
 for blocker in ('deny','destroy','banish'):
  reset(old=0);route_marks=0
  deny=blocker=='deny';destroy_allowed=blocker!='destroy';banish_allowed=blocker!='banish'
  flags=2 if blocker=='destroy' else 0;dest=15 if blocker=='banish' else 14
  assert call(0xC9D80,(CTX,MASK,dest,flags))==0 and not prepares and not routes
 # Context bit4 restricts opposing Spell/Trap in destruction admission;4696 bit2 exception.
 for cid,position,status,expect in ((6312,5,0,False),(4696,5,0,False),(4696,5,4,True),(6312,0,0,True)):
  reset(old=0);u.mem_write(CTX+4,b'\x10')
  u.mem_write(field(1,position)+0x30,struct.pack('<H',cid));word(field(1,position)+0x40,status)
  got=call(0xC77F4,(CTX,1,position,14,1));assert got==int(expect)
 # Class6/wrong-key records do not satisfy actual DADC0/DAAC8 guard5395.
 for key,cls in ((5395,6),(5396,1)):
  reset(old=0);u.mem_write(0x110C60,struct.pack('<HBBHH',key,cls,0,0,0))
  route_marks=MASK&~1
  assert call(0xC9D80,(CTX,MASK,14,2))==route_marks
 print('PASS actual DADC0/DAAC8 guard5395:low-class witness,high-class/wrong-key negatives,source-ID0 skip')
 print('PASS actual C77F4 admission:occupied/preexisting filtering,all11-position bounds,generic/destruction/banish negatives,context-bit4 opposing type23 and4696/statusbit2 exception; lower legality/DB imports controlled')
print(f'PASS original C9D80/C7A50/native batch:{cases} context/order/destination/flags cases,source-bit6 distinction,11/13->12 conversion branch,XOR tracker result,preparation-without-mark counterexample; C7B2C/C9564/legality boundaries controlled,no movement/replacement/RNG/game proof')
