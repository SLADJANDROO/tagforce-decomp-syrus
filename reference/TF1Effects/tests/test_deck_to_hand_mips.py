#!/usr/bin/env python3
"""Execute original C4248/C4250; external effects are captured ABI mocks."""
from pathlib import Path
import struct,sys
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32,UC_MODE_LITTLE_ENDIAN,UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.mips_const import UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3,UC_MIPS_REG_V0,UC_MIPS_REG_PC,UC_MIPS_REG_RA,UC_MIPS_REG_SP
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_deck_selected_to_hand import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();audit(blob)
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN);u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
sh=struct.unpack_from('<I',blob,32)[0]
for i in range(struct.unpack_from('<H',blob,48)[0]):
 s=struct.unpack_from('<10I',blob,sh+40*i)
 if s[2]&2 and s[1]!=8:u.mem_write(s[3],blob[s[4]:s[4]+s[5]])
calls=[]
def code(uc,address,size,data):
 if address in (0xCD700,0xC0504,0x49E40,0xA9E94):
  args=tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3))
  calls.append((address,args));uc.reg_write(UC_MIPS_REG_V0,1)
  uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA))
 elif not 0xC4248<=address<0xC440C:raise AssertionError(f'Unexpected branch{address:#x}')
def write(uc,access,address,size,value,data):
 if not 0x200000<=address<0x210000:raise AssertionError('Unexpected original state mutation')
u.hook_add(UC_HOOK_CODE,code);u.hook_add(UC_HOOK_MEM_WRITE,write)
def descriptor(cid,serial):return struct.pack('<HH',cid|((serial&1)<<13),(serial>>1)<<6)
count=0
for player in (0,1):
 for cid in (6312,6092):
  for serials in ([],[18],[18,30],[30,18]):
   for selected in (18,30,511):
    base=0x10E4EC+player*0xFAC
    u.mem_write(base+16,struct.pack('<I',len(serials)))
    u.mem_write(base+12,struct.pack('<I',0))
    u.mem_write(base+0x3A0,b''.join(descriptor(cid,s) for s in serials)+b'\0'*16)
    u.mem_write(0x209000,descriptor(cid,selected))
    u.reg_write(UC_MIPS_REG_A0,player);u.reg_write(UC_MIPS_REG_A1,0x209000)
    u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,0x300000)
    calls.clear();u.emu_start(0xC4248,0x300000,count=1500)
    assert u.reg_read(UC_MIPS_REG_PC)==0x300000
    assert u.reg_read(UC_MIPS_REG_SP)==0x208000
    present=selected in serials
    assert u.reg_read(UC_MIPS_REG_V0)==int(present)
    if not present:assert not calls
    else:
     assert [a for a,_ in calls]==[0xCD700,0xC0504,*([0x49E40] if cid==6092 else []),0xA9E94]
     assert calls[0][1][0]==0x3F
     assert calls[1][1][:2]==(player,selected)
     assert calls[-1][1][0]==0x1A and calls[-1][1][1]&511==selected
     assert all(a!=0xC05F8 for a,_ in calls)
    count+=1
print(f'PASS original Deck-to-hand MIPS:{count} cases, physical-copy/reindex/missing identity, both players, native6092 gate; all external effects explicitly mocked')
