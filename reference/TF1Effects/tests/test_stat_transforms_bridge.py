#!/usr/bin/env python3
"""Execute actual assembled current-layer hook, including native stack offsets."""
import struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tools'))
from audit_offfield_probe import parse_sections
raw=Path(sys.argv[1]).read_bytes();h=parse_sections(raw)['.text'];code=struct.unpack('<'+'I'*(h[5]//4),raw[h[4]:h[4]+h[5]])
def run(op,guard):
 r=[i*0x123456+17 for i in range(32)];r[0]=0;r[3]=0x2000+op;r[16]=1700;r[17]=101;r[18]=202;r[30]=303;r[21]=111;r[22]=222;r[19]=0x200000;r[29]=0x100000
 before=r[:];m={0:0x09000000,0x200014:1001,0x200018:2001,0x1000B4:guard,0x1000C0:333};pc=0;pending=None
 for _ in range(600):
  if pc==0x090EE264:break
  w=code[pc//4];kind=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sh=w>>6&31;fn=w&63;imm=w&65535;simm=imm if imm<32768 else imm-65536;nextpc=pc+4;new=None
  if kind==0:
   if fn==0:r[rd]=r[rt]<<sh
   elif fn==2:r[rd]=r[rt]>>sh
   elif fn==3:r[rd]=(r[rt] if r[rt]<0x80000000 else r[rt]-0x100000000)>>sh
   elif fn==0x21:r[rd]=r[rs]+r[rt]
   elif fn==0x23:r[rd]=r[rs]-r[rt]
   elif fn==0x25:r[rd]=r[rs]|r[rt]
   elif fn==8:new=r[rs]
   else:raise AssertionError(hex(w))
  elif kind==9:r[rt]=r[rs]+simm
  elif kind==12:r[rt]=r[rs]&imm
  elif kind==13:r[rt]=r[rs]|imm
  elif kind==15:r[rt]=imm<<16
  elif kind==35:r[rt]=m[(r[rs]+simm)&0xffffffff]
  elif kind==43:m[(r[rs]+simm)&0xffffffff]=r[rt]
  elif kind in (4,5):new=pc+4+4*simm if ((r[rs]==r[rt]) if kind==4 else (r[rs]!=r[rt])) else pc+8
  else:raise AssertionError(hex(w))
  r=[x&0xffffffff for x in r];r[0]=0
  if pending is not None:assert new is None;nextpc=pending
  pc,pending=nextpc,new
 else:raise AssertionError('loop')
 permitted=set()
 if op==5 and not guard:
  assert m[0x200014]==2667 and m[0x200018]==1607
  assert not(r[17] or r[18] or r[30] or r[21] or r[22] or m[0x1000C0])
  permitted={17,18,30,21,22}
 elif op in (0,2,3) and not guard:
  assert m[0x200014]=={0:1700,2:804,3:3214}[op]
  assert not(r[17] or r[18] or r[30]);permitted={17,18,30}
 else:assert m[0x200014]==1001
 if op==5 and not guard:pass
 elif op==1 or (op==4 and not guard):
  assert m[0x200018]==(1700 if op==1 else 1334)
  assert not(r[21] or r[22] or m[0x1000C0]);permitted|={21,22}
 else:assert m[0x200018]==2001 and m[0x1000C0]==333
 for reg in range(32):
  if reg not in permitted:assert r[reg]==before[reg],(op,guard,reg)
for op in range(6):
 for guard in (0,1):run(op,guard)
print('assembled current-stat transforms: exact native layers, odd rounding, copy guards, stack offsets, accumulator clearing and register preservation PASS')
