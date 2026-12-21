#!/usr/bin/env python3
"""Focused tests of original EU state queries; imported DB predicates stay controlled."""
import native_draw_completion_fixture as f

def enable(*addresses):
 f.NATIVE_HELPERS.update(addresses)

def clear():
 f.snapshot_queries.clear();f.monster=1;f.category=0
 f.put(0x110448,0)
 for p in (0,1):
  f.u.mem_write(f.BASE+p*0xFAC+0x30,b'\0'*(12*20))
  f.put(f.BASE+p*0xFAC+12,0)

def field(p,slot,cid,active=1,flags=0):
 addr=f.BASE+p*0xFAC+0x30+20*slot
 data=bytearray(20);f.struct.pack_into('<H',data,0,cid)
 f.struct.pack_into('<H',data,8,active);f.struct.pack_into('<I',data,16,flags)
 f.u.mem_write(addr,bytes(data))
 f.snapshot_queries[(0xDF3F0,(p,slot))]=cid&8191

def call(pc,args):
 f.executed.clear()
 result=f.invoke(pc,args)
 assert pc+4 in f.executed,hex(pc)
 return result

def global_count():
 enable(0xE0F04);n=0
 for monster,category,slots in [(1,0,range(5)),(0,0,range(5,10)),(0,2,[10])]:
  for p in (0,1):
   for slot in slots:
    for active in (0,1,2):
     for flags in (0,2,32,34):
      for masked in (0,1):
       clear();f.monster=monster;f.category=category
       field(p,slot,5533,active,flags)
       f.put(0x110448,masked<<(slot+16*p))
       expected=int(bool(active&~int(bool(flags&2))&~int(bool(flags&32))) and not masked)
       assert call(0xE0F04,(5533,))==expected,(monster,category,p,slot,active,flags,masked)
       n+=1
 # Both players and two copies count separately; inactive/mismatching records don't.
 clear();field(0,0,5533);field(1,4,5533)
 assert call(0xE0F04,(5533,))==2
 assert call(0xE0F04,(5534,))==0
 return n+2

def field_index():
 enable(0xE0988);n=0
 for p in (0,1):
  for slot in range(5,11):
   for active in (0,1,2):
    clear();field(p,slot,5271,active,34)
    f.put(0x110448,0xffffffff)
    assert call(0xE0988,(p,5271))==(slot if active else 0xffffffff)
    assert call(0xE0988,(1-p,5271))==0xffffffff
    n+=2
 clear();field(0,5,5271);field(0,10,5271)
 assert call(0xE0988,(0,5271))==5
 field(0,5,5271,0)
 assert call(0xE0988,(0,5271))==10
 # Slot4 is outside this search even with an active matching record.
 clear();field(0,4,5271)
 assert call(0xE0988,(0,5271))==0xffffffff
 return n+3

def player_count():
 enable(0xE0C90);n=0
 for monster,category,slots in [(1,0,range(5)),(0,0,range(5,10)),(0,2,[10])]:
  for p in (0,1):
   for slot in slots:
    for excluded in (-1,slot):
     for active,flags,mask in [(1,0,0),(0,0,0),(1,2,0),(1,32,0),(1,0,1),(2,34,0)]:
      clear();f.monster=monster;f.category=category
      field(p,slot,5224,active,flags);f.put(0x110448,mask<<(slot+16*p))
      eligible=bool(active&~int(bool(flags&2))&~int(bool(flags&32))) and not mask
      # The dedicated Field branch does not consult the exclusion index.
      expected=int(eligible and (category==2 or excluded!=slot))
      assert call(0xE0C90,(p,5224,excluded&0xffffffff))==expected,(monster,category,p,slot,excluded)
      assert call(0xE0C90,(1-p,5224,0xffffffff))==0
      n+=2
 clear();field(0,0,5224);field(0,4,5224)
 assert call(0xE0C90,(0,5224,0xffffffff))==2
 assert call(0xE0C90,(0,5224,0))==1
 assert call(0xE0C90,(0,5224,4))==1
 return n+3

def hand_count():
 enable(0xEA298);n=0
 for p in (0,1):
  for cards in [[],[6092],[6092,6092],[6310,6092,6312]]:
   for accepted in (0,1):
    clear();f.put(f.BASE+p*0xFAC+12,len(cards))
    for i,cid in enumerate(cards):f.put(f.BASE+p*0xFAC+0x120+4*i,cid|0xffffe000)
    f.snapshot_queries[0xFC148]=accepted
    assert call(0xEA298,(p,0x12340fb7))==(len(cards) if accepted else 0)
    queries=[a for pc,a in f.calls if pc==0xFC148]
    assert [(a[0],a[1]) for a in queries]==[(cid,4023) for cid in cards]
    assert call(0xEA298,(1-p,4023))==0
    n+=2
 clear();f.put(f.BASE+12,3)
 for i,cid in enumerate((6092,6310,6092)):f.put(f.BASE+0x120+4*i,cid)
 f.snapshot_queries[(0xFC148,(6092,4023))]=1
 assert call(0xEA298,(0,4023))==2
 return n+1

def position_filter():
 enable(0xDAF9C);n=0
 for p in (0,1):
  for slot in (0,4,5,10,11):
   for head in (0,1,511):
    for result in (0,0x201800):
     clear();f.u.mem_write(f.BASE+p*0xFAC+0x3A+20*slot,f.struct.pack('<H',head))
     f.snapshot_queries[0xDAB1C]=result
     assert call(0xDAF9C,(p,slot,5406,5))==int(result!=0)
     q=[a for pc,a in f.calls if pc==0xDAB1C]
     assert len(q)==1 and q[0][:3]==(head,5406,5)
     n+=1
 return n

def occupied_count():
 enable(0xE2354);n=0
 for p in (0,1):
  for mask in range(32):
   clear()
   for slot in range(5):field(p,slot,(6092 if mask&(1<<slot) else 0)|0xe000,0,34)
   field(p,5,6092);field(p,10,6092)
   assert call(0xE2354,(p,))==mask.bit_count()
   assert call(0xE2354,(1-p,))==0
   n+=2
 return n

def context_mask():
 enable(0xDDB88);n=0;ctxaddr=0x201018
 for p in (0,1):
  for targets,expected in [([],0),([(p,14)],1),([(1-p,14)],2),([(p,14),(1-p,14)],3),([(p,13)],0),([(p,14),(p,14)],1),([(p,14),(1-p,13)],1)]:
   clear();ctx=bytearray(24);f.struct.pack_into('<H',ctx,0,6092);ctx[2]=p;ctx[6]=len(targets)
   for i,(owner,pos) in enumerate(targets):f.struct.pack_into('<H',ctx,8+2*i,0xab00|(pos<<1)|owner)
   f.u.mem_write(ctxaddr,bytes(ctx))
   assert call(0xDDB88,(ctxaddr,))==expected
   assert bytes(f.u.mem_read(ctxaddr,24))==ctx
   n+=1
  # Sixth target uses the native overflow ring getter, not an inline slot.
  ctx=bytearray(24);f.struct.pack_into('<H',ctx,0,6092);ctx[2]=p;ctx[6]=6
  f.u.mem_write(ctxaddr,bytes(ctx));f.u.mem_write(0x10CE78,f.struct.pack('<H',(14<<1)|(1-p)))
  assert call(0xDDB88,(ctxaddr,))==2 and 0xA30C8 in f.executed
  n+=1
  # Native ID branches may replace, not merely OR, the raw target mask.
  for cid,expected in [(6544,3),(6644,2),(6811,1),(6805,0)]:
   f.struct.pack_into('<H',ctx,0,cid);f.u.mem_write(ctxaddr,bytes(ctx))
   assert call(0xDDB88,(ctxaddr,))==expected
   n+=1
  for cid,group in [(6825,2),(6271,1)]:
   for actual_group in (0,1,2):
    ctx=bytearray(24);f.struct.pack_into('<H',ctx,0,cid);ctx[2]=p;ctx[3]=actual_group<<4
    f.u.mem_write(ctxaddr,bytes(ctx))
    assert call(0xDDB88,(ctxaddr,))==int(actual_group==group)
    n+=1
 return n

def effective_id():
 enable(0xDF3F0);n=0
 for p in (0,1):
  for slot in range(11):
   for active,flags in [(0,0),(1,0),(1,34)]:
    clear();field(p,slot,6092|0xe000,active,flags)
    assert call(0xDF3F0,(p,slot))==6092 and not f.calls
    n+=1
  for cid,replacement in [(6588,6390),(6566,6393)]:
   for active in (0,1):
    for blocked in (0,1):
     for slot in (0,4,5):
      clear();field(p,slot,cid,active)
      f.snapshot_queries[0xE42EC]=blocked
      expected=replacement if slot<5 and active and not blocked else cid
      assert call(0xDF3F0,(p,slot))==expected
      n+=1
  for inherited in (0xffffffff,6092,6588,6566):
   for blocked in (0,1):
    clear();field(p,0,6772)
    f.snapshot_queries[0xDB098]=inherited;f.snapshot_queries[0xE42EC]=blocked
    alias={6588:6390,6566:6393}.get(inherited,inherited)
    expected=6772 if inherited==0xffffffff or blocked else alias
    assert call(0xDF3F0,(p,0))==expected
    n+=1
 return n

RECORD_BASE=f.BASE+0x276C

def record(index,rule,tag=5,following=0,value=0):
 f.u.mem_write(RECORD_BASE+8*index,f.struct.pack('<HBBHH',rule,tag,0,value,following))

def record_query():
 enable(0xDAB1C);n=0
 for high in (0,0xf0):
  for tag in range(8):
   for requested in range(6):
    for wanted in (5406,5788):
     record(1,5406,high|tag)
     expected=RECORD_BASE+8 if tag<6 and requested==tag and wanted==5406 else 0
     assert call(0xDAB1C,(1,wanted,requested))==expected
     n+=1
 # Missing head and first matching record, skipping ID/tag mismatches.
 assert call(0xDAB1C,(0,5406,5))==0;n+=1
 record(1,5406,6,2);record(2,5788,5,511);record(511,5406,5)
 assert call(0xDAB1C,(1,5406,5))==RECORD_BASE+8*511;n+=1
 record(1,5406,5,2)
 assert call(0xDAB1C,(1,5406,5))==RECORD_BASE+8;n+=1
 # Link actualDAF9C to actualDAB1C, replacing step134's controlled leaf.
 enable(0xDAF9C)
 for p in (0,1):
  for head,expected in [(0,0),(1,1),(2,1)]:
   clear();record(1,5406,5,2);record(2,5788,1)
   f.u.mem_write(f.BASE+p*0xFAC+0x3A+20*11,f.struct.pack('<H',head))
   assert call(0xDAF9C,(p,11,5406 if head!=2 else 5788,5 if head!=2 else 1))==expected
   n+=1
 return n

ALL_HELPERS=(0xE0F04,0xE0988,0xE0C90,0xEA298,0xDAF9C,0xE2354,0xDDB88,0xDF3F0,0xDAB1C)

def integrated_queries():
 enable(*ALL_HELPERS);f.DEPENDENCY_LEVEL=4
 clear()
 assert f.run_cases('complete',outer_pump=True)==64
 n=64
 for p in (0,1):
  clear();f.monster=0
  field(p,5,5224)
  for slot,cid in enumerate((5271,5272,5273,5274),6):field(p,slot,cid)
  f.put(0x111C60,p);f.put(0x110454,0)
  assert call(0x47BB0,(p,))==4
  assert all(pc in f.executed for pc in (0xE0C90,0xE0988,0xDF3F0))
  n+=1
  for rule,tag,expected in [(5406,5,6),(5788,1,7)]:
   clear();field(p,0,6092)
   record(1,rule,tag)
   f.u.mem_write(f.BASE+p*0xFAC+0x3A+20*11,f.struct.pack('<H',1))
   f.put(0x110454,0)
   assert call(0x47BB0,(p,))==expected
   assert 0xDAB28 in f.executed and 0xDAF9C in f.executed
   assert f.word(0x110454)==int(rule==5406)
   if rule==5406:assert 0xE2354 in f.executed
   n+=1
  for owner in (p,1-p):
   for present in (0,1):
    for allowed in (0,1):
     clear();field(p,0,5533,present)
     if allowed:field(owner,4,5515)
     ctx=bytearray(24);f.struct.pack_into('<H',ctx,0,6092)
     ctx[2]=p|(16<<1);ctx[3]=2<<4;ctx[6]=1
     f.struct.pack_into('<H',ctx,8,(14<<1)|owner)
     f.u.mem_write(0x201018,bytes(ctx))
     assert call(0x66ED0,(0x201018,))==int(present and not allowed)
     if present:assert 0xDDBAC in f.executed and 0xE0C90 in f.executed
     n+=1
 return n
