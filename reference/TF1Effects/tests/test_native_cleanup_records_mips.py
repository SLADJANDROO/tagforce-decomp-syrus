#!/usr/bin/env python3
"""Original C16C8/search/action37/walkers; optional actual global unlink scan.

DB/free-list allocation and native action queue are not executed. F7644 zeroing
and F7588 signal are controlled imports; no record API or lifetime name inferred.
"""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import (UC_CPU_MIPS32_24KC,UC_MIPS_REG_A0,UC_MIPS_REG_A1,
 UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_V1,UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S3,UC_MIPS_REG_S5,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC,UC_MIPS_REG_V0)
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
a,o,n=text_section(blob);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_MIPS32_24KC);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,blob[o:o+n])
ACTUAL='--native-unlink' in sys.argv
STOP=0x203000;BASE=0x110C58;KEY=5658;commands,removed,signals=[],[],[]
requests=[];notifications=[];group_requests=[];request_result=0;gate_blocked=0;card_kind=0
assert struct.unpack_from('<I',blob,0x10A27C+4*0x37)[0]==0xCDC6C
assert struct.unpack_from('<I',blob,0xCDCCC)[0]==0x0C034598

def half(a,v):u.mem_write(a,struct.pack('<H',v))
def gethalf(a):return struct.unpack('<H',u.mem_read(a,2))[0]
def word(a,v):u.mem_write(a,struct.pack('<I',v))
def record(i):return BASE+8*i
def head(p,z):return 0x10E526+p*0xFAC+20*z
def hook(uc,pc,n,data):
 args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
 if pc==0xC9D80:
  requests.append((bytes(uc.mem_read(args[0],24)),args[1:]))
  uc.reg_write(UC_MIPS_REG_V0,request_result);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 if pc==0xD8AE0:
  removed.append(args[0])
  if ACTUAL:return
 elif pc==0xCD700:commands.append(args)
 elif pc==0xF7588:signals.append(args)
 elif pc==0xA9E94:notifications.append(args[:2])
 elif pc==0x49E40:group_requests.append(args[:3])
 elif pc==0xFC0F0:
  uc.reg_write(UC_MIPS_REG_V0,card_kind);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 elif pc==0xE0C90:
  uc.reg_write(UC_MIPS_REG_V0,gate_blocked);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
 elif pc in (0xC4E64,0xC4EBC):pass
 elif pc==0xF7644:
  assert ACTUAL and args[1]==8;uc.mem_write(args[0],b'\0'*8)
 elif not (0x3A6BC<=pc<0x3A760 or 0xC1B94<=pc<0xC1C10 or
           0xCA8C8<=pc<0xCA94C or 0xC16C8<=pc<0xC1744 or 0xDADC0<=pc<0xDAE10 or
           0xDAAC8<=pc<0xDAB1C or 0xD1660<=pc<0xD1794 or
           0xD8ED4<=pc<0xD9074 or 0xC04EC<=pc<0xC0504 or 0xC14B4<=pc<0xC14E4 or
           0xC3720<=pc<0xC3758 or 0xC3990<=pc<0xC39C0 or 0xC75AC<=pc<0xC75DC or 0xC1744<=pc<0xC17DC or
           0xDAF9C<=pc<0xDAFF0 or 0xDAB1C<=pc<0xDAB78 or 0x3CAF4<=pc<0x3CBAC or
           0xDB0F0<=pc<0xDB14C or 0xDAD48<=pc<0xDAD84 or 0xDAC5C<=pc<0xDACB4 or 0xC1884<=pc<0xC1B94 or 0xDA350<=pc<0xDA428 or 0xC15C4<=pc<0xC16C8 or 0xDA1DC<=pc<0xDA28C or (ACTUAL and 0xD8AE0<=pc<0xD8C38)):
  raise AssertionError(f'Unexpected execution{pc:#x}')
 else:return
 uc.reg_write(UC_MIPS_REG_V0,0);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
u.hook_add(UC_HOOK_CODE,hook)
def call(entry,args=(),stop=STOP):
 for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,STOP)
 u.emu_start(entry,stop,count=200000)
 assert u.reg_read(UC_MIPS_REG_PC)==stop and u.reg_read(UC_MIPS_REG_SP)==0x208000,(hex(entry),hex(u.reg_read(UC_MIPS_REG_PC)),hex(u.reg_read(UC_MIPS_REG_SP)))
 return u.reg_read(UC_MIPS_REG_V0)

def setup(nodes,player=0,position=0):
 commands.clear();removed.clear();signals.clear()
 u.mem_write(0x10E4EC,b'\0'*0x3800);u.mem_write(0x10C66E,b'\0'*24)
 for i,(key,cls) in enumerate(nodes,1):
  u.mem_write(record(i),struct.pack('<HBBHH',key,cls,0,123,i+1 if i<len(nodes) else 0))
 half(head(player,position),1 if nodes else 0)

def replay():
 assert len(commands)==1
 u.mem_write(0x10D0C0,struct.pack('<4H',*commands[0]));word(0x10D8CC,77)
 call(0xD1660)
 assert signals==[(36,0,0,0)] and struct.unpack('<I',u.mem_read(0x10D8CC,4))[0]==0

# Low witness enables producer; candidate classes0..15 show consumer boundary6.
for p in (0,1):
 for z in (0,10):
  for cls in range(16):
   setup([(KEY,1),(KEY,cls)],p,z)
   before=bytes(u.mem_read(record(1),16))
   call(0xC16C8,(p,z,KEY,1))
   assert commands==[(0x37|(p<<15),z|0x100,KEY,1)] and not removed
   assert bytes(u.mem_read(record(1),16))==before # producer only reads records
   replay();assert removed==([1,2] if cls<6 else [1]),(p,z,cls,removed,commands)
   if ACTUAL:
    assert gethalf(head(p,z))==(0 if cls<6 else 2)
    assert bytes(u.mem_read(record(1),8))==b'\0'*8
    assert bytes(u.mem_read(record(2),8))==(b'\0'*8 if cls<6 else before[8:])
# High-only match and low wrong-key do not pass producer's low-class key search.
for nodes in ([],[(KEY,6)],[(KEY+1,1),(KEY,15)]):
 setup(nodes);call(0xC16C8,(0,0,KEY,1));assert not commands and not removed
# Mixed list: remove all matching low classes, preserve high and wrong key.
nodes=[(KEY,1),(KEY,6),(KEY+1,7),(KEY,15),(KEY,5),(KEY,6)]
setup(nodes)
# Aliases scanned by native unlink: field, alternate battle row, physical map,
# another record's next link; unrelated aliases must survive.
half(head(1,11),1);half(0x10C66E,5);half(0x10C682,3)
half(0x11045A+4*511,5);half(record(8)+6,1)
half(0x11045A,1);half(record(0)+6,1);half(record(511)+6,1)
call(0xC16C8,(0,0,KEY,1));replay();assert removed==[1,5]
if ACTUAL:
 assert [gethalf(record(i)+6) for i in (2,3,4,8)]==[3,4,6,2]
 assert gethalf(head(1,11))==2 and gethalf(0x10C66E)==6 and gethalf(0x10C682)==3
 assert gethalf(0x11045A+4*511)==6 and gethalf(record(511)+6)==2
 assert gethalf(0x11045A)==1 and gethalf(record(0)+6)==1 # sentinel index0 is outside both scans
 assert all(bytes(u.mem_read(record(i),8))==b'\0'*8 for i in (1,5))
# Cached next index is read before unlink clears an adjacent selected node.
setup([(KEY,1),(KEY,0),(KEY,5),(KEY,6)])
call(0xC16C8,(0,0,KEY,1));replay();assert removed==[1,2,3]
if ACTUAL:assert gethalf(head(0,0))==4
# Low argument0 stops after first matching low record;1 continues.
setup([(KEY,1),(KEY,0),(KEY,5)])
call(0xC16C8,(0,0,KEY,0));replay();assert removed==[1]
print('PASS original C16C8/DADC0/DAAC8 +action37 walkers:64 class/side/position cases,high-only/wrong-key/empty negatives,mixed and adjacent lists,first/all; low<6 producer witness and consumer selection,high>=6 preserved')
if ACTUAL:print('PASS actual D8AE0 unlink:zero8,24 field-head slots,battle aliases,physical1..511 and record-next1..511 scans exercised; selected aliases relink to cached next,unrelated aliases retained; zero/signal/queue imports controlled,no allocator/game proof')

# Separate CA8C8 path: descriptor+mask adapter, NOT record-list removal.
for player in (0,1):
 for position in (0,4,10):
  mask=1<<(16*player+position)
  for cause in (0,1):
   for cid in (0,6831):
    for result in (0,mask,mask<<1):
     requests.clear();request_result=result
     returned=call(0xCA8C8,(player,position,cause,cid))
     expected=bytearray(24);struct.pack_into('<H',expected,0,cid);expected[2]=player^cause
     assert requests==[(bytes(expected),(mask,14,0))]
     assert returned==int(bool(result&mask))
print('PASS CA8C8:72 descriptor/mask cases,both sides,positions0/4/10,cause0/1,ID0/6831,returned subset; C9D80 controlled,no destination or record-removal semantics claimed')

# Source-bound removal uses the encoded source coordinates as the high-class key.
cases=0
for target_side in (0,1):
 for source_side in (0,1):
  source_slot,target_slot=5,4
  source=source_slot<<8|source_side
  for relation in (10,11):
   for state in ('all','first','wrong-source','empty-target'):
    key=source^1 if state=='wrong-source' else source
    setup([(source,1),(key,relation),(source^0x100,relation),(key,relation)],
          target_side,target_slot)
    if state!='empty-target':
     half(head(target_side,target_slot)-10,6092)
    if state=='first': mode=0
    else: mode=1
    call(0xC15C4,(target_side,target_slot,source,mode))
    if state in ('wrong-source','empty-target'):
     assert not commands and not removed
    else:
     assert commands==[(0x37|(target_side<<15),0xA00|target_slot,source,mode)]
     assert not removed
     replay()
     assert removed==([2] if state=='first' else [2,4])
     if ACTUAL:
      assert gethalf(head(target_side,target_slot))==1 and gethalf(record(1)+6)==3
      assert gethalf(record(3)+6)==(4 if state=='first' else 0)
      assert gethalf(record(1))==source and gethalf(record(3))==source^0x100
    cases+=1
print(f'PASS C15C4 source-bound CMD 0x37: {cases} relation, first/all and negative cases')

for replacement in (0,6093):
 setup([(0x501,10)],0,4)
 half(head(0,4)-10,6092)
 half(head(1,5)-10,6094)
 call(0xC164C,(1,5))
 assert commands==[(0x37,0xA04,0x501,1)]
 # Controlled source-slot update between native request and native consumer.
 half(head(1,5)-10,replacement)
 replay()
 assert removed==[1]
 if ACTUAL: assert gethalf(head(0,4))==0
print('PASS CMD 0x37 removes by coordinates with a vacant or reused source slot')

for source_side in (0,1):
 for source_slot in (5,9):
  for matched in (False,True):
   target_side,target_slot=source_side^1,4
   key=source_side|(source_slot<<8)
   setup([(key,10),(key,11),(key^1,10)],target_side,target_slot)
   half(head(target_side,target_slot)-10,6092)
   half(head(source_side,source_slot)-10,5113 if matched else 6093)
   assert call(0x3A6BC)==1
   assert not removed
   if matched:
    assert commands==[(0x37|(target_side<<15),0xA04,key,1)]
    half(head(source_side,source_slot)-10,0)
    replay()
    assert removed==[1,2]
    if ACTUAL: assert gethalf(head(target_side,target_slot))==3
   else:
    assert not commands and gethalf(head(target_side,target_slot))==1
print('PASS eight battle cleanup paths through native relation producer and consumer')

# Native retarget queues unlink before attach and copies the class of the old relation.
cases=0
for side in (0,1):
 for relation in (10,11):
  for existing in (False,True):
   source=(5<<8)|side
   old_target=(2<<8)|(side^1)
   new_target=(4<<8)|side
   setup([(source,relation)] if existing else [],side^1,2)
   half(head(side,5)-10,6092)
   half(head(side^1,2)-10,6093)
   half(head(side,4)-10,6094)
   notifications.clear()
   call(0xC1AD0,(source,new_target))
   expected_class=relation if existing else 10
   assert commands==(
       [(0x37|((side^1)<<15),0xA02,source,1)] if existing else []
   )+[(0x42|(side<<15),source,new_target,expected_class)]
   assert notifications==[(0x18,source|(new_target<<16))]
   if existing:
    commands.pop()
    replay()
    assert removed==[1]
    if ACTUAL: assert gethalf(head(side^1,2))==0
   cases+=1
print(f'PASS native retarget C1AD0: {cases} unlink/attach ordering and default-class cases')

# Direct game caller: exact class 2 at the internal slot 11, never a 10/11 relation.
cases=0
for side in (0,1):
 for record_type in (1,2,10,11):
  setup([(5346,record_type),(5346,10),(5347,2)],side,11)
  u.reg_write(UC_MIPS_REG_S0,side)
  call(0x3CB8C,stop=0x3CBA4)
  if record_type!=2:
   assert not commands and not removed
  else:
   assert commands==[(0x37|(side<<15),0x20B,5346,0x101)]
   replay()
   assert removed==[1]
   if ACTUAL: assert gethalf(head(side,11))==2
  cases+=1
# A high-class match is insufficient even when explicitly requested.
for record_type in (10,11):
 setup([(5346,record_type)])
 call(0xC1744,(0,0,5346,record_type))
 assert not commands
print(f'PASS native exact-class CMD 0x37: {cases} real-caller states and two rejected high classes')

# Run the countdown gate itself. Only the opponent rule query and queue insertion are controlled.
cases=0
for side in (0,1):
 for serial,marks,gate_blocked in ((258,1,0),(511,3,0),(0,1,0),(258,0,0),(258,1,1)):
  setup([(5346,1)]+[(5346,2)]*marks,side,11)
  half(record(1)+4,serial)
  group_requests.clear()
  u.reg_write(UC_MIPS_REG_S0,side)
  admitted=bool(serial and marks and not gate_blocked)
  call(0x3CAF4,stop=0x3CBA4 if admitted else 0x3CBAC)
  assert group_requests==([(0x0A5014E2|(side<<31),serial,marks)] if admitted else [])
  assert commands==([(0x37|(side<<15),0x20B,5346,0x101)] if admitted else [])
  cases+=1
print(f'PASS Super Ringiovanimento native gate: {cases} serial/count/opponent-rule scenarios')

# Exercise the exact three marker-producing branches, with the classification query controlled.
cases=0
for side in (0,1):
 for route in (0xC3720,0xC3990,0xC75AC):
  for accepted,mode in ((0,0),(1,0),(1,2)):
   setup([])
   card_kind=accepted
   descriptor=0x201400
   half(descriptor,6092)
   u.reg_write(UC_MIPS_REG_S0,descriptor)
   u.reg_write(UC_MIPS_REG_S1,side)
   u.reg_write(UC_MIPS_REG_S3,mode)
   u.reg_write(UC_MIPS_REG_S5,side)
   u.reg_write(UC_MIPS_REG_V1,1 if mode==0 else 2)
   word(0x208000+204,0x1000 if accepted else 0)
   stop={0xC3720:0xC3758,0xC3990:(0xC39BC if accepted else 0xC39C0),0xC75AC:0xC75DC}[route]
   call(route,stop=stop)
   expected=accepted and (mode!=2 or route==0xC3990)
   assert commands==([(0x36|(side<<15),0x20B,5346,0)] if expected else [])
   cases+=1
print(f'PASS Super Ringiovanimento native class-2 producers: {cases} branch contrasts')
