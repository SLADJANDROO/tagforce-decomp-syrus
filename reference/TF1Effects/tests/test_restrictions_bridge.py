#!/usr/bin/env python3
import struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tools'))
from audit_offfield_probe import parse_sections
raw=Path(sys.argv[1]).read_bytes(); section=parse_sections(raw)['.text']
code=list(struct.unpack('<'+'I'*(section[5]//4),raw[section[4]:section[4]+section[5]]))
specs=[(0xE4420,32),(0xE2F10,32),(0xE8298,32),(0xE7B60,16),(0xE80B4,16),(0xE8594,16)]
assert len(code)>=54 and not any(code[54:])
for n,(continuation,frame) in enumerate(specs):
 for base in (0x08000000,0x09000000):
  r=[i*100+9 for i in range(32)];r[0]=0;r[29]=0x100000;before=r[:];mem={0:base};dest=None
  for word in code[n*9:(n+1)*9]:
   op=word>>26;rs=(word>>21)&31;rt=(word>>16)&31;rd=(word>>11)&31;imm=word&65535;signed=imm if imm<32768 else imm-65536
   if op==9:r[rt]=(r[rs]+signed)&0xffffffff
   elif op==15:r[rt]=imm<<16
   elif op==35:r[rt]=mem[r[rs]+signed]
   elif op==43:mem[r[rs]+signed]=r[rt]
   elif op==13:r[rt]=r[rs]|imm
   elif op==0 and word&63==33:r[rd]=(r[rs]+r[rt])&0xffffffff
   elif op==0 and word&63==8:dest=r[rs]
   else:assert word==0,hex(word)
  assert dest==base+continuation and r[29]==before[29]-frame
  assert mem[before[29]-4]==before[31]
  for i in range(32):
   if i not in (2,25,29):assert r[i]==before[i],i
print('six assembled restriction trampolines: continuations, frames, RA, arguments and saved registers OK')
