#!/usr/bin/env python3
"""Original constructor/slot/identity/protocol tests; no game movement claim."""
import native_query_cases as q
f=q.f
enable=q.enable
call=q.call
ACTION=0x10D0A4

def setup():
 q.clear()
 for p in (0,1):f.u.mem_write(f.BASE+p*0xFAC,b'\0'*0xFAC)
 for addr in (0x110444,0x110448,0x10C5A0,0x10C5A4,0x10C5BC,0x10C5C0,0x10C664,0x10C678):f.put(addr,0)
 f.put(0x10C9D0,0)
 f.u.mem_write(ACTION,b'\0'*28)
 f.EXTRA_WRITE_RANGES=((ACTION,ACTION+28),(f.BASE,f.BASE+2*0xFAC),(0x10C9D0,0x10C9D4),(0x10C6D0,0x10C710),(0x111CAC,0x111CB0),(0x10D8CC,0x10D8D0))
 f.COPY_SIZES={24,28}

def slot_gate():
 enable(0xE2778);n=0
 for p in (0,1):
  for slot in range(5):
   for occupied in (0,1):
    for battling in (0,1):
     setup();q.field(p,slot,6092 if occupied else 0)
     f.put(0x110444,battling)
     f.put(0x10C5A0,p);f.put(0x10C5BC,slot);f.put(0x10C664,6092)
     assert call(0xE2AC4,(p,slot))==int(not occupied and not battling)
     n+=1
   # Other battling slot/player does not reserve this empty position.
   setup();f.put(0x110444,1);f.put(0x10C5A0,1-p);f.put(0x10C5BC,slot);f.put(0x10C664,6092)
   assert call(0xE2AC4,(p,slot))==1;n+=1
   # Native linked tag6 policy: active6126 record with destination bit blocks.
   for active in (0,1):
    for cid in (6126,5170,6092):
     setup();q.field(1-p,0,cid,active)
     f.put(f.BASE+(1-p)*0xFAC+0x3C,1<<(slot+16*p))
     q.record(1,(0<<8)|(1-p),6)
     f.u.mem_write(f.BASE+(1-p)*0xFAC+0x116,f.struct.pack('<H',1))
     f.snapshot_queries[(0xDF3F0,(1-p,0))]=cid
     assert call(0xE2AC4,(p,slot))==int(not active or cid==6092)
     n+=1
 return n

def slot_order():
 enable(0xE2778,0xE2D00);n=0
 order=[2,3,1,4,0]
 assert [f.word(0x10A430+i*4) for i in range(5)]==order
 for p in (0,1):
  for mask in range(32):
   setup()
   for i in range(5):q.field(p,i,6092 if mask&(1<<i) else 0)
   expected=next((i for i in order if not mask&(1<<i)),0xffffffff)
   assert call(0xE2D00,(p,))==expected
   n+=1
 return n

def locator():
 enable(0xDEA14);n=0
 for p in (0,1):
  for slot in range(11):
   for key in (0,258,511):
    setup();f.put(f.BASE+p*0xFAC+0x30+20*slot,f.descriptor(key))
    assert call(0xDEA14,(key,))==p|(slot<<8)
    n+=1
 for p in (0,1):
  for countoff,offset,zone in [(0x14,0x710,14),(0x1C,0xA80,15),(0x10,0x3A0,13),(0x18,0x620,12),(0xC,0x120,11)]:
   for index in (0,1,4):
    for key in (258,511):
     setup();f.put(f.BASE+p*0xFAC+countoff,index+1)
     for i in range(index+1):f.put(f.BASE+p*0xFAC+offset+4*i,f.descriptor(1+i))
     f.put(f.BASE+p*0xFAC+offset+4*index,f.descriptor(key))
     assert call(0xDEA14,(key,))==p|(zone<<8)|(index<<16)
     n+=1
 setup();assert call(0xDEA14,(257,))==0x1000;n+=1
 # Field precedence over Hand for duplicate synthetic physical keys.
 f.put(f.BASE+12,1);f.put(f.BASE+0x120,f.descriptor(258))
 f.put(f.BASE+0x30+80,f.descriptor(258))
 assert call(0xDEA14,(258,))==4<<8;n+=1
 # Zero-ID field excluded; counted off-field descriptors rely on count, not ID.
 setup();f.put(f.BASE+0x30,f.descriptor(258)&~8191)
 assert call(0xDEA14,(258,))==0x1000;n+=1
 f.put(f.BASE+12,1);f.put(f.BASE+0x120,f.descriptor(258)&~8191)
 assert call(0xDEA14,(258,))==11<<8;n+=1
 # Battle snapshots are a separate terminal fallback and need no nonzero ID.
 setup();assert call(0xDEA14,(0,))==0xffff0000;n+=1
 return n

def constructor():
 enable(0x21BE4,0xE2D00,0xE2778,0xDEA14,0xE0F04,0xDF3F0);n=0
 for p in (0,1):
  for countoff,offset,zone in [(12,0x120,11),(20,0x710,14)]:
   for forced in (0,1):
    for face in (0,1):
     for key in (258,511):
      for flags in (0,(6092<<16)|8):
       setup();f.put(f.BASE+p*0xFAC+countoff,1)
       pointer=f.BASE+p*0xFAC+offset;f.put(pointer,f.descriptor(key))
       if forced:q.field(1-p,4,4957)
       f.snapshot_queries[0x213DC]=0x12345678
       assert call(0x21BE4,(p,pointer,face,flags))==0x12345678
       assert (f.word(ACTION)&255)==p|(2<<1)|((face or forced)<<5)|(2<<6)
       assert (f.word(ACTION)>>8)&8191==6092
       assert (f.word(ACTION+2)>>7)&511==key
       assert f.word(ACTION+4)==flags|4|(32 if zone==14 else 0)
       assert f.u.mem_read(ACTION+8,2)==b'\0\0'
       assert f.u.mem_read(ACTION+23,1)[0]&7==3
       assert f.word(pointer)==f.descriptor(key)
       assert f.summons==[((p,pointer,face,flags),f.descriptor(key))]
       n+=1
  setup();pointer=f.BASE+p*0xFAC+0x120;f.put(pointer,f.descriptor(258))
  for i in range(5):q.field(p,i,6092)
  f.u.mem_write(ACTION,b'\xa5'*28)
  assert call(0x21BE4,(p,pointer,1,0))==0xffffffff
  assert bytes(f.u.mem_read(ACTION,28))==b'\xa5'*28 and 0x213DC not in f.executed
  n+=1
 return n

def origin_policy():
 enable(0x1D54C);setup()
 # These four constants are comparisons in the original leaf, not a plugin map.
 positive={6802,6644,5738,5496}
 for cid in range(8192):assert call(0x1D54C,(cid,))==int(cid in positive)
 return 8192

def flag_producer():
 enable(0xC0AF4,0xD7FD0);n=0
 for p in (0,1):
  for bit in (0,16,31):
   for previous in (0,1):
    for desired in (0,1):
     setup();addr=f.BASE+p*0xFAC+0x11C
     sentinel=0x55555555&~(1<<bit)
     f.put(addr,sentinel|(previous<<bit));f.put(f.BASE+(1-p)*0xFAC+0x11C,0x12345678)
     call(0xC0AF4,(p,bit,desired))
     assert f.word(addr)==sentinel|(desired<<bit)
     assert f.word(f.BASE+(1-p)*0xFAC+0x11C)==0x12345678
     commands=[a for pc,a in f.calls if pc==0xCD700]
     assert commands==([] if desired==previous else [(0x22|(p<<15),bit,desired,0)])
     # Exact repeated request is already applied and emits no duplicate command.
     call(0xC0AF4,(p,bit,desired))
     assert not f.calls and f.word(addr)==sentinel|(desired<<bit)
     n+=1
 return n

def submission():
 enable(0x213DC,0x1D54C,0xC0AF4,0xD7FD0);n=0
 for p in (0,1):
  for mode in (0,1,2):
   for origin in (6092,6802):
    for outcome in (0,1):
     setup();f.put(0x10C088+4*p,mode)
     f.u.mem_write(ACTION,b'\xa5'*28)
     f.u.mem_write(ACTION,bytes([p]));f.u.mem_write(ACTION+4,f.struct.pack('<HH',4,origin))
     f.u.mem_write(ACTION+8,b'\0\0');f.u.mem_write(0x10C9D0,b'\xaa')
     f.snapshot_queries[0xEFA80]=outcome
     call(0x213DC,())
     assert f.u.mem_read(ACTION+24,4)==b'\0'*4
     assert f.u.mem_read(ACTION+22,1)[0]&0xC0==(0xC0 if mode==2 else 0x40)
     side=p^int(origin==6802)
     assert f.word(f.BASE+side*0xFAC+0x11C)&0x10000
     assert not f.word(f.BASE+(1-side)*0xFAC+0x11C)&0x10000
     if mode==2:
      assert f.protocol_packets==[((0x15,0xffffffff),bytes(f.u.mem_read(ACTION,28)))]
      assert f.u.mem_read(0x10C9D0,1)==b'\xa8'
     else:assert not f.protocol_packets and f.u.mem_read(0x10C9D0,1)==b'\xaa'
     n+=1
 # Target identities are snapshotted from live field records at submission.
 for p in (0,1):
  setup();f.u.mem_write(ACTION,bytes([p]));f.u.mem_write(ACTION+8,b'\x02\0')
  f.u.mem_write(ACTION+16,f.struct.pack('<HH',0|(4<<8),1|(0<<8)))
  f.put(f.BASE+0x30+80,f.descriptor(258));f.put(f.BASE+0xFAC+0x30,f.descriptor(511))
  call(0x213DC,())
  assert f.u.mem_read(ACTION+10,4)==f.struct.pack('<HH',258,511)
  n+=1
 return n

def receive15():
 n=0
 assert f.word(0x10A5D0+0x15*4)==0xEFC64
 assert f.word(0x10A5D0+0x16*4)==0xEFC8C
 for command in (0x15,0x16):
  for flags in (0,0x40,0x80,0xff):
   for seed in (0,0x5a):
    setup();payload=bytearray([seed]*28);payload[22]=flags
    f.protocol_input=f.struct.pack('<H',command)+payload
    f.protocol_read_length=None;f.put(0x10C9D0,0)
    assert call(0xEFB1C,())==1
    expected=payload[:]
    if command==0x15:
     expected[24:28]=b'\0'*4;expected[22]|=0xc0
    assert bytes(f.u.mem_read(ACTION,28))==expected,(command,flags,seed,bytes(f.u.mem_read(ACTION,28)).hex(),expected.hex(),f.calls)
    assert 0xEFC64 in f.executed if command==0x15 else 0xEFC8C in f.executed
    n+=1
 # The original receiver checks nonzero length, not minimum payload size.
 setup();f.protocol_input=f.struct.pack('<H',0x15);f.protocol_read_length=2
 assert call(0xEFB1C,())==1
 expected=bytearray(b'\xa5'*28);expected[22]|=0xc0;expected[24:28]=b'\0'*4
 assert bytes(f.u.mem_read(ACTION,28))==expected
 n+=1
 # Global receive-block bit prevents read/copy altogether.
 setup();f.put(0x10C9D0,1);f.protocol_input=f.struct.pack('<H',0x15)+b'\xff'*28
 f.protocol_read_length=None
 assert call(0xEFB1C,())==1 and not f.calls
 assert bytes(f.u.mem_read(ACTION,28))==b'\0'*28
 n+=1
 return n

def flag_consumer():
 n=0
 assert f.word(0x10A21C+0x22*4)==0xCDB1C
 assert f.word(0xCDB1C)==0x0C035754
 for p in (0,1):
  for bit in (0,16,31,32):
   for desired in (0,1,2):
    for previous in (0,1):
     setup();actual=bit&31;addr=f.BASE+p*0xFAC+0x11C
     sentinel=0x55555555&~(1<<actual);f.put(addr,sentinel|(previous<<actual))
     f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x22|(p<<15),bit,desired,0))
     call(0xCD8C4,())
     expected=sentinel|(int(desired!=0)<<actual)
     assert f.word(addr)==expected and 0xD5D50 in f.executed
     assert [a for pc,a in f.calls if pc==0xF7588]==[(0x24,0,0,0)]
     call(0xCD8C4,())
     assert f.word(addr)==expected
     assert [a for pc,a in f.calls if pc==0xF7588]==[(0x24,0,0,0)]
     n+=1
 setup();f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0xfff,16,1,0));f.put(0x10D8CC,1)
 call(0xCD8C4,())
 assert f.word(0x10D8CC)==0 and 0xD5D50 not in f.executed
 assert f.word(f.BASE+0x11C)==0;n+=1
 return n

def integrated_constructor():
 enable(*q.ALL_HELPERS,0x21BE4,0xE2D00,0xE2778,0xDEA14,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
 f.DEPENDENCY_LEVEL=4
 # One accepted constructor per independent case: no assertion that the
 # mocked busy barrier consumes a previously pending action.
 f.PREPARE_CHOICES=((1,0),(0,1),(0,0));checked=0
 def check(p,kept):
  nonlocal checked
  if kept:
   assert f.u.mem_read(ACTION+22,1)[0]&0xc0==0x40
   assert (f.word(ACTION+2)>>7)&511==kept[0]
   assert (f.word(ACTION)>>8)&8191==6092
   assert f.word(f.BASE+p*0xFAC+0x11C)&0x10000
   assert all(pc in f.executed for pc in (0x219D8,0xE2D00,0xDEA14,0x213DC))
  else:assert bytes(f.u.mem_read(ACTION,28))==b'\0'*28
  # Native frame pump has returned0, but its distinct action record is pending.
  checked+=1
 assert f.run_cases('complete',outer_pump=True,case_setup=setup,case_check=check)==48
 assert checked==48
 n=48
 for p in (0,1):
  for origin in (6092,6802):
   for zone,countoff,offset in [(11,12,0x120),(14,20,0x710)]:
    for key in (258,511):
     setup();f.put(0x10C088+4*p,2);f.put(f.BASE+p*0xFAC+countoff,1)
     pointer=f.BASE+p*0xFAC+offset;f.put(pointer,f.descriptor(key))
     call(0x21BE4,(p,pointer,1,origin<<16))
     assert len(f.protocol_packets)==1
     args,payload=f.protocol_packets[0];assert args==(0x15,0xffffffff)
     assert len(payload)==28
     # Controlled delivery into the native receiver, not actual network I/O.
     f.protocol_input=f.struct.pack('<H',0x15)+payload;f.protocol_read_length=None
     f.u.mem_write(ACTION,b'\0'*28)
     assert call(0xEFB1C,())==1
     assert bytes(f.u.mem_read(ACTION,28))==payload
     assert (f.word(ACTION+2)>>7)&511==key
     assert f.word(pointer)==f.descriptor(key)
     n+=1
 return n
