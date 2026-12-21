#!/usr/bin/env python3
"""Original EU selection getters and operand/request construction; no UI proof."""
import native_g1_field_rules as r
a=r.a;f=r.f
f.EXTRA_CODE_RANGES+=((0x47820,0x47884),(0xA300C,0xA30AC),(0xA2E18,0xA2EAC),
                      (0xC45C8,0xC45F0),(0x470F0,0x47280),(0xB8BC8,0xB8C28),
                      (0xA5A54,0xA5C48))
CTX=0x201400

def init():
 a.setup();f.EXTRA_WRITE_RANGES+=((0x10D8DC,0x10E4EC),)
 f.u.mem_write(0x10D8DC,b'\0'*(0x10E4EC-0x10D8DC))
 f.u.mem_write(CTX,b'\0'*40)

def getter():
 cases=0
 for count in (0,1,2,5,511):
  for pattern in (0,1,2):
   for ordinal in (0,1,2,255,256,65535):
    init();f.put(0x10D8E8,count);ranks=[]
    for i in range(count):
     rank=(i%255+1) if pattern==0 else (1 if pattern==1 else 0)
     ranks.append(rank)
     f.put(0x10D8EC+4*i,0x12340000+i)
     f.u.mem_write(0x10E0EC+2*i,f.struct.pack('<H',(rank<<8)|14))
    index=ranks.index(ordinal) if ordinal in ranks else count
    assert a.call(0x47820,(ordinal,))==0x10D8EC+4*index
    cases+=1
 return cases

def operand():
 a.enable(0xA2E18,0xC45C8)
 cases=0
 for p in (0,1):
  for count in (0,1,4,5,6,255):
   for key in (0,1,258,511,512,65535):
    for zone in (14,30):
     init();f.u.mem_write(CTX+6,bytes([count,0]));f.put(0x10CE74,0x12345678)
     a.call(0xA300C,(CTX,p,zone,key))
     assert f.u.mem_read(CTX+6,1)[0]==(count+1)&255
     assert f.u.mem_read(CTX+7,1)[0]==int(count<5)
     if count<5:
      packed=f.struct.unpack('<H',f.u.mem_read(CTX+8,2))[0]
      assert packed==(p|((zone&15)<<1)|((key&511)<<5))
     if count==5:assert f.struct.unpack('<H',f.u.mem_read(CTX+18,2))[0]==0x5678
     packets=[args for pc,args in f.calls if pc==0xCD700]
     assert packets==[((0x8000 if p else 0)|0x29,zone&65535,key&65535,count+1)]
     cases+=1
 return cases

def stage3():
 a.enable(0xA300C,0xA2E18,0xC45C8,0xCD700)
 f.EXTRA_ENDPOINTS[0x47820]=0 # Native code, not this controlled endpoint.
 a.enable(0x47820)
 cases=0
 for p in (0,1):
  for reverse in (0,1):
   for count in (0,1,2,5):
    init();f.put(0x10CF98,3);f.put(0x111CB4,count);f.put(0x10D8E8,count)
    f.u.mem_write(CTX,f.struct.pack('<H',6550)+bytes([p])+b'\0'*21)
    values=[((1-p if i%2==0 else p)<<13)|((i+1)<<22)|4348 for i in range(count)]
    ranks=list(range(1,count+1))
    if reverse:ranks.reverse()
    for i,(v,rank) in enumerate(zip(values,ranks)):
     f.put(0x10D8EC+4*i,v)
     f.u.mem_write(0x10E0EC+2*i,f.struct.pack('<H',(rank<<8)|14))
    assert a.call(0xA5A54,(CTX,))==1
    assert f.word(0x10D8C8)==count
    assert f.u.mem_read(CTX+6,1)[0]==count and f.u.mem_read(CTX+7,1)[0]==count
    for i in range(count):
     source=ranks.index(i+1);v=values[source];owner=(v>>13)&1;key=owner+2*((v>>22)&255)
     packet=f.struct.unpack('<4H',f.u.mem_read(0x10D0C8+8*i,8))
     assert packet==((owner<<15)|0x29,14,key,i+1),(p,reverse,count,i,packet)
     packed=f.struct.unpack('<H',f.u.mem_read(CTX+8+2*i,2))[0]
     assert packed==owner|(14<<1)|(key<<5)
    cases+=1
 return cases

def initializer():
 a.enable(0xB8BC8,0xB8B58,0xB64DC,0xB88B4)
 f.EXTRA_ENDPOINTS.update({0x47280:0xAB,0x5B6C:0})
 f.EXTRA_ENDPOINTS[0xFC0F0]=lambda uc,args:22 if args[0]==4348 else 21
 cases=0
 for p in (0,1):
  for count in (0,1,5):
   for local_route in (0,1):
    init();f.ZERO_SIZES|={512,256}
    f.put(0x10C088+4*p,local_route)
    f.put(0x10D8E8,3)
    gy=f.BASE+(1-p)*0xFAC;f.put(gy+0x14,count)
    values=[((258+i)<<23)|4348 for i in range(count)]
    for i,v in enumerate(values):f.put(gy+0x710+4*i,v)
    a.call(0x470F0,(p,0x2C,6550,0))
    assert (f.word(0x10D8DC),f.word(0x10D8E0),f.word(0x10D8E4))==(p,0x2C,0)
    assert f.word(0x10D8E8)==count
    assert [f.word(0x10D8EC+4*i) for i in range(count)]==values
    for i in range(count):assert f.struct.unpack('<H',f.u.mem_read(0x10E0EC+2*i,2))[0]==14
    if local_route:
     assert [args for pc,args in f.calls if pc==0x5B6C]==[(p,6550,0,0xAB)]
     assert not any(pc==0xF7588 for pc,args in f.calls)
    else:assert [args for pc,args in f.calls if pc==0xF7588]==[(0x32,p,0x2C,0)]
    cases+=1
 return cases
