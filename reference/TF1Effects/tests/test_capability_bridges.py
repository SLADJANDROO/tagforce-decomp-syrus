#!/usr/bin/env python3
"""Interpret actual PSP-assembled code, native misses and clobbering lookup."""
import struct,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'tools'))
from audit_offfield_probe import parse_sections
raw=Path(sys.argv[1]).read_bytes();sections=parse_sections(raw);h=sections['.text'];code=struct.unpack('<'+'I'*(h[5]//4),raw[h[4]:h[4]+h[5]])
sym=sections['.symtab'];shoff=struct.unpack_from('<I',raw,0x20)[0];shsize=struct.unpack_from('<H',raw,0x2e)[0]
strings=struct.unpack_from('<10I',raw,shoff+sym[6]*shsize);names=raw[strings[4]:strings[4]+strings[5]]
symbols={}
for off in range(sym[4],sym[4]+sym[5],16):
 name,value,size,info,other,idx=struct.unpack_from('<IIIBBH',raw,off)
 symbols[names[name:names.find(b'\0',name)].decode()]=value

def run(kind,key=0,value=0,stamp=0,native=0,custom=0):
 r=[i*0x1020304+17 for i in range(32)];r[0]=0
 r[29]=0x100000;r[18]=0x200000;r[20]=1
 if kind=='level':r[7]=key;r[8]=0x300000;r[17]=4
 if kind=='type':r[5]=key;r[6]=0x300000;r[17]=4;r[18]=stamp
 if kind=='piercing':r[2]=native;r[16]=0
 before=r[:];f=[0x12340000+i for i in range(32)];fb=f[:];hi,lo,fcr=10,11,12
 m={0:0x09000000,0x300004:value,0x200024:17,0x0910C5BC:2}
 pc=symbols[{'level':'tf1_field_level_hook','type':'tf1_field_type_hook','piercing':'tf1_piercing_hook'}[kind]]
 end={'level':0x090EEDA8,'type':0x090EF308,'piercing':0x090431A8}[kind]
 pending=None;calls=0
 for _ in range(1500):
  if pc==end:break
  assert 0<=pc<len(code)*4,(kind,hex(pc))
  w=code[pc//4];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sh=w>>6&31;fn=w&63;imm=w&65535;simm=imm if imm<32768 else imm-65536
  address=(r[rs]+simm)&0xffffffff;new=None;npc=pc+4
  if op==0:
   if fn==0:r[rd]=r[rt]<<sh
   elif fn==0x21:r[rd]=r[rs]+r[rt]
   elif fn==0x25:r[rd]=r[rs]|r[rt]
   elif fn==0x2a:r[rd]=int((r[rs] if r[rs]<0x80000000 else r[rs]-0x100000000)<(r[rt] if r[rt]<0x80000000 else r[rt]-0x100000000))
   elif fn==8:new=('jump',r[rs])
   elif fn==9:
    assert r[rs]==0x090DADC0;r[31]=pc+8;new=('callback',pc+8)
   elif fn==16:r[rd]=hi
   elif fn==17:hi=r[rs]
   elif fn==18:r[rd]=lo
   elif fn==19:lo=r[rs]
   else:raise AssertionError(hex(w))
  elif op==9:r[rt]=r[rs]+simm
  elif op==11:r[rt]=int(r[rs]<(simm&0xffffffff))
  elif op==13:r[rt]=r[rs]|imm
  elif op==15:r[rt]=imm<<16
  elif op==35:r[rt]=m[address]
  elif op==37:r[rt]=m[address]&65535
  elif op==43:m[address]=r[rt]
  elif op==49:f[rt]=m[address]
  elif op==57:m[address]=f[rt]
  elif op==17:
   assert rd==31
   if rs==2:r[rt]=fcr
   elif rs==6:fcr=r[rt]
   else:raise AssertionError(hex(w))
  elif op in (4,5):new=('jump',pc+4+simm*4 if ((r[rs]==r[rt]) if op==4 else (r[rs]!=r[rt])) else pc+8)
  else:raise AssertionError(hex(w))
  r=[v&0xffffffff for v in r];r[0]=0
  if pending:
   assert new is None
   typ,npc=pending
   if typ=='callback':
    assert r[4:7]==[1,2,0x2008]
    for reg in [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25,28,31]:r[reg]=0xdead0000+reg
    r[2]=custom;f=[0xbeef0000+i for i in range(32)];hi,lo,fcr=33,34,35;calls+=1
  pc,pending=npc,new
 else:raise AssertionError('loop')
 expected=before[:];permitted=set()
 if kind=='level':
  expected[17]=value if key==0x2006 else before[17];permitted={2}
 elif kind=='type':
  if 0x2101<=key<0x2116 and value>stamp:expected[17]=key-0x2100;expected[18]=value
  permitted={2}
 else:
  expected[16]=1 if native or custom else 0;expected[3]=17
  assert calls==(0 if native else 1)
 assert all(r[i]==expected[i] for i in range(32) if i not in permitted),[(i,hex(r[i]),hex(expected[i])) for i in range(32) if i not in permitted and r[i]!=expected[i]]
 assert f==fb and (hi,lo,fcr)==(10,11,12)
for key in (0,0x15c7,0x2006):
 for value in (1,7,12):run('level',key,value)
for key in (0x2100,0x210f,0x2115,0x2116,0x15ae):
 for stamp in (0,10,42):run('type',key,42,stamp)
for native in (0,1):
 for custom in (0,1):run('piercing',native=native,custom=custom)
print('assembled field Level/Type: unknown fallback, timestamp precedence, bounds; piercing: original branch/delay, native lookup ABI and GPR/FPU/HI/LO/FCR preservation PASS')
