#!/usr/bin/env python3
"""Original A9E94 MIPS buffer/replay preparation; EFA80 capture is an explicit mock."""
from pathlib import Path
import struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_RA,UC_MIPS_REG_SP,UC_MIPS_REG_PC
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_notification_eligibility import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();audit(blob)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
sh=struct.unpack_from('<I',blob,32)[0]
for i in range(struct.unpack_from('<H',blob,48)[0]):
 s=struct.unpack_from('<10I',blob,sh+40*i)
 if s[2]&2 and s[1]!=8:u.mem_write(s[3],blob[s[4]:s[4]+s[5]])
captured=[];written=set();calls=0
REGS=(UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)
def hook(uc,address,size,data):
 if address==0xEFA80:
  command,option,pointer,length=[uc.reg_read(r) for r in REGS]
  assert length==6
  captured.append((command,option,bytes(uc.mem_read(pointer,length))))
  # Explicit mock of submission, not execution/acknowledgement of the command.
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0xA9E94<=address<0xAA018 or 0xEFCD4<=address<0xEFD00):raise AssertionError(f'Unexpected branch{address:#x}')
def write(uc,access,address,size,value,data):
 if not (0x200000<=address<0x210000 or 0x10CFA8<=address<0x10D06C):
  raise AssertionError(f'Unexpected native data write{address:#x}')
 written.add(address)
u.hook_add(UC_HOOK_CODE,hook);u.hook_add(UC_HOOK_MEM_WRITE,write)
def word(a,v):u.mem_write(a,struct.pack('<I',v))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def setup(buffered=1,blocked=0,active=0,route=0,player=0,count=0):
 u.mem_write(0x10CFA8,b'\0'*0xC4)
 word(0x10CFA8,buffered);word(0x10CFB4,blocked);word(0x10CFB0,count)
 word(0x111C7C,active);word(0x111C60,player)
 word(0x10C088+4*player,route)
 captured.clear();written.clear()
def publish(code,payload):
 global calls
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,0x300000)
 u.reg_write(UC_MIPS_REG_A0,code);u.reg_write(UC_MIPS_REG_A1,payload)
 u.emu_start(0xA9E94,0x300000,count=500)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000
 assert u.reg_read(UC_MIPS_REG_SP)==0x208000
 calls+=1
for player in (0,1):
 setup(player=player)
 for i in range(32):publish(i,0x80000000+i)
 assert read(0x10CFB0)==32
 assert bytes(u.mem_read(0x10CFB8,32))==bytes(range(32))
 assert [read(0x10CFD8+4*i) for i in range(32)]==[0x80000000+i for i in range(32)]
 # Saturation overwrites last slot; it does not drop the new event or evict first.
 publish(0x1A,0xDEADBEEF)
 assert read(0x10CFB0)==32
 assert bytes(u.mem_read(0x10CFB8,31))==bytes(range(31))
 assert bytes(u.mem_read(0x10CFD7,1))==b'\x1a'
 assert read(0x10D054)==0xDEADBEEF
 assert not captured
 setup(buffered=0,player=player)
 for i in range(3):publish(0x1A,0x10000+i)
 assert read(0x10CFB0)==1 and read(0x10CFAC)==3
 assert read(0x10CFD8)==0x10002
 assert read(0x10D060)==player and read(0x10D064)==1
 for code in (3,4,0x17):
  setup(player=player);publish(code,0)
  assert read(0x10D060)==1-player
 setup(blocked=1,player=player)
 before=bytes(u.mem_read(0x10CFA8,0xC4));publish(0x1A,0xDEADBEEF)
 assert bytes(u.mem_read(0x10CFA8,0xC4))==before and not captured
 for blocked in (0,1):
  setup(active=1,route=2,blocked=blocked,player=player)
  before=bytes(u.mem_read(0x10CFA8,0xC4));publish(0x1A,0xDEADBEEF)
  assert captured==[(9,0xFFFFFFFF,struct.pack('<HI',0x1A,0xDEADBEEF))]
  assert bytes(u.mem_read(0x10CFA8,0xC4))==before
 # Activity with another route follows ordinary blocking/buffering checks.
 setup(active=1,route=1,player=player);publish(0x1A,0xDEADBEEF)
 assert not captured and read(0x10CFB0)==1 and read(0x10CFD8)==0xDEADBEEF
# Execute the original command9 consumer fragment, stop at parent continuation.
for player in (0,1):
 for payload in (0,0x80000000,0xDEADBEEF,0xFFFFFFFF):
  setup(player=player)
  u.mem_write(0x10C6D2,struct.pack('<HI',0x1A,payload))
  u.reg_write(UC_MIPS_REG_SP,0x208000)
  u.emu_start(0xEFCD4,0xF0458,count=500)
  assert u.reg_read(UC_MIPS_REG_PC)==0xF0458
  assert read(0x10CFB0)==1 and read(0x10CFD8)==payload
  assert bytes(u.mem_read(0x10CFB8,1))==b'\x1a' and not captured
  calls+=1
print(f'PASS original MIPS notification buffer:{calls} calls; saturation last-slot overwrite, blocking/defer precedence, both players, command9 capture. Imported submission mocked; no gameplay proof.')
