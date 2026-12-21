#!/usr/bin/env python3
"""Original constructor219D8, explicit native-rule override and negative slot."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.mips_const import UC_CPU_MIPS32_24KC,UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_T0,UC_MIPS_REG_V0,UC_MIPS_REG_PC,UC_MIPS_REG_SP,UC_MIPS_REG_RA,UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2,UC_MIPS_REG_S3,UC_MIPS_REG_S4,UC_MIPS_REG_S5
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.ctl_set_cpu_model(UC_CPU_MIPS32_24KC)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n]);calls=[]
ENTRY,STOP=0x201000,0x203000
p=zone=key=slot=forced=0
saved=(UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2,UC_MIPS_REG_S3,UC_MIPS_REG_S4,UC_MIPS_REG_S5)
def hook(uc,pc,size,data):
 if pc in (0x47334,0xE2D00,0xE0F04,0xDEA14,0x213DC):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
  calls.append((pc,args))
  if pc==0x47334:value=ENTRY
  elif pc==0xE2D00:assert args[0]==p;value=slot
  elif pc==0xE0F04:assert args[0]==4957;value=forced
  elif pc==0xDEA14:assert args[0]==key;value=p|(zone<<8)|(1<<16)
  else:value=0x12345678
  uc.reg_write(UC_MIPS_REG_V0,value&0xffffffff);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0x219D8<=pc<0x21BF0 or 0x7C168<=pc<0x7C19C):raise AssertionError(hex(pc))
def write(uc,access,address,size,value,data):
 assert 0x200000<=address<0x210000 or 0x10D0A4<=address and address+size<=0x10D0BC,hex(address)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
def word(va):return struct.unpack('<I',u.mem_read(va,4))[0]
count=0
for p in (0,1):
 for zone in (11,14,13,15):
  for slot in (-1,0,4):
   for forced in (0,1):
    for key in (0,18,511):
     for cid in (6312,4348):
      u.mem_write(ENTRY,struct.pack('<I',cid|((key&1)<<13)|((key>>1)<<22)))
      u.mem_write(0x10D0A4,b'\0'*24)
      for r,v in ((UC_MIPS_REG_A0,p),(UC_MIPS_REG_A1,ENTRY),(UC_MIPS_REG_A2,1),(UC_MIPS_REG_A3,0),(UC_MIPS_REG_T0,0xDEAD),(UC_MIPS_REG_SP,0x208000),(UC_MIPS_REG_RA,STOP)):u.reg_write(r,v)
      for i,r in enumerate(saved):u.reg_write(r,0x5500+i)
      calls.clear();u.emu_start(0x21BE4,STOP,count=300)
      assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000
      assert [u.reg_read(r) for r in saved]==[0x5500+i for i in range(6)]
      if slot<0:
       assert [pc for pc,_ in calls]==[0xE2D00] and bytes(u.mem_read(0x10D0A4,24))==b'\0'*24
       assert u.reg_read(UC_MIPS_REG_V0)==0xffffffff
      else:
       assert [pc for pc,_ in calls]==[0xE2D00,0xE0F04,0xDEA14,0x213DC]
       assert word(0x10D0A4)&255==p|(slot<<1)|(1<<5)|(2<<6)
       assert (word(0x10D0A4)>>8)&8191==cid
       assert (word(0x10D0A6)>>7)&511==key
       assert word(0x10D0A8)==4|(0x20 if zone==14 else 0)
       assert bytes(u.mem_read(0x10D0BB,1))[0]&7==3
      count+=1
# Native face-up/zero-flags caller and forced native position policy.
for off,w in {0x7C178:0x24060001,0x7C180:0x0C0086F9,0x7C184:0x00003821,0x7AB40:0x00C03821,0x21BE4:0x00E04021,0x21BE8:0x08008676,0x21BEC:0x24070002}.items():assert struct.unpack_from('<I',b,o+off-a)[0]==w
# Original caller path slice, with its existing stack frame supplied explicitly.
for p in (0,1):
 zone=14;key=18;slot=0;forced=0
 u.mem_write(ENTRY,struct.pack('<I',6312|((key&1)<<13)|((key>>1)<<22)))
 u.mem_write(0x201100,struct.pack('<HH',4348,p)+b'\0'*20)
 u.mem_write(0x208008,struct.pack('<II',0x5555,STOP))
 u.mem_write(0x10D0A4,b'\0'*24)
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_S0,0x201100)
 calls.clear();u.emu_start(0x7C168,STOP,count=350)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208010
 assert u.reg_read(UC_MIPS_REG_S0)==0x5555 and u.reg_read(UC_MIPS_REG_V0)==0
 assert [pc for pc,_ in calls]==[0x47334,0xE2D00,0xE0F04,0xDEA14,0x213DC]
 assert word(0x10D0A4)&255==p|(1<<5)|(2<<6)
print(f'PASS original21BE4+219D8:{count} constructor cases plus2 native caller slices,face1/policy2/flags0,negative slot,identity/GY flags,saved registers,caller return0;frame/imports/213DC controlled,no game arrival proof')
