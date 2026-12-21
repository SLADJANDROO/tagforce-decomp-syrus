#!/usr/bin/env python3
"""Original recruit callback slices + real phase120/100 entries; imports controlled."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.mips_const import UC_CPU_MIPS32_24KC,UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_T0,UC_MIPS_REG_V0,UC_MIPS_REG_PC,UC_MIPS_REG_SP,UC_MIPS_REG_RA,UC_MIPS_REG_S0,UC_MIPS_REG_S1
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
sh=struct.unpack_from('<I',b,32)[0];sections=[struct.unpack_from('<10I',b,sh+40*i) for i in range(struct.unpack_from('<H',b,48)[0])]
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.ctl_set_cpu_model(UC_CPU_MIPS32_24KC)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
for s in sections:
 if s[2]&2 and s[1]!=8:u.mem_write(s[3],b[s[4]:s[4]+s[5]])
assert struct.unpack('<9I',u.mem_read(0x109E6C,36))[0]==0x82784
ENTRY,CTX,STOP=0x201000,0x201100,0x203000
calls=[];ctor_result=0;enum_case=0;enum_player=0
def hook(uc,pc,size,data):
 if pc in (0xFC150,0xFC130,0xFC0F8,0xD85B8,0xDAF0C,0xB88B4,0x47334,0x219D8,0xCD700):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_T0))
  calls.append((pc,args))
  if pc==0xFC150:value=int(args[0]==6312 and enum_case!=1)
  elif pc==0xFC130:value=1501 if enum_case==2 else 1500
  elif pc==0xFC0F8:value=2 if args[0]==6312 and enum_case==3 else 1
  elif pc==0xD85B8:
   assert args[:3]==(enum_player,6312,1);value=int(enum_case!=4)
  elif pc==0xDAF0C:
   assert args[:4]==(enum_player,11,4769,18);value=int(enum_case==5)
  elif pc==0xB88B4:
   assert args[:3]==(enum_player,13,0);value=0
  else:value=ENTRY if pc==0x47334 else ctor_result if pc==0x219D8 else 0xA5A5
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0x82460<=pc<0x827AC or 0xC05F8<=pc<0xC0628 or 0xAE25C<=pc<0xAE394):raise AssertionError(hex(pc))
def write(uc,access,address,size,value,data):assert 0x200000<=address<0x210000,hex(address)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
def full(phase,p,bit6,suppressed=False):
 u.mem_write(0x10CF88,struct.pack('<I',phase));u.mem_write(CTX,struct.pack('<HHH',4348,p|(bit6<<14),4 if suppressed else 0)+b'\0'*18)
 u.reg_write(UC_MIPS_REG_A0,CTX);u.reg_write(UC_MIPS_REG_A1,0);u.reg_write(UC_MIPS_REG_RA,STOP);u.reg_write(UC_MIPS_REG_SP,0x208000)
 calls.clear();u.emu_start(0x82460,STOP,count=150)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
 return u.reg_read(UC_MIPS_REG_V0),list(calls)
count=0
for p in (0,1):
 for bit6 in (0,1):
  route=p^bit6
  for key in (0,511):
   for facedown in (0,1):
    for ctor_result in (0,0xFFFFFFFF):
     u.mem_write(ENTRY,struct.pack('<I',6312|((key&1)<<13)|((key>>1)<<22)))
     u.mem_write(0x208004,struct.pack('<III',0x5555,0x6666,STOP))
     u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_S1,route)
     calls.clear();u.emu_start(0x8271C if facedown else 0x82744,STOP,count=100)
     assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208010
     assert u.reg_read(UC_MIPS_REG_V0)==120 and u.reg_read(UC_MIPS_REG_S0)==0x5555 and u.reg_read(UC_MIPS_REG_S1)==0x6666
     assert [pc for pc,_ in calls]==[0x47334,0x219D8]
     assert calls[1][1]==(route,ENTRY,0 if facedown else 1,1 if facedown else 0,0)
     u.mem_write(0x111C58,struct.pack('<I',0x12345678))
     result,events=full(120,p,bit6);assert result==100
     assert [(pc,args[:4]) for pc,args in events]==[(0xCD700,(0x54|(route<<15),0x5678,0x1234,0))]
     result,events=full(100,p,bit6);assert result==0 and not events
     count+=1
  result,events=full(120,p,bit6,True);assert result==0 and not events
  result,events=full(121,p,bit6);assert result==0 and not events
# Same native card ties main resolver to an actual Deck candidate enumerator.
assert struct.unpack_from('<2I',b,0x107B14)==(4915,0x82460)
assert struct.unpack('<2I',u.mem_read(0x10B0F0,8))==(4915,0xAE25C)
for enum_player in (0,1):
 for enum_case in range(6):
  base=0x10E4EC+enum_player*0xFAC
  u.mem_write(base+16,struct.pack('<I',2))
  u.mem_write(base+0x3A0,struct.pack('<II',6312|((18>>1)<<22),4348|(1<<13)|((31>>1)<<22)))
  u.reg_write(UC_MIPS_REG_A0,enum_player);u.reg_write(UC_MIPS_REG_A1,4915)
  u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,STOP)
  calls.clear();u.emu_start(0xAE25C,STOP,count=350)
  assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
  assert sum(pc==0xB88B4 for pc,_ in calls)==int(enum_case==0)
print(f'PASS original recruit:{count} request/shuffle/completion chains plus12 actual Deck-enumerator cases,registry pair,Monster/ATK/attribute/gate/exclusion-query negatives,mode1 vs new standard0;imports controlled,no movement/queue-drain proof')
