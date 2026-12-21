#!/usr/bin/env python3
"""Original native constructor/counter proof; no runtime method classification."""
from pathlib import Path
import struct
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_native_summon_origin import audit,constructor_fields,special_payload_defined_bits,adjacent_release_counter


def main():
    b=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();r=audit(b)
    assert r['constructor_direct_call_count']==31 and r['wrapper_direct_call_count']==72
    assert r['state_machine_callers']==['0x20494','0x20680']
    # Original primary/Group1 registry records, not printed card-type inference.
    def resolver(base,count,cid):
        for i in range(count):
            off=base+0x60+i*24
            if struct.unpack_from('<I',b,off)[0]==cid:return struct.unpack_from('<I',b,off+4)[0]
        raise AssertionError(cid)
    for cid,ptr in [(4837,0xA10C4),(4676,0xAC4A8),(4966,0x84A78)]:
        assert resolver(0x100644,0x2FC,cid)==ptr
    ritual_resolvers={
        struct.unpack_from('<I',b,0x100644+0x60+i*24)[0]
        for i in range(0x2FC)
        if struct.unpack_from('<I',b,0x100648+0x60+i*24)[0]==0xAC4A8
    }
    assert ritual_resolvers=={
        4676,4677,4679,4680,4682,4683,4685,4698,4700,4702,4703,4705,4706,
        4727,4802,5103,5176,5186,5601,5721,5783,5784,5785,5910,6350,6351,6617,
    }
    shared_return_resolvers={
        struct.unpack_from('<I',b,0x100644+0x60+i*24)[0]
        for i in range(0x2FC)
        if struct.unpack_from('<I',b,0x100648+0x60+i*24)[0]==0x84A78
    }
    assert shared_return_resolvers=={4966,4989,5606,6071,6272,6273,6615,6710,6811}
    for cid in (4837,4867,6398,6748):
        assert resolver(0x100644,0x2FC,cid)==0xA10C4
    for site,cid,target in ((0x108CCC,5276,0xA10C4),(0x1077CC,6782,0xA2534)):
        assert struct.unpack_from('<II',b,site+0x60)==(cid,target)
    assert resolver(0x100644,0x2FC,6782)==0xA2534
    delegated_fusion_resolvers={
        struct.unpack_from('<I',b,0x100644+0x60+i*24)[0]
        for i in range(0x2FC)
        if struct.unpack_from('<I',b,0x100648+0x60+i*24)[0]==0xA1E24
    }
    assert delegated_fusion_resolvers=={6432,6433,6783}
    assert resolver(0x1078A4,0xAF,4921)==0x827AC
    model={}
    for name,flags,zone in [('fusion_route',(4837<<16)|1,12),('ritual_route',1,11),
                            ('revival_route',0x20,14),('deck_route',0,13)]:
        model[name]=constructor_fields(6500,511,1,4,1,2,flags,zone)
    assert model['fusion_route']['low_flags']==model['ritual_route']['low_flags']==5
    assert model['fusion_route']['caller_high16']==4837 and model['ritual_route']['caller_high16']==0
    assert model['revival_route']['low_flags']==0x24 and model['deck_route']['low_flags']==4
    for name,value in model.items():
        word=value['record_word0']
        assert word&1==1 and word>>1&15==4 and word>>8&8191==6500 and word>>23==511
        assert value['phase_initial']==0 and value['record_byte9']==0 and value['route_low3']==3
    # Source zone adds mask0x20 to generic flags, but does not become a method enum.
    assert constructor_fields(6500,3,0,0,1,0,0,14)['low_flags']==0x24
    a=special_payload_defined_bits(511,1,4,2,model['fusion_route']['low_flags'],0)
    z=special_payload_defined_bits(511,1,4,2,model['ritual_route']['low_flags'],0)
    assert a==z  # source caller high16 is absent from the queued defined payload
    assert a['known_mask']==0x000FFFFF and a['native_event_code']==8
    assert a['known_value']>>17&1==1 and a['known_value']>>18&3==0
    for entries,want in [((),0),((0x100,0x100),1),((0x100,0x200),2),
                          ((0x100,0x100,0x200),2),((0x100,0x200,0x100),3),
                          ((1,2,3,4),4)]:
        got=adjacent_release_counter(entries);assert got==want
        packet=special_payload_defined_bits(1,0,0,0,4,got)
        assert packet['known_value']>>18&3==want&3
    # Adjacent-distinct count is not a global set, summon origin, or opaque enum.
    assert adjacent_release_counter((1,2,1))==3
    for bad in (b'',b[:-1]):
        try:audit(bad)
        except ValueError:pass
        else:raise AssertionError('unverified original accepted')
    for f,args in [(constructor_fields,(1,512,0,0,1,0,0,11)),
                   (special_payload_defined_bits,(1,2,0,0,4,0)),
                   (adjacent_release_counter,((65536,),))]:
        try:f(*args)
        except ValueError:pass
        else:raise AssertionError('invalid model input accepted')
    print('PASS static summon-origin:31/72 callers,4 original routes,shared flag1,phase-vs-method,release counter,payload data-loss')

if __name__=='__main__':main()
