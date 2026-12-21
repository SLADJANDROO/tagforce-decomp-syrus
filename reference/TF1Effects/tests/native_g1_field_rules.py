#!/usr/bin/env python3
"""Native field-rule queries composed into original6550 G1 admission."""
import native_g1_condition_cases as g
a=g.a;f=g.f
STATES=((0,0,0),(1,0,0),(1,2,0),(1,32,0),(1,0,1),(2,34,0),(0,0,1))

def configure(p,global_owner,states):
 a.setup();a.q.clear()
 # Imported catalog leaves remain explicit and deterministic by card ID.
 f.EXTRA_ENDPOINTS[0xFC150]=lambda uc,args:int(args[0]!=5533)
 f.EXTRA_ENDPOINTS[0xFC108]=lambda uc,args:2 if args[0]==5533 else 0
 for owner in (0,1):f.put(f.BASE+owner*0xFAC+0x14,0)
 mask=0
 for cid,owner,slot,state in zip((5248,5533,5515),(1-p,global_owner,1-p),(0,10,1),states):
  active,flags,masked=state
  a.q.field(owner,slot,cid,active,flags)
  mask|=masked<<(slot+owner*16)
 f.put(0x110448,mask)

def effective(state):
 active,flags,masked=state
 return bool(active & ~int(bool(flags&2)) & ~int(bool(flags&32))) and not masked

def rule_condition():
 a.enable(0xD8914,0xE0C90,0xE0F04,0xDF3F0)
 cases=0
 for p in (0,1):
  for owner in (0,1):
   for s0 in STATES:
    for s1 in STATES:
     for s2 in STATES:
      configure(p,owner,(s0,s1,s2))
      expected=int(not effective(s0) and (not effective(s1) or effective(s2)))
      assert a.call(0xD8914,(p,1-p))==expected,(p,owner,s0,s1,s2)
      assert 0xE0C90 in f.executed and 0xDF3F0 in f.executed
      assert not any(pc in (0xE0C90,0xE0F04,0xDF3F0) for pc,args in f.calls)
      cases+=1
 return cases

def field_admission():
 a.enable(0x1F324,0xE0B38,0x49E40,0x68FB8,0xD8914,
          0xE0C90,0xE0F04,0xDF3F0,0xB8C28,0xB8B58,0xB64DC,0xB88B4)
 f.EXTRA_ENDPOINTS[0xFC0F0]=lambda uc,args:22 if args[0]==4348 else 21
 cases=0
 for p in (0,1):
  for owner in (0,1):
   for kycoo in (0,1):
    for valley in (0,1):
     for commandant in (0,1):
      for count in (0,2):
       for key in (258,511):
        configure(p,owner,tuple((v,0,0) for v in (kycoo,valley,commandant)))
        a.actor(p,key=key,status=0x80)
        f.EXTRA_WRITE_RANGES+=((0x10D8E8,0x10E4EC),)
        f.put(0x10D8E8,3)
        gy=f.BASE+(1-p)*0xFAC
        f.put(gy+0x14,count)
        for i in range(count):f.put(gy+0x710+4*i,((258+i)<<23)|4348)
        expected=int(not kycoo and (not valley or commandant) and count>0)
        a.call(0x1F324,())
        assert f.word(0x10CE70)==expected,(p,owner,kycoo,valley,commandant,count,key)
        assert f.word(0x10D8E8)==3
        if expected:
         entry=bytes(f.u.mem_read(0x10C9E0,24))
         assert f.struct.unpack_from('<H',entry)[0]==6550
         assert entry[2]&1==p
         assert (f.struct.unpack_from('<H',entry,4)[0]>>6)&511==key
        assert not any(pc in (0xD8914,0xB8C28,0xE0C90,0xE0F04,0xDF3F0) for pc,args in f.calls)
        cases+=1
 return cases

def promotion():
 a.enable(0x1F324,0xE0B38,0x49E40,0x68FB8,0xD8914,
          0xE0C90,0xE0F04,0xDF3F0,0xB8C28,0xB8B58,0xB64DC,0xB88B4)
 f.EXTRA_ENDPOINTS[0xFC0F0]=lambda uc,args:22 if args[0]==4348 else 21
 cases=0
 for p in (0,1):
  for same_owner in (0,1):
   configure(p,0,((0,0,0),)*3)
   f.EXTRA_WRITE_RANGES+=((0x10D8E8,0x10E4EC),)
   f.put(0x10D8E8,0)
   for owner in (0,1):
    f.put(f.BASE+owner*0xFAC+0x14,1)
    f.put(f.BASE+owner*0xFAC+0x710,(258<<23)|4348)
   second=p if same_owner else 1-p
   for owner,slot,key in ((p,2,258),(second,3,511)):
    a.actor(owner,slot=slot,key=key,status=0x80);a.call(0x1F324,())
   assert f.word(0x10CE70)==2
   pending=bytes(f.u.mem_read(0x10C9E0,48))
   assert [pending[i*24+2]&1 for i in range(2)]==[p,second]
   assert [(f.struct.unpack_from('<H',pending,i*24+4)[0]>>6)&511 for i in range(2)]==[258,511]
   # Conditions can change after enqueue; this promotion copies admitted records.
   for owner in (0,1):a.q.field(owner,0,5248,1,0)
   assert a.call(0x4DE54,())==1
   assert f.word(0x10CE70)==0 and f.word(0x10CE60)==2
   assert bytes(f.u.mem_read(0x10CCE0,48))==pending
   assert 0xD8914 not in f.executed and 0x68FB8 not in f.executed
   cases+=1
 return cases

def slot4_stages():
 # Original selection/preparation callback; helpers below remain controlled.
 assert f.struct.unpack('<6I',f.u.mem_read(0x1072A4,24))==(6550,0xF15D0,0,0x68FB8,0,0xA5A54)
 a.enable(0xB8C28,0xB8B58,0xB64DC,0xB88B4)
 f.EXTRA_CODE_RANGES+=((0xA5A54,0xA5C48),)
 f.EXTRA_ENDPOINTS.update({0x4589C:0,0x470F0:0,0xA300C:0})
 ctx=0x201400;cases=0
 def init(p,phase):
  configure(p,0,((0,0,0),)*3)
  f.EXTRA_WRITE_RANGES+=((0x10D8E8,0x10E4EC),)
  f.EXTRA_ENDPOINTS[0xFC0F0]=lambda uc,args:22 if args[0]==4348 else 21
  data=bytearray(24);f.struct.pack_into('<H',data,0,6550);data[2]=p;data[6:8]=b'\xa5\xa5'
  f.u.mem_write(ctx,bytes(data));f.put(0x10CF98,phase);f.put(0x111CB4,0)
 for p in (0,1):
  for count in (0,1,2):
   for baseline in (0,3,511):
    init(p,0);f.put(0x10D8E8,baseline)
    gy=f.BASE+(1-p)*0xFAC;f.put(gy+0x14,count)
    for i in range(count):f.put(gy+0x710+4*i,((258+i)<<23)|4348)
    accepted=bool(count and baseline<511)
    assert a.call(0xA5A54,(ctx,))==int(not accepted)
    assert bytes(f.u.mem_read(ctx+6,2))==b'\0\0'
    assert f.word(0x10CF98)==int(accepted)
    assert f.word(0x111CB4)==int(accepted)
    assert f.word(0x10D8E8)==baseline
    cases+=1
  for ready in (0,1):
   init(p,1);f.put(0x111CB4,ready)
   assert a.call(0xA5A54,(ctx,))==int(not ready)
   calls=[args for pc,args in f.calls if pc==0x4589C]
   assert [args[:2] for args in calls]==([(p,0x56)] if ready else [])
   assert f.word(0x10CF98)==1+ready
   cases+=1
  init(p,2)
  assert a.call(0xA5A54,(ctx,))==0
  assert [args for pc,args in f.calls if pc==0x470F0]==[(p,0x2C,6550,0)]
  assert f.word(0x10CF98)==3
  cases+=1
  for count in (0,1,2):
   init(p,3);f.put(0x111CB4,count)
   values=[(1-p,0),(p,63)][:count]
   for i,(owner,index) in enumerate(values):f.put(0x201600+i*4,(owner<<13)|(index<<22))
   f.EXTRA_ENDPOINTS[0x47820]=lambda uc,args:0x201600+(args[0]-1)*4
   assert a.call(0xA5A54,(ctx,))==1
   assert [args[0] for pc,args in f.calls if pc==0x47820]==list(range(1,count+1))
   assert [args for pc,args in f.calls if pc==0xA300C]==[(ctx,owner,14,owner+2*index) for owner,index in values]
   cases+=1
 return cases
