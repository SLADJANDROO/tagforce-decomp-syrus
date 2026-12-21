#!/usr/bin/env python3
"""Execute emitted bridges (delay slots, volatile clobbers, HI/LO, native paths)."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parent.parent
ledger=json.loads((root/'research/advanced_battle_templates.json').read_text())
inc=(root/'src/tf1_battle_templates.inc').read_text()
misses=[0x43c50,0x449a4,0xe4cf4,0xe5ebc,0x34bc0,0xe69e4,0xe4ce8,0xe74b4,0xe4cdc,0xe749c,0xe4cd0,0xe5eb0,0x34bb4,0xe69d8,0xe7490]
hits=[0x43e18,0x44b6c,0xe4d14,0xe5ee8,0x34c70,0xe6a10,0xe4d30,0xe74bc,0xe4df0,0xe74bc,0xe4df0,0xe5f28,0x34c70,0xe6a14,0xe74c0]
vanilla=[0x43e18,0x44b6c,0xe4d18,0xe5eec,0x34c70,0xe6a10,0xe4d30,0xe74bc,0xe4d58,0xe74bc,0xe4d80,0xe5f28,0x34c70,0xe6a14,0xe74c0]
volatile=[1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25]
def execute(t,index,custom,intrinsic=False,used=0,marker=-1):
 words=t['words'];name=t['name'];family=name.split('_')[0]
 card={'protect':0x1770,'each':0x1958,'equip':0x186c,'gy':0x19c1,'cap':0x1a4e}[family] if intrinsic else 0x1234
 r=[(i*0x1020304+0x777)&0xffffffff for i in range(32)];r[0]=0;r[2]=card;r[29]=0x300000
 if 'count' in name:r[19]=0;r[18]=2
 elif 'target' in name:r[21]=0;r[20]=2;r[16]=card
 elif 'history' in name:r[16]=0;r[18]=card
 elif 'direct' in name:r[17]=0;r[16]=2;r[18]=0x220000
 elif 'record' in name:r[17]=0;r[16]=2
 elif name=='protect_a':r[20]=0
 else:r[19]=0
 before=r[:];mem={0x10c5bc:2,0x10c5c0:2,0x220000:0x123456};hi,lo=0xdeadbeef,0x12abcdef
 pc,pending=0,None
 for step in range(2000):
  if pc>=len(words)*4:
   if pc in (0xdadc0,0xdb098,0xdad10,0xe950c):
    if pc==0xdadc0:answer=int(custom)
    elif pc==0xdb098:answer=(3 if custom else -1) if r[6]==0x6010 else marker
    elif pc==0xdad10:answer=used
    else:answer=1
    back=r[31]
    for reg in volatile:r[reg]=(0xdead0000+reg)&0xffffffff
    r[2]=answer&0xffffffff;hi=0x44444444;lo=0x55555555;pc=back;continue
   assert r[29]==before[29],name+' stack'
   if not(custom and name in ('gy_count','cap_count')):
    assert (hi,lo)==(0xdeadbeef,0x12abcdef),name+' HI/LO'
    for reg in (1,8,9,10,11,12,13,14,15,24,25,31):assert r[reg]==before[reg],(name,reg,hex(r[reg]))
   return pc,r
  assert pc%4==0
  w=words[pc//4];op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31;sh=w>>6&31;fn=w&63;imm=w&65535;simm=imm if imm<32768 else imm-65536
  new=None;nextpc=pc+4
  if op==0:
   if fn==0:r[rd]=r[rt]<<sh
   elif fn==2:r[rd]=r[rt]>>sh
   elif fn==3:r[rd]=(r[rt] if r[rt]<0x80000000 else r[rt]-0x100000000)>>sh
   elif fn==0x21:r[rd]=r[rs]+r[rt]
   elif fn==0x2a:r[rd]=int((r[rs] if r[rs]<0x80000000 else r[rs]-0x100000000)<(r[rt] if r[rt]<0x80000000 else r[rt]-0x100000000))
   elif fn==0x10:r[rd]=hi
   elif fn==0x12:r[rd]=lo
   elif fn==0x11:hi=r[rs]
   elif fn==0x13:lo=r[rs]
   else:raise AssertionError(hex(w))
  elif op==9:r[rt]=r[rs]+simm
  elif op==13:r[rt]=r[rs]|imm
  elif op==14:r[rt]=r[rs]^imm
  elif op==15:r[rt]=imm<<16
  elif op in (35,37):r[rt]=mem[(r[rs]+simm)&0xffffffff] & (65535 if op==37 else 0xffffffff)
  elif op==43:mem[(r[rs]+simm)&0xffffffff]=r[rt]
  elif op in (4,5):new=pc+4+4*simm if ((r[rs]==r[rt]) if op==4 else (r[rs]!=r[rt])) else pc+8
  elif op in (2,3):
   if op==3:r[31]=pc+8
   new=(w&0x3ffffff)<<2
  else:raise AssertionError(hex(w))
  r=[x&0xffffffff for x in r];r[0]=0
  if pending is not None:assert new is None;nextpc=pending
  pc,pending=nextpc,new
 raise AssertionError('loop '+name)
for i,t in enumerate(ledger['templates']):
 raw=re.search(r'code_'+t['name']+r'\[\].*?=\{([^}]+)',inc).group(1)
 assert [int(w.strip().rstrip('u'),16) for w in raw.split(',')]==t['words']
 assert execute(t,i,False)[0]==misses[i],t['name']+' miss'
 assert execute(t,i,False,True)[0]==vanilla[i],t['name']+' vanilla'
 dest,r=execute(t,i,True);assert dest==hits[i],t['name']+' custom'
 if t['name'] in ('gy_count','cap_count'):
  assert r[2]==0
  assert execute(t,i,True,used=5)[1][2]==1
 if t['name']=='cap_count':assert execute(t,i,True,marker=0)[1][2]==1
print('15 emitted battle bridges: native misses/hits, custom admission, count caps, delay slots, volatile registers and HI/LO PASS')
