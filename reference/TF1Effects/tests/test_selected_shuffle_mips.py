#!/usr/bin/env python3
"""Original Hand/GY return encodings; every external call is an explicit mock."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_V0,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
anchors={0xC3084:0x0C035D87,0xC3088:0x2405000B,0xC30C8:0x7CE207C0,
0xC30CC:0x38630001,0xC30E4:0x0C0335C0,0xC30EC:0x24040024,
0xC30F0:0x0C02A7A5,0xC3128:0x0C037BE8,0xC3130:0x04420020,
0xC314C:0x0C03F072,0xC3158:0x2406000D,0xC315C:0x2406000C,
0xC319C:0x0C0335C0,0xC31A4:0x24040024,0xC31A8:0x0C02A7A5}
anchors.update({0x7B724:0x24060001,0x7B730:0x0C030C43,0x7B734:0x00022DC2})
assert struct.unpack_from('<6I',blob,0x10794C)==(4310,0x7B714,0,0x67C78,0x5C790,0)
for a,w in anchors.items():assert struct.unpack_from('<I',blob,offset+a-address)[0]==w
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(address,blob[offset:offset+size])
regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
calls=[];helper_calls=[];valid=True;alternate=0;player=0;serial=0
# MIPS32r2 EXT is executed by Unicorn, never replaced by a Python formula.
def hook(uc,pc,n,data):
 if pc in (0xD761C,0xDEFA0,0xFC1C8,0xCD700,0xA9E94):
  args=tuple(uc.reg_read(r) for r in regs)
  if pc==0xD761C:
   assert args[:3]==(player,11,2);value=0x209000
  elif pc==0xDEFA0:
   assert args[:2]==(player,serial);value=0 if valid else 0xFFFFFFFF
  elif pc==0xFC1C8:assert args[0]==6312;value=alternate
  else:calls.append((pc,args));value=1
  helper_calls.append(pc);uc.reg_write(UC_MIPS_REG_V0,value)
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xC3068<=pc<0xC31CC:raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
def run(entry,index,mode):
 calls.clear();helper_calls.clear()
 u.reg_write(UC_MIPS_REG_A0,player);u.reg_write(UC_MIPS_REG_A1,index);u.reg_write(UC_MIPS_REG_A2,mode)
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,0x300000)
 u.emu_start(entry,0x300000,count=250)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
count=0
for player in (0,1):
 for serial in range(512):
  u.mem_write(0x209000,struct.pack('<HH',6312|((serial&1)<<13),(serial>>1)<<6))
  u.mem_write(0x10E4EC+0x1F6C+serial*4,struct.pack('<I',6312))
  for mode in (0,1):
   run(0xC3068,2,mode)
   assert [a for a,_ in calls]==[0xCD700,0xA9E94]
   assert calls[0][1]==(63,(serial<<6)|player|22,26|(serial&1)|((1-mode)<<6),0)
   assert calls[1][1][:2]==(36,0)
   run(0xC310C,serial,mode)
   assert calls[0][1]==(63,(serial<<6)|player|28,player|26|((1-mode)<<6),0)
   assert calls[1][1][:2]==(36,0) and u.reg_read(UC_MIPS_REG_V0)==1
   count+=2
  # Both destinations share the zero-payload notification. Invalid keys publish nothing.
  alternate=1;run(0xC310C,serial,1)
  assert [pc for pc,_ in calls]==[0xCD700,0xA9E94]
  assert calls[0][1]==(63,(serial<<6)|player|28,player|24,0)
  assert calls[1][1][:2]==(36,0)
  alternate=0;valid=False;run(0xC310C,serial,1)
  assert not calls and helper_calls==[0xDEFA0] and u.reg_read(UC_MIPS_REG_V0)==0
  valid=True;count+=2
print(f'PASS original selected return MIPS:{count} calls; Hand index/GY key, all512 keys,both players,mode0/1,alternate destination,rejection; all external effects mocked')
