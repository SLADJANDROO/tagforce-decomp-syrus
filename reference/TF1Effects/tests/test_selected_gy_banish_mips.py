#!/usr/bin/env python3
"""Original C40F4 versus raw-flag C4140; final command enqueue captured."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_RA,UC_MIPS_REG_PC
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
anchors={0xC40F8:0x0006182B,0xC4108:0x34420033,0xC4138:0x080335C0,
         0xC413C:0x2405000E,0xC415C:0x30C6FFFF,0xC417C:0x080335C0,0xC4180:0x2405000E}
for a,w in anchors.items():assert struct.unpack_from('<I',blob,offset+a-address)[0]==w
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x1000)
u.mem_write(address,blob[offset:offset+size]);captured=[]
def hook(uc,pc,n,data):
 if pc==0xCD700:
  captured.append(tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)))
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xC40F4<=pc<0xC4184:raise AssertionError(f'Unexpected branch {pc:#x}')
u.hook_add(UC_HOOK_CODE,hook);count=0
for player in (0,1):
 for serial in range(512):
  for cause in (0,1,2):
   u.mem_write(0x200000,struct.pack('<HH',6312|((serial&1)<<13),(serial>>1)<<6))
   for entry,flag in ((0xC40F4,int(cause!=0)),(0xC4140,cause)):
    u.reg_write(UC_MIPS_REG_A0,player);u.reg_write(UC_MIPS_REG_A1,0x200000)
    u.reg_write(UC_MIPS_REG_A2,cause);u.reg_write(UC_MIPS_REG_RA,0x300000)
    captured.clear();u.emu_start(entry,0x300000,count=100)
    assert u.reg_read(UC_MIPS_REG_PC)==0x300000
    assert captured==[(0x33|(player<<15),14,flag,serial)]
    count+=1
print(f'PASS original selected GY banish MIPS:{count} calls; all512 physical keys/both players, cause boolean versus rawflag2; enqueue explicitly mocked')
