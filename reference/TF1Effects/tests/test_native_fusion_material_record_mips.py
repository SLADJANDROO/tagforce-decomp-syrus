#!/usr/bin/env python3
"""Replay the EU 0x4D consumer and its physical-key material records."""
import native_pending_cases as pending

f=pending.f
lookup_list=0x10D8EC
pool=f.BASE+0x276C


def read_halfword(address):
    return f.struct.unpack('<H',f.u.mem_read(address,2))[0]


def run():
    pending.enable(0x47354,0xD8DEC,0xD8AB0)
    f.EXTRA_CODE_RANGES += ((0xCBCB4,0xCBE20),(0x47354,0x4736C),
                             (0xD8AB0,0xD8AE0),(0xD8DEC,0xD8E90))
    f.EXTRA_ENDPOINTS[0x48688]=0
    assert f.word(0x10A21C+0x4D*4)==0xCDDCC
    assert f.word(0xCDDCC)==0x0C000000|(0xCBCB4>>2)
    assert f.word(0xCDDD0)==0
    cases=0
    for side in (0,1):
        for result_key in (258,511):
            for material_keys in ((),(37,),(37,259,510)):
                pending.setup()
                f.EXTRA_WRITE_RANGES += ((pool,pool+8*8),)
                f.u.mem_write(pool,bytes(8*8))
                for i,key in enumerate(material_keys):
                    f.put(lookup_list+4*i,f.descriptor(key))
                packet=(0x4D|(side<<15),6344,result_key,len(material_keys))
                head=f.BASE+0x1F6E+4*result_key
                other_key=511 if result_key==258 else 258
                other_head=f.BASE+0x1F6E+4*other_key
                f.u.mem_write(other_head,f.struct.pack('<H',7))
                original_other=f.struct.pack('<HBBHH',4837,3,0,441,0)
                f.u.mem_write(pool+7*8,original_other)
                f.put(0x10C084,side)
                pending.deliver(packet)
                assert [args for pc,args in f.calls if pc==0xF7588]==[(0x41,side,6344,0)]
                assert f.word(0x10D8D0)==1 and read_halfword(head)==0
                f.snapshot_queries[0xF75D0]=1
                pending.deliver(packet)
                assert f.word(0x10D8D0)==1 and read_halfword(head)==0
                f.snapshot_queries[0xF75D0]=0
                pending.deliver(packet)
                assert f.word(0x10D8D0)==2
                assert [args for pc,args in f.calls if pc==0xF7588]==[
                    (0x35,side,result_key,len(material_keys))]
                index=read_halfword(head)
                for expected_index,material_key in enumerate(material_keys,1):
                    assert index==expected_index
                    rule,tag,_,key,index=f.struct.unpack('<HBBHH',f.u.mem_read(pool+8*index,8))
                    assert (rule,tag,key)==(4837,3,material_key)
                assert index==0
                f.snapshot_queries[0xF75D0]=1
                pending.deliver(packet)
                assert f.word(0x10D8D0)==2 and f.word(0x10D8CC)==1
                assert not any(pc==0xF7588 for pc,_ in f.calls)
                f.snapshot_queries[0xF75D0]=0
                pending.deliver(packet)
                assert f.word(0x10D8CC)==0
                assert read_halfword(other_head)==7
                assert bytes(f.u.mem_read(pool+7*8,8))==original_other
                assert [f.word(lookup_list+4*i) for i in range(len(material_keys))]==[
                    f.descriptor(key) for key in material_keys]
                assert [args[:2] for pc,args in f.calls if pc==0x48688]==[(0x23,1)]
                cases+=1
    print(f'PASS Fusion material records: {cases} native CMD 0x4D cases')


def check_defusion_candidates():
    pending.enable(0xB8BC8,0xB8B58,0xB88B4,0xAEAE4,0xDEFA0)
    f.EXTRA_CODE_RANGES += (
        (0xB88B4,0xB8C28),(0xAEAE4,0xAEBEC),(0xDEFA0,0xDF014),
    )
    assert f.word(0x10B018+8*51)==5118
    assert f.word(0x10B018+8*51+4)==0xAEAE4
    cases=0
    for side in (0,1):
        for result_key in (258,511):
            for missing,allowed,status in ((False,True,True),(True,True,True),
                                           (False,False,True),(False,True,False)):
                pending.setup()
                f.EXTRA_WRITE_RANGES += ((pool,pool+8*8),(0x10D8E8,0x10DAEC),
                                         (0x10E0EC,0x10E1EC))
                f.u.mem_write(pool,bytes(8*8))
                material_key=259
                f.put(lookup_list,f.descriptor(material_key))
                packet=(0x4D|(side<<15),6344,result_key,1)
                f.snapshot_queries[0xF75D0]=0
                for _ in range(3):
                    pending.deliver(packet)
                base=f.BASE+side*0xFAC
                other=f.BASE+(side^1)*0xFAC
                f.put(base+0x14,2)
                f.put(other+0x14,1)
                f.put(base+0x710,f.descriptor(260)|0x8000)
                f.put(other+0x710,f.descriptor(material_key)|0x8000)
                candidate=f.descriptor(261 if missing else material_key)|(0x8000 if status else 0)
                f.put(base+0x714,candidate)
                f.EXTRA_ENDPOINTS[0xE9A88]=int(allowed)
                f.NATIVE_HELPERS.discard(0xE9A88)
                accepted=not missing and allowed and status
                assert pending.call(0xB8BC8,(side,5118,result_key))==int(accepted)
                assert [args[:3] for pc,args in f.calls if pc==0xE9A88]==(
                    [] if missing else [(side,side,1)])
                if accepted:
                    assert f.word(lookup_list)==candidate
                assert f.word(base+0x14)==2 and f.word(base+0x714)==candidate
                cases+=1
    print(f'PASS De-Fusion: {cases} recorded-key, GY and eligibility contrasts')


if __name__=='__main__':
    run()
    check_defusion_candidates()
