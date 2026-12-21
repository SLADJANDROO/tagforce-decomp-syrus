#!/usr/bin/env python3
"""Original EU G1 condition queries; imported classification remains controlled."""
import native_after_move_cases as a
f=a.f
f.EXTRA_CODE_RANGES+=((0xD8914,0xD898C),(0xB8B58,0xB8BC8),(0xB8C28,0xB8C9C),
                       (0xB64DC,0xB6574),(0xB88B4,0xB8B58))

def side_gate():
 a.enable(0xD8914)
 cases=0
 for p in (0,1):
  for first in (0,1):
   for global_rule in (0,1):
    for final in (0,1):
     a.setup()
     f.snapshot_queries[(0xE0C90,(1-p,5248,-1 & 0xffffffff))]=first
     f.snapshot_queries[(0xE0F04,5533)]=global_rule
     f.snapshot_queries[(0xE0C90,(1-p,5515,-1 & 0xffffffff))]=final
     assert a.call(0xD8914,(p,1-p))==int(not first and (not global_rule or final))
     seen=[(pc,args[:3]) for pc,args in f.calls if pc in (0xE0C90,0xE0F04)]
     assert seen[0]==(0xE0C90,(1-p,5248,0xffffffff)),seen
     assert sum(pc==0xE0F04 for pc,args in seen)==int(not first)
     assert sum(pc==0xE0C90 for pc,args in seen)==1+int(not first and global_rule)
     cases+=1
 return cases

def lookup():
 a.enable(0xB8B58)
 rows=[f.word(0x10B018+8*i) for i in range(364)]
 assert rows==sorted(set(rows))
 assert rows[306]==6550 and f.word(0x10B01C+8*306)==0xB64DC
 count=0
 # Index364 is an original sentinel row,not a normal catalog entry.
 assert f.word(0x10B018+364*8)==65535 and f.word(0x10B01C+364*8)==0xB87A0
 for cid in rows+[0,65535]:
  a.setup();result=a.call(0xB8B58,(cid,))
  assert result==(rows.index(cid) if cid in rows else (364 if cid==65535 else 0xffffffff)),(cid,result)
  count+=1
 return count

def candidates():
 a.enable(0xB8C28,0xB8B58,0xB64DC,0xB88B4)
 cases=0
 for p in (0,1):
  for count in (0,1,2,5):
   for pattern in (0,1,2):
    for baseline in (0,3,510,511):
     a.setup();f.EXTRA_WRITE_RANGES+=((0x10D8E8,0x10E4EC),)
     f.put(0x10D8E8,baseline)
     # Same printed ID, distinct full descriptors; opposite player's GY only.
     values=[((258+i)<<23) | (6093 if pattern==2 and i%2 else 6092) for i in range(count)]
     opponent=f.BASE+(1-p)*0xFAC
     f.put(opponent+0x14,count)
     for i,v in enumerate(values):f.put(opponent+0x710+4*i,v)
     f.put(f.BASE+p*0xFAC+0x14,1);f.put(f.BASE+p*0xFAC+0x710,6550)
     # Deterministic ID classification; equal IDs always receive equal answers.
     seen=[]
     def classify(uc,args):
      seen.append(args[0]);return 22 if pattern==1 or (pattern==2 and args[0]==6092) else 21
     f.EXTRA_ENDPOINTS[0xFC0F0]=classify
     selected=[v for i,v in enumerate(values) if pattern==1 or (pattern==2 and i%2==0)]
     expected=min(len(selected),511-baseline)
     assert a.call(0xB8C28,(p,6550,0))==expected,(p,count,pattern,baseline)
     assert seen==[v&8191 for v in values]
     assert f.word(0x10D8E8)==baseline
     # Native appender writes at index511 even when the count saturates.
     for i,v in enumerate(selected):
      target=min(baseline+i,511)
      if i+1<len(selected) and baseline+i>=511:continue
      assert f.word(0x10D8EC+target*4)==v
      assert f.struct.unpack('<H',f.u.mem_read(0x10E0EC+target*2,2))[0]==14
     cases+=1
 return cases


def admission():
 a.enable(0x1F324,0xE0B38,0x49E40,0x68FB8,0xD8914,
          0xB8C28,0xB8B58,0xB64DC,0xB88B4)
 cases=0
 for p in (0,1):
  for first in (0,1):
   for global_rule in (0,1):
    for final in (0,1):
     for count in (0,2):
      for category in (21,22):
       a.setup();a.actor(p,key=258,status=0x80)
       f.EXTRA_WRITE_RANGES+=((0x10D8E8,0x10E4EC),)
       f.put(0x10D8E8,3)
       for owner in (0,1):f.put(f.BASE+owner*0xFAC+0x14,0)
       opponent=f.BASE+(1-p)*0xFAC
       f.put(opponent+0x14,count)
       for i in range(count):f.put(opponent+0x710+4*i,((258+i)<<23)|6092)
       f.snapshot_queries[(0xE0C90,(1-p,5248,0xffffffff))]=first
       f.snapshot_queries[(0xE0F04,5533)]=global_rule
       f.snapshot_queries[(0xE0C90,(1-p,5515,0xffffffff))]=final
       f.EXTRA_ENDPOINTS[0xFC0F0]=category
       expected=int(not first and (not global_rule or final) and count>0 and category==22)
       a.call(0x1F324,())
       assert f.word(0x10CE70)==expected,(p,first,global_rule,final,count,category)
       assert f.word(0x10D8E8)==3
       if expected:
        assert (f.struct.unpack('<H',f.u.mem_read(0x10C9E4,2))[0]>>6)&511==258
       assert 0xD8914 in f.executed
       cases+=1
 return cases
