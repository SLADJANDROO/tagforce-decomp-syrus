#!/usr/bin/env python3
"""Original command29 source-index/reorder/consumer and FIFO composition."""
import native_g1_selection_cases as s
r=s.r;a=s.a;f=s.f
f.EXTRA_CODE_RANGES+=((0xDEFA0,0xDF088),(0xE91C0,0xE93F0),(0xD1D80,0xD203C))
ZONES={14:(0x14,0x710,0xDEFA0,0xE91C0),15:(0x1C,0xA80,0xDF014,0xE92B4)}

def init(p,zone,count):
 s.init();a.enable(0xDE650,0xDE644)
 f.EXTRA_WRITE_RANGES+=((0x10CE74,0x10CF78),)
 off,arr,lookup,reorder=ZONES[zone];base=f.BASE+p*0xFAC
 values=[4348|((i&1)<<13)|((i+1)<<22) for i in range(count)]
 f.put(base+off,count)
 for i,v in enumerate(values):
  f.put(base+arr+4*i,v)
  if zone==15:f.u.mem_write(base+0xDF0+2*i,f.struct.pack('<H',0x80+i))
 return base,values

def key(v):return ((v>>13)&1)+2*((v>>22)&255)

def index_queries():
 cases=0
 for p in (0,1):
  for zone,(off,arr,lookup,reorder) in ZONES.items():
   for count in (0,1,2,5):
    for target in range(count+1):
     base,values=init(p,zone,count)
     k=key(values[target]) if target<count else 127
     assert a.call(lookup,(p,k))==(target if target<count else 0xffffffff)
     cases+=1
   # High identity bits remain distinct; cover the full 9-bit reference.
   base,values=init(p,zone,2)
   values=[4348|(p<<13)|(1<<22),4348|(p<<13)|(1<<22)|(1<<29)]
   for i,v in enumerate(values):f.put(base+arr+4*i,v)
   assert values[0]!=values[1] and key(values[0])!=key(values[1])
   assert a.call(lookup,(p,key(values[0])))==0
   assert a.call(lookup,(p,key(values[0])+256))==1
   cases+=1
 return cases

def reorder_arrays():
 cases=0
 for p in (0,1):
  for zone,(off,arr,lookup,reorder) in ZONES.items():
   for count in (0,1,2,5):
    for target in range(count+1):
     base,values=init(p,zone,count);k=key(values[target]) if target<count else 127
     a.call(reorder,(p,k))
     order=list(range(count))
     if target<count:order.append(order.pop(target))
     assert f.word(base+off)==count
     assert [f.word(base+arr+4*i) for i in range(count)]==[values[i] for i in order]
     if zone==15:
      assert [f.struct.unpack('<H',f.u.mem_read(base+0xDF0+2*i,2))[0] for i in range(count)]==[0x80+i for i in order]
     cases+=1
 return cases

def active_packet(p,zone,k,rank):
 f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x29|(p<<15),zone,k,rank))
 f.put(0x10D8CC,1);f.put(0x10D8D0,0)

def consumer():
 a.enable(0xDEFA0,0xDF014,0xE91C0,0xE92B4)
 cases=0
 for p in (0,1):
  for zone,(off,arr,lookup,reorder) in ZONES.items():
   for target in (0,1,2):
    for rank in (1,6):
     base,values=init(p,zone,2);k=key(values[target]) if target<2 else 127
     active_packet(p,zone,k,rank);f.put(0x10CE74,127)
     f.u.mem_write(f.BASE+0x1F6D+4*k,b'\x60')
     a.call(0xD1D80,())
     expected=values[::-1] if target==0 else values
     assert [f.word(base+arr+4*i) for i in range(2)]==expected
     assert f.word(base+off)==2 and f.word(0x10D8D0)==1
     assert [args for pc,args in f.calls if pc==0xF7588]==([(0x16,p,zone,k)] if target!=1 else [])
     f.snapshot_queries[0xF75D0]=1
     a.call(0xD1D80,());assert f.word(0x10D8D0)==1 and f.word(0x10CE74)==127
     f.snapshot_queries[0xF75D0]=0
     a.call(0xD1D80,());assert f.word(0x10D8D0)==2
     assert f.word(0x10CE74)==(0 if rank>=6 else 127)
     if rank>=6:
      packed=f.struct.unpack('<H',f.u.mem_read(0x10CE78+127*2,2))[0]
      assert packed==p|(zone<<1)|(k<<5)|(3<<14)
     f.snapshot_queries[0xF75D0]=1
     a.call(0xD1D80,());assert f.word(0x10D8CC)==1
     f.snapshot_queries[0xF75D0]=0
     a.call(0xD1D80,());assert f.word(0x10D8CC)==0
     assert [f.word(base+arr+4*i) for i in range(2)]==expected
     cases+=1
 return cases

def command28_consumer():
 a.enable(0xCD8C4,0xD1BB8,0xDEFA0,0xDF014,0xE91C0,0xE92B4)
 f.EXTRA_CODE_RANGES+=((0xD1BB8,0xD1D80),)
 assert f.word(0x10A21C+0x28*4)==0xCDB7C
 cases=0
 for player in (0,1):
  for zone,(count_offset,array,_,_) in ZONES.items():
   for index in (0,1,None):
    base,values=init(player,zone,2)
    reference=key(values[index]) if index is not None else 127
    active_packet(player,zone,reference,0)
    f.u.mem_write(0x10D0C0,f.struct.pack('<H',0x28|(player<<15)))
    a.call(0xCD8C4,())
    expected=values[::-1] if index==0 else values
    assert [f.word(base+array+4*i) for i in range(2)]==expected
    assert f.word(base+count_offset)==2 and f.word(0x10D8D0)==1
    # A missing key takes the UI branch, even though no descriptor moves.
    assert [args for pc,args in f.calls if pc==0xF7588]==(
     [(0x16,player,zone,reference)] if index!=1 else [])
    if zone==15:
     expected_metadata=[0x81,0x80] if index==0 else [0x80,0x81]
     assert list(f.struct.unpack('<2H',f.u.mem_read(base+0xDF0,4)))==expected_metadata
    f.snapshot_queries[0xF75D0]=1
    a.call(0xCD8C4,())
    assert f.word(0x10D8D0)==1 and f.word(0x10D8CC)==1
    f.snapshot_queries[0xF75D0]=0
    a.call(0xCD8C4,())
    assert f.word(0x10D8D0)==2
    a.call(0xCD8C4,())
    assert f.word(0x10D8CC)==0
    assert [f.word(base+array+4*i) for i in range(2)]==expected
    cases+=1
 return cases

def fifo_selection():
 a.enable(0x47820,0xA300C,0xA2E18,0xC45C8,0xCD700,
          0xD1D80,0xDEFA0,0xDF014,0xE91C0,0xE92B4)
 assert f.word(0x10A21C+0x29*4)==0xCDB8C
 cases=0
 for context_owner in (0,1):
  for reverse in (0,1):
   for count in (1,2,5):
    p=1-context_owner;base,values=init(p,14,count)
    values=[4348|(p<<13)|((i+1)<<22) for i in range(count)]
    for i,v in enumerate(values):f.put(base+0x710+4*i,v)
    f.u.mem_write(s.CTX,f.struct.pack('<H',6550)+bytes([context_owner])+b'\0'*21)
    f.put(0x10CF98,3);f.put(0x111CB4,count);f.put(0x10D8E8,count)
    order=list(range(count))
    if reverse:order.reverse()
    for i,v in enumerate(values):
     f.put(0x10D8EC+4*i,v)
     rank=order.index(i)+1
     f.u.mem_write(0x10E0EC+2*i,f.struct.pack('<H',(rank<<8)|14))
    assert a.call(0xA5A54,(s.CTX,))==1
    assert f.word(0x10D8C8)==count
    f.snapshot_queries[0xF75D0]=1
    assert a.call(0xCE07C,())==1
    assert [f.word(base+0x710+4*i) for i in range(count)]==values
    f.snapshot_queries[0xF75D0]=0
    a.drain()
    assert f.word(base+0x14)==count
    assert [f.word(base+0x710+4*i) for i in range(count)]==[values[i] for i in order]
    snapshot=bytes(f.u.mem_read(base+0x710,4*count))
    for i in range(3):assert a.call(0xCE07C,())==0
    assert bytes(f.u.mem_read(base+0x710,4*count))==snapshot
    cases+=1
 return cases
