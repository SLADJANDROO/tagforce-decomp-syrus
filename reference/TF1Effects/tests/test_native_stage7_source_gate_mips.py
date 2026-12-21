#!/usr/bin/env python3
"""Original stage7 source gate and4A6AC policy, not the full cleanup stage."""
from pathlib import Path
import hashlib,struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,
 UC_MIPS_REG_A3,UC_MIPS_REG_V0,UC_MIPS_REG_V1,UC_MIPS_REG_S5,UC_MIPS_REG_SP,
 UC_MIPS_REG_PC,UC_MIPS_REG_RA)
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();assert hashlib.sha256(b).hexdigest()==EU_SHA256
a,o,n=text_section(b);u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000);u.mem_write(a,b[o:o+n])
CTX=0x201000;category,property_value,card=0,0,4348
calls,queries,commands=[],[],[];cases=0
NATIVE_REQUEST="--native-request" in sys.argv

def word(a,v):u.mem_write(a,struct.pack('<I',v))
def hook(uc,pc,n,data):
 if pc in (0x4D2E8,0x4D2EC):
  uc.emu_stop();return
 if pc in (0xFC150,0xFC108):
  assert uc.reg_read(UC_MIPS_REG_A0)==card
  queries.append(pc);uc.reg_write(UC_MIPS_REG_V0,property_value if pc==0xFC150 else category)
 elif pc==0xCD700 and NATIVE_REQUEST:
  commands.append(tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)))
  uc.reg_write(UC_MIPS_REG_V0,0)
 elif pc==0xC0B88:
  calls.append(tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3)))
  if NATIVE_REQUEST:return
  uc.reg_write(UC_MIPS_REG_V0,0)
 elif not (0x4D240<=pc<0x4D2EC or 0x4A6AC<=pc<0x4A800 or (NATIVE_REQUEST and (0xC0B88<=pc<0xC0C38 or 0xD8044<=pc<0xD80D8))):
  raise AssertionError(f'Unexpected execution{pc:#x}')
 else:return
 uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
u.hook_add(UC_HOOK_CODE,hook)

def scenario(player=0,position=0,serial=18,*,match=True,group=0,flags=0,
             cid=4348,prop=0,cat=0,expected=True):
 global category,property_value,card,cases
 category,property_value,card=cat,prop,cid;calls.clear();queries.clear();commands.clear()
 ctx=bytearray(24);struct.pack_into('<H',ctx,0,card)
 ctx[2]=player|(position<<1);ctx[3]=group<<4
 struct.pack_into('<H',ctx,4,(serial<<6)|flags)
 u.mem_write(CTX,bytes(ctx))
 field=0x10E4EC+player*0xFAC+position*20;physical=serial if match else serial^1
 word(field+0x40,0x80000000)
 u.mem_write(field+0x31,bytes([(physical&1)<<5]))
 u.mem_write(field+0x32,struct.pack('<H',(physical>>1)<<6))
 u.reg_write(UC_MIPS_REG_S5,CTX);u.reg_write(UC_MIPS_REG_V1,ctx[2])
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,0x203000)
 u.emu_start(0x4D240,0x203000,count=1000)
 assert u.reg_read(UC_MIPS_REG_PC) in (0x4D2E8,0x4D2EC) and u.reg_read(UC_MIPS_REG_SP)==0x208000, (hex(u.reg_read(UC_MIPS_REG_PC)),hex(u.reg_read(UC_MIPS_REG_SP)),calls,queries)
 assert calls==([(player,position,2,1)] if expected else []),(player,position,serial,flags,cid,queries)
 if NATIVE_REQUEST:
  assert commands==([(0x2A|(player<<15),position,2,1)] if expected else [])
  assert struct.unpack('<I',u.mem_read(field+0x40,4))[0]==(0x80000004 if expected else 0x80000000)
 if not match or position>=11:assert not queries
 assert bytes(u.mem_read(CTX,24))==ctx
 cases+=1

for player in (0,1):
 for position in (0,4,10):
  for serial in (0,130,255,510,511):
   scenario(player,position,serial)
   scenario(player,position,serial,match=False,expected=False)
 scenario(player,11,flags=8,expected=False)
 scenario(player,0,group=2,flags=8,expected=False) # group exclusion precedes bit3
 scenario(player,0,flags=8,prop=1,cat=4) # bit3 overrides later property/class checks
 scenario(player,0,prop=1,expected=False)
 for cat in (2,3,4):scenario(player,0,cat=cat,expected=False)
 scenario(player,0,cid=6761,expected=False)
 scenario(player,0,cid=6761,flags=4)
 scenario(player,0,cid=6819,expected=False)
 scenario(player,0,cid=5120,expected=False)
 scenario(player,0,flags=2) # bit1 is handled later, not a bypass of this source gate
if NATIVE_REQUEST:print('MODE original source gate + actual C0B88/D8044,CD700 controlled')
print(f'PASS original stage7 source gate +4A6AC:{cases} cases,both sides,positions0/4/10 vs11,nine-bit serials,physical mismatch,group/flags/property/class/ID policies; C0B88 args(2,1) captured,callee executes only in native-request mode,remaining cleanup not executed')
