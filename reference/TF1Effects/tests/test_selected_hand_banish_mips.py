#!/usr/bin/env python3
"""Original C39D4, raw flags and movement notification; external calls captured."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_V0,UC_MIPS_REG_RA,UC_MIPS_REG_PC,UC_MIPS_REG_SP
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
anchors={0xC3A68:0x30C20001,0xC3A70:0x00821026,0xC3A84:0x240300F0,
         0xC3AC8:0x30C6FFFF,0xC3AE8:0x0C0335C0,0xC3AEC:0x2405000B,
         0xC3AF4:0x0C02A7A5,0xC3AF8:0x2404001E}
for a,w in anchors.items():assert struct.unpack_from('<I',blob,offset+a-address)[0]==w
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(address,blob[offset:offset+size]);calls=[]
regs=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
def hook(uc,pc,n,data):
 if pc in (0xCD700,0xA9E94):
  calls.append((pc,tuple(uc.reg_read(r) for r in regs)))
  uc.reg_write(UC_MIPS_REG_V0,1);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xC39D4<=pc<0xC3B08:raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook);count=0
for player in (0,1):
 for serial in range(512):
  u.mem_write(0x209000,struct.pack('<HH',6312|((serial&1)<<13),(serial>>1)<<6))
  for flags in (0,1,0x80,0x81):
   for r,v in ((UC_MIPS_REG_A0,player),(UC_MIPS_REG_A1,0x209000),(UC_MIPS_REG_A2,flags),
               (UC_MIPS_REG_SP,0x208000),(UC_MIPS_REG_RA,0x300000)):u.reg_write(r,v)
   calls.clear();u.emu_start(0xC39D4,0x300000,count=200)
   assert u.reg_read(UC_MIPS_REG_PC)==0x300000 and u.reg_read(UC_MIPS_REG_SP)==0x208000
   assert [a for a,_ in calls]==[0xCD700,0xA9E94]
   assert calls[0][1]==(0x33|(player<<15),11,flags,serial)
   payload=serial|(player<<9)|((player^(flags&1))<<11)|0xF000
   assert calls[1][1][:2]==(0x1E,payload)
   count+=1
print(f'PASS original Hand-banish MIPS:{count} calls;512 keys,both players,raw0/1/0x80/0x81 flags,notification1E payload; queue/notification mocked')
