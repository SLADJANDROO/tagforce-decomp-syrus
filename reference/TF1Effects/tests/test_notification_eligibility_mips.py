#!/usr/bin/env python3
"""Execute a bounded original EU MIPS function in local Unicorn, not gameplay."""
import struct
import sys
from pathlib import Path
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_V0, UC_MIPS_REG_PC, UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_notification_eligibility import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();result=audit(blob)
assert 0x1A in result['skipped_codes']
u=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32|UC_MODE_LITTLE_ENDIAN)
u.mem_map(0,0x120000);u.mem_map(0x200000,0x10000)
sh=struct.unpack_from('<I',blob,32)[0]
for i in range(struct.unpack_from('<H',blob,48)[0]):
 s=struct.unpack_from('<10I',blob,sh+40*i)
 if s[2]&2 and s[1]!=8:u.mem_write(s[3],blob[s[4]:s[4]+s[5]])
reads=set();writes=set()
def code_hook(uc,address,size,data):
 if not 0xAA0C0<=address<0xAA62C:raise AssertionError(f'Unexpected external branch {address:#x}')
def read_hook(uc,access,address,size,value,data):
 reads.add(address)
def write_hook(uc,access,address,size,value,data):
 if not 0x200000<=address<0x210000:raise AssertionError(f'Unexpected native data write {address:#x}')
 writes.add(address)
u.hook_add(UC_HOOK_CODE,code_hook);u.hook_add(UC_HOOK_MEM_READ,read_hook);u.hook_add(UC_HOOK_MEM_WRITE,write_hook)
cases=0
def run(codes,player,cid):
 global cases
 assert len(codes)<=32
 u.mem_write(0x10CFB0,struct.pack('<I',len(codes)))
 u.mem_write(0x10CFB8,bytes(codes)+b'\0'*(32-len(codes)))
 payload=bytes(range(128));u.mem_write(0x10CFD8,payload)
 u.reg_write(UC_MIPS_REG_SP,0x208000);u.reg_write(UC_MIPS_REG_RA,0x300000)
 u.reg_write(UC_MIPS_REG_A0,player);u.reg_write(UC_MIPS_REG_A1,cid)
 for reg,value in ((UC_MIPS_REG_S0,0x12345678),(UC_MIPS_REG_S1,0x87654321),(UC_MIPS_REG_S2,0xDEADBEEF)):u.reg_write(reg,value)
 reads.clear();writes.clear()
 u.emu_start(0xAA0C0,0x300000,count=2000)
 assert u.reg_read(UC_MIPS_REG_PC)==0x300000,'Instruction budget exhausted'
 assert u.reg_read(UC_MIPS_REG_SP)==0x208000
 assert [u.reg_read(r) for r in (UC_MIPS_REG_S0,UC_MIPS_REG_S1,UC_MIPS_REG_S2)]==[0x12345678,0x87654321,0xDEADBEEF]
 assert not any(0x10CFD8<=a<0x10D058 for a in reads),'Unexpected payload read'
 assert bytes(u.mem_read(0x10CFD8,128))==payload
 cases+=1
 return u.reg_read(UC_MIPS_REG_V0)
FIELD_DEPARTURE_IDS = {6825, 6763, 6678, 6494, 5557, 4939, 4955, 4941, 4940}
assert 0x1C in result["skipped_codes"]
for player in (0,1):
 for cid in range(8192):assert run([0x1A],player,cid)==0
 # Draw collector25 is an ID-based notification eligibility branch, not
 # arbitrary custom-event permission. Exhaust its full13-bit ID domain.
 for cid in range(8192):assert run([0x19],player,cid)==int(cid in (5404,4947))
 for cid in range(8192):
  assert run([0x1B],player,cid)==int(cid in FIELD_DEPARTURE_IDS)
  assert run([0x1C],player,cid)==0
 for cid in (0,4348,4942,4947,5404,6092,6736,8191):
  assert run([],player,cid)==0
  assert run([0x1A]*32,player,cid)==0
  assert run([0x22,0xFF,0x1A],player,cid)==0
  assert run([0x12],player,cid)==1
  assert run([0x1A,0x12],player,cid)==1
  assert run([0x12,0x1A],player,cid)==1
 assert run([0x18],player,4942)==1
 assert run([0x18],player,4348)==0
 assert run([0x19],player,5404)==1
 assert run([0x19],player,4947)==1
 assert run([0x19],player,4348)==0
print(f'PASS original MIPS eligibility: {cases} bounded Unicorn calls;1A and1C skipped,19 and1B exact-ID allowsets for all8192 IDs/both players; OR/order/bounds/card gates/ABI intact. No gameplay proof.')
