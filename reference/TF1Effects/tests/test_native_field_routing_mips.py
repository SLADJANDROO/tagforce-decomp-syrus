#!/usr/bin/env python3
"""Original Field2 placement fragment: distinguish routing from rejection."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_RA,UC_MIPS_REG_S1,UC_MIPS_REG_PC,UC_MIPS_REG_V0
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
for a,w in {0xF1AB4:0x0C03F042,0xF1ABC:0x24030002,0xF1AC0:0x5443000B,0xF1AD8:0x0C03284B,0xF1AF0:0x0C038E07}.items():
 assert struct.unpack_from('<I',blob,offset+a-address)[0]==w
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size]);subtype=0;player=0;calls=[]
def hook(uc,pc,n,data):
 if pc==0xF1B00:
  uc.emu_stop();return
 if pc in (0x47334,0xFC108,0xCA12C,0xE381C):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
  if pc==0x47334:value=0x209100
  elif pc==0xFC108:assert args[0]==4340;value=subtype
  elif pc==0xCA12C:assert args==(player,10,0,0);calls.append(pc);value=0
  else:assert args[0]==player;calls.append(pc);value=5
  uc.reg_write(UC_MIPS_REG_V0,value);uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xF1AA8<=pc<0xF1B00:raise AssertionError(f'Unexpected branch{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)
for player in (0,1):
 u.mem_write(0x209002,bytes([player]));u.mem_write(0x209100,struct.pack('<I',4340))
 for subtype in (0,2,6):
  u.reg_write(UC_MIPS_REG_S1,0x209000);calls.clear()
  u.emu_start(0xF1AA8,0x300000,count=200)
  assert u.reg_read(UC_MIPS_REG_PC)==0xF1B00
  assert calls==([0xCA12C] if subtype==2 else [0xE381C])
  assert struct.unpack('<I',u.mem_read(0x10CF8C,4))[0]==(10 if subtype==2 else 5)
print('PASS original Field2 routing:6 native fragments,both players,subtypes0/2/6; Field goes to slot10,not rejection; external helpers mocked')
