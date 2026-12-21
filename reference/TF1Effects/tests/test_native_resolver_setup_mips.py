#!/usr/bin/env python3
"""Original486FC setup and original counter reader/writers; DB imports controlled."""
from pathlib import Path
import hashlib, struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_V0,
    UC_MIPS_REG_SP, UC_MIPS_REG_RA, UC_MIPS_REG_PC)
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_native_queue import EU_SHA256,text_section
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(blob).hexdigest()==EU_SHA256
address,offset,size=text_section(blob)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
u.mem_write(address,blob[offset:offset+size])
CTX,STOP=0x201018,0x203000
kind,category,card=0,0,4348
queries=[];cases=0

def word(a,v):u.mem_write(a,struct.pack('<I',v&0xffffffff))
def read(a):return struct.unpack('<I',u.mem_read(a,4))[0]
def hook(uc,pc,n,data):
 if pc in (0xFC0F0,0xFC108):
  assert uc.reg_read(UC_MIPS_REG_A0)==card
  queries.append(pc);uc.reg_write(UC_MIPS_REG_V0,kind if pc==0xFC0F0 else category)
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not (0x48508<=pc<0x48640 or 0x48688<=pc<0x486C4 or 0x486FC<=pc<0x488E4):
  raise AssertionError(f'Unexpected execution{pc:#x}')
u.hook_add(UC_HOOK_CODE,hook)

def invoke(index):
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,STOP)
 u.reg_write(UC_MIPS_REG_A0,CTX);u.reg_write(UC_MIPS_REG_A1,index)
 u.emu_start(0x486FC,STOP,count=1000)
 assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==0x208000

def scenario(current,controller,*,flip=0,k=23,c=0,group=0,index=0,previous=0,
             code=0,target=0,active=0,cid=4348,flags=0,inc=()):
 global kind,category,card,cases
 kind,category,card=k,c,cid;queries.clear()
 ctx=bytearray(24);struct.pack_into('<HH',ctx,0,card,(code<<6)|controller)
 ctx[3]|=(flip<<6)|(group<<4);ctx[21]=target<<1
 u.mem_write(CTX,bytes(ctx));u.mem_write(CTX-24,b'\0'*24)
 u.mem_write(CTX-22,bytes([previous]))
 word(0x10C084,current);word(0x111C60,active)
 for i,v in zip(range(31,35),(10,20,30,40)):word(0x10C2AC+4*i,v)
 word(0x10C380,0x80000000)
 invoke(index)
 assert read(0x10C380)==0x80000000|flags,(current,controller,k,c,group,code)
 for i,v in zip(range(31,35),(10,20,30,40)):
  assert read(0x10C2AC+4*i)==v+(i in inc),(i,queries)
 assert bytes(u.mem_read(CTX,24))==ctx
 if current!=(controller^flip):assert not queries
 cases+=1

# All side/bit6 gate combinations, independently specified positive/negative.
for current in (0,1):
 for controller in (0,1):
  for flip in (0,1):
   admitted=current==(controller^flip)
   scenario(current,controller,flip=flip,flags=16 if admitted else 0,inc=(33,) if admitted else ())
for p in (0,1):
 scenario(p,p,c=1,flags=16,inc=(33,))
 scenario(p,p,c=1,index=1,previous=1-p,flags=16,inc=(33,34))
 scenario(p,p,c=1,index=1,previous=p,flags=16,inc=(33,))
 for code in (31,32,33):
  scenario(p,p,c=1,code=code,target=1-p,flags=16,inc=(33,34))
  scenario(p,p,c=1,code=code,target=p,flags=16,inc=(33,))
 scenario(p,p,c=1,cid=4804,active=1-p,flags=16,inc=(33,34))
 scenario(p,p,c=1,cid=4804,active=p,flags=16,inc=(33,))
 for g in (1,2):
  scenario(p,p,group=g,c=1,flags=16)
  scenario(p,p,k=22,group=g,c=5,flags=8)
 scenario(p,p,k=22,c=5,active=1-p,flags=8,inc=(31,32))
 scenario(p,p,k=22,c=5,active=p,flags=8,inc=(31,))
 scenario(p,p,k=22,c=0,active=1-p,flags=8,inc=(31,))
 scenario(p,p,k=0)
# Setup is not idempotent: flag stays set but group0 counter increments again.
scenario(0,0,flags=16,inc=(33,))
invoke(0);assert read(0x10C2AC+4*33)==32 and read(0x10C380)==0x80000010
# Counter addition is native32-bit wrap, no clamp or per-turn ownership here.
word(0x10C2AC+4*33,0xffffffff);invoke(0)
assert read(0x10C2AC+4*33)==0
print(f'PASS original486FC +48508/48574/48688:{cases} setup cases,side/bit6 gate,kind22/23,group0/1/2,previous side,event31/32/33 target,4804 exception,repeat and32-bit wrap; only DB type/category imports controlled,no game semantics assigned to counters')
