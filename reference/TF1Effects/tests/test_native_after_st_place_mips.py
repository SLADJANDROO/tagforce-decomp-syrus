#!/usr/bin/env python3
from native_after_move_cases import call, drain, enable, f, q, setup, st_place
if __name__ == '__main__':
 count=st_place()
 print(f'PASS 5G10.175:{count} original st_place cases;controlled external leaves,host-only')

 enable(0xD761C)
 f.EXTRA_CODE_RANGES += ((0xD487C,0xD4CBC),(0xDE678,0xDE6CC))
 f.EXTRA_ENDPOINTS[0xFC1D8]=0
 f.EXTRA_ENDPOINTS[0x478E8]=lambda uc,args: int(bool(f.word(f.BASE+args[0]*0xFAC+0x30+args[1]*20)&0x1FFF))
 f.EXTRA_ENDPOINTS[0xD77A8]=f.EXTRA_ENDPOINTS[0x478E8]
 for side in (0,1):
  for face in (0,1):
   for occupied in (0,1):
    setup()
    slot=7
    dst=f.BASE+side*0xFAC+0x30+slot*20
    if occupied:
     q.field(side,slot,6092,active=1)
     f.put(dst,f.descriptor(258))
    f.EXTRA_WRITE_RANGES += ((dst,dst+20),(0x110458,0x11145C))
    f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x44|side<<15,slot,6484,face))
    call(0xD487C,())
    assert f.word(dst)&0x1FFF==6484
    assert (0xD4BB0 in f.executed)==(not occupied)
    assert (0xD49D8 in f.executed)==bool(occupied)
    assert 0xE08E4 not in f.executed and 0xD748C not in f.executed
    if not occupied:
     assert f.word(dst+8)&0xFFFF==face
 print('PASS 5G10.274: 8 CMD44 field construction and ID replacement cases')
 for side in (0,1):
  for key in (258,511):
   for requested in (6092,6484):
    setup()
    slot=7
    dst=f.BASE+side*0xFAC+0x30+slot*20
    same_id_neighbor=dst+20
    q.field(side,slot,6092,active=1)
    f.put(dst,f.descriptor(key))
    f.put(same_id_neighbor,f.descriptor(key^1))
    metadata=f.BASE+0x1F6C+key*4
    f.u.mem_write(metadata,f.struct.pack('<H',0xA000|6092))
    before=bytes(f.u.mem_read(dst,20))
    neighbor=bytes(f.u.mem_read(same_id_neighbor,20))
    f.EXTRA_WRITE_RANGES += ((dst,dst+20),(metadata,metadata+2))
    f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x44|side<<15,slot,requested,0))
    call(0xCD8C4,())
    assert {0xCDD3C,0xD49D8,0xD4A40} <= f.executed
    assert 0xD4BB0 not in f.executed and 0xE0650 not in f.executed
    assert f.word(dst)==(f.descriptor(key)&~0x1FFF)|requested
    assert bytes(f.u.mem_read(dst+4,16))==before[4:]
    assert bytes(f.u.mem_read(same_id_neighbor,20))==neighbor
    assert f.struct.unpack('<H',f.u.mem_read(metadata,2))[0]==(0xA000|requested)
 print('PASS CMD44 dispatcher identity rewrite: both sides, stable full serial, same-ID neighbor and idempotent assignment')
 f.EXTRA_CODE_RANGES += ((0xE8EFC,0xE8FA0),)
 f.EXTRA_ENDPOINTS[0xFC160]=0
 for side in (0,1):
  setup()
  state=f.BASE+side*0xFAC
  f.EXTRA_WRITE_RANGES += ((state+0x14,state+0x18),(state+0x710,state+0x714))
  f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x44|side<<15,14,6484,0))
  call(0xD487C,())
  assert 0xD4C68 in f.executed and 0xE0650 not in f.executed
  assert f.word(state+0x14)==1 and f.word(state+0x710)&0x1FFF==6484
 print('PASS 5G10.274: 2 CMD44 Graveyard constructions without source removal')
 from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A2, UC_MIPS_REG_A3, UC_MIPS_REG_V0
 f.EXTRA_CODE_RANGES += ((0xCF800,0xCF808),(0xD0030,0xD0038),(0xE9E0C,0xE9FCC))
 f.EXTRA_ENDPOINTS[0xFC110]=0
 f.EXTRA_ENDPOINTS[0xD9390]=0
 for site in (0xCF800,0xD0030):
  for side in (0,1):
   for key in (258,511):
    for excluded in (0,1):
     setup()
     state=f.BASE+side*0xFAC
     descriptor=f.descriptor(key)
     f.put(0x201400,descriptor)
     f.put(state+0x0C,1)
     f.put(state+0x120,f.descriptor(333))
     f.put(state+0x124,0)
     f.EXTRA_ENDPOINTS[0xFC160]=excluded
     for reg,value in ((UC_MIPS_REG_A0,side),(UC_MIPS_REG_A2,0),(UC_MIPS_REG_A3,0x201400),
                       (UC_MIPS_REG_V0,11<<27),(f.UC_MIPS_REG_SP,f.STACK)):
      f.u.reg_write(reg,value)
     f.u.emu_start(site,site+8,count=1500)
     assert f.u.reg_read(f.UC_MIPS_REG_PC)==site+8
     assert 0xE089C in f.executed
     assert f.word(state+0x0C)==2-excluded
     assert f.word(state+0x120)==f.descriptor(333)
     assert f.word(state+0x124)==(0 if excluded else descriptor)
 print('PASS 5G10.281: 16 native CMD3F/CMD40 Hand append boundary cases')
 f.EXTRA_CODE_RANGES += ((0xD3BFC,0xD3C04),(0xCF800,0xCF808),(0xE8FA0,0xE9078))
 f.EXTRA_ENDPOINTS[0xFC160]=0
 for site in (0xD3BFC,0xCF800):
  for side in (0,1):
   for flags,visible in ((0,1),(0x40,0),(0x80,0),(0x240,1)):
    setup()
    state=f.BASE+side*0xFAC
    descriptor=f.descriptor(258+side)
    f.put(0x201400,descriptor)
    f.put(state+0x1C,0)
    f.EXTRA_WRITE_RANGES += ((state+0x1C,state+0x20),(state+0xA80,state+0xA84),
                             (state+0xDF0,state+0xDF2))
    for reg,value in ((UC_MIPS_REG_A0,side),(UC_MIPS_REG_A2,flags),(UC_MIPS_REG_A3,0x201400),
                      (UC_MIPS_REG_V0,15<<27),(f.UC_MIPS_REG_SP,f.STACK)):
     f.u.reg_write(reg,value)
    f.u.emu_start(site,site+8,count=1500)
    assert f.u.reg_read(f.UC_MIPS_REG_PC)==site+8
    assert 0xE088C in f.executed
    assert f.word(state+0x1C)==1
    assert f.word(state+0xA80)==descriptor
    assert int.from_bytes(f.u.mem_read(state+0xDF0,2),'little')==flags
    enable(0xD7C70)
    assert call(0xD7C70,(side,15,0))==visible
 print('PASS 5G10.280: 16 native CMD33/CMD3F banishment append and visibility cases')

 enable(0xE07F8,0xDE644)
 f.EXTRA_CODE_RANGES += ((0xDF624,0xDF794),)
 for side in (0,1):
  for zone,aux,entry,count_offset,array_offset,front in (
      (12,0,0xDF730,0x18,0x620,False),
      (13,0,0xDF624,0x10,0x3A0,True),
      (13,1,0xDF6CC,0x10,0x3A0,False),
  ):
   for count in (0,2):
    setup()
    state=f.BASE+side*0xFAC
    array=state+array_offset
    f.EXTRA_WRITE_RANGES += ((state+count_offset,state+count_offset+4),(array,array+16))
    original=[f.descriptor(250+side),f.descriptor(352+side)][:count]
    descriptor=f.descriptor(500+side)
    f.put(0x201400,descriptor)
    f.put(state+count_offset,count)
    for i,value in enumerate(original):
     f.put(array+i*4,value)
    call(0xE07F8,(side,zone,aux,0x201400))
    assert entry in f.executed
    assert f.word(state+count_offset)==count+1
    expected=[descriptor]+original if front else original+[descriptor]
    assert [f.word(array+i*4) for i in range(count+1)]==expected
 print('PASS 5G10.381: 12 original Deck and Fusion Deck commits')

 for side in (0,1):
  for destination in (12,13):
   setup()
   state=f.BASE+side*0xFAC
   count_offset,array_offset=(0x18,0x620) if destination==12 else (0x10,0x3A0)
   f.EXTRA_WRITE_RANGES += ((state+count_offset,state+count_offset+4),
                            (state+array_offset,state+array_offset+4))
   f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x44|side<<15,destination,6484,0))
   call(0xD487C,())
   assert (0xD4C48 if destination==12 else 0xD4C58) in f.executed
   assert 0xE0650 not in f.executed and f.word(state+count_offset)==1
   assert f.word(state+array_offset)&0x1FFF==6484
  for category in (0,3):
   setup()
   state=f.BASE+side*0xFAC
   descriptor=f.descriptor(500+side)
   f.EXTRA_WRITE_RANGES += ((state+0x0C,state+0x1C),
                            (state+0x120,state+0x124),(state+0x620,state+0x624))
   f.put(0x201400,descriptor)
   f.EXTRA_ENDPOINTS[0xFC110]=category
   call(0xE9E0C,(side,0x201400))
   assert (0xE9E9C in f.executed)==(category==3)
   assert (f.word(state+0x0C),f.word(state+0x18))==(int(category!=3),int(category==3))
   assert f.word(state+(0x620 if category==3 else 0x120))==descriptor
 print('PASS 5G10.382: eight Deck construction and Hand redirection cases')

 from unicorn import UC_HOOK_CODE
 enable(0xDEA14,0xDF9F4,0xDE664,0xCD700)
 f.EXTRA_CODE_RANGES += ((0xD56EC,0xD57B4),)
 for side in (0,1):
  for bottom in (False,True):
   for matching_zone in (False,True):
    setup()
    state=f.BASE+side*0xFAC
    array=state+0x3A0
    f.EXTRA_WRITE_RANGES += ((state+0x10,state+0x14),(array,array+16))
    keys=(258+side,400+side,500+side)
    descriptors=[f.descriptor(key) for key in keys]
    f.put(state+0x10,3)
    f.u.mem_write(array,f.struct.pack('<3I',*descriptors))
    zone=13 if matching_zone else 12
    call(0xCD700,(0x57|side<<15,zone,keys[1],bottom))
    assert f.word(0x10D8C8)==1
    assert list(f.struct.unpack('<3I',f.u.mem_read(array,12)))==descriptors
    sites=[]
    hooks=[f.u.hook_add(UC_HOOK_CODE,lambda uc,pc,size,data: sites.append(pc),
                        begin=site,end=site) for site in (0xCDE6C,0xD5768,0xD5778)]
    drain()
    for hook in hooks:
     f.u.hook_del(hook)
    assert sites==[0xCDE6C]+([0xD5768 if bottom else 0xD5778] if matching_zone else [])
    expected=descriptors
    if matching_zone:
     expected=[descriptors[0],descriptors[2]]
     expected.insert(len(expected) if bottom else 0,descriptors[1])
    assert f.word(state+0x10)==3
    assert list(f.struct.unpack('<'+'I'*len(expected),f.u.mem_read(array,4*len(expected))))==expected
 print('PASS 5G10.387: eight native FIFO Deck reorder and zone mismatch cases')
