#!/usr/bin/env python3
"""Original C3E40 recovery decisions; imports/command helpers explicitly mocked."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_V0,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_SP
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
anchors={0xC3E88:0x0C037C05,0xC3E90:0x0442003B,0xC3ECC:0x0C03F072,
0xC3ED8:0x2402000B,0xC3EDC:0x2402000C,0xC3F04:0x3625001E,
0xC3F34:0x0C0335C0,0xC3F74:0x0C030141,0x9676C:0x0C030F90,
0xB88C0:0x2407000F,0xB8A40:0xC4A00000,0xB8A54:0xE4600000,0xDEB74:0x34420F00}
for a,w in anchors.items():assert struct.unpack_from('<I',blob,offset+a-address)[0]==w
# Original Primal Seed callback is the single direct caller of this recovery leaf.
assert any(struct.unpack_from('<II',blob,i)==(5846,0x96700) for i in range(0xFE214,0x10C0D8,4))
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size]);calls=[];player=controller=serial=alternate=0;present=True
regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
def hook(uc,pc,n,data):
 if pc in (0xDF014,0xFC1C8,0xCD700,0xC0504):
  args=tuple(uc.reg_read(r) for r in regs)
  if pc==0xDF014:assert args[:2]==(player,serial);value=0 if present else 0xFFFFFFFF
  elif pc==0xFC1C8:assert args[0]==6312;value=alternate
  else:calls.append((pc,args));value=1
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xC3E40<=pc<0xC3FA0:raise AssertionError(f'Unexpected branch {pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
def run(flag):
 u.mem_write(0x209002,bytes([controller]))
 raw=6312|((serial&1)<<13)|((serial>>1)<<22)|flag
 u.mem_write(0x209100,struct.pack('<I',raw))
 u.mem_write(0x10E4EC+player*0xFAC+12,struct.pack('<I',3))
 for r,v in ((UC_MIPS_REG_A0,0x209000),(UC_MIPS_REG_A1,player),(UC_MIPS_REG_A2,0x209100),
             (UC_MIPS_REG_SP,0x208000),(UC_MIPS_REG_RA,0x300000)):u.reg_write(r,v)
 calls.clear();u.emu_start(0xC3E40,0x300000,count=500)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
count=0
for player in (0,1):
 for controller in (0,1):
  for alternate in (0,1):
   for serial in range(512):
    for flag in (0,0x80000000): # uninterpreted high descriptor bit, not a face-down label
     run(flag)
     assert u.reg_read(UC_MIPS_REG_V0)==1
     assert calls[0]==(0xCD700,(63,(serial<<6)|player|30,player|(24 if alternate else 22)|(3<<6),player^controller))
     assert [a for a,_ in calls]==([0xCD700] if alternate else [0xCD700,0xC0504])
     if not alternate:assert calls[1][1][:2]==(controller,serial)
     count+=1
 present=False;run(0);assert not calls and u.reg_read(UC_MIPS_REG_V0)==0;present=True;count+=1
print(f'PASS original Banished recovery MIPS:{count} calls;512 physical keys,source/owner separation,rejection,alternate destination,uninterpreted high-bit independence; imports/commands mocked')
