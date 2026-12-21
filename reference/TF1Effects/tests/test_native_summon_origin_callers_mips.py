#!/usr/bin/env python3
"""Execute four original summon caller fragments into the same constructor."""
from unicorn import UC_HOOK_CODE
from unicorn.mips_const import (
    UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2, UC_MIPS_REG_T0, UC_MIPS_REG_V1,
)
from native_constructor_cases import ACTION, enable, f, setup

CONTEXT = 0x201400
ROUTES = (
    (0xA1900, 0xA193C, 0x18, 0x620, 4837, 5, 2),
    (0xACC04, 0xACC3C, 0x0C, 0x120, 4676, 5, 2),
    (0x84C50, 0x84C78, 0x14, 0x710, 4966, 0x24, 0),
    (0x82A00, 0x82A3C, 0x10, 0x3A0, 4921, 4, 0),
)


def run():
    f.EXTRA_CODE_RANGES += tuple((start, stop) for start, stop, *_ in ROUTES)
    enable(0x21BE4, 0xE2D00, 0xE2778, 0xDEA14, 0xE0F04, 0xDF3F0)
    cases = 0
    for start, stop, count, zone, effect_id, flags, position in ROUTES:
        for side in (0, 1):
            for key in (258, 511):
                setup()
                base = f.BASE + side * 0xFAC
                pointer = base + zone + 4
                f.put(base + count, 2)
                f.put(base + zone, f.descriptor(1))
                f.put(pointer, f.descriptor(key))
                f.u.mem_write(CONTEXT, f.struct.pack('<HH', effect_id, side))
                f.EXTRA_ENDPOINTS[0xDF158] = lambda uc, args: pointer if args[0] == key else 0
                for reg, value in (
                    (f.UC_MIPS_REG_SP, f.STACK), (f.UC_MIPS_REG_A0, side),
                    (f.UC_MIPS_REG_V0, 1), (UC_MIPS_REG_V1, 4),
                    (UC_MIPS_REG_S0, side if start == 0x82A00 else 0),
                    (UC_MIPS_REG_S1, key if start == 0x84C50 else side),
                    (UC_MIPS_REG_S2, CONTEXT),
                ):
                    f.u.reg_write(reg, value)
                f.u.emu_start(start, stop, count=4000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
                assert f.word(ACTION) & 1 == side
                assert (f.word(ACTION) >> 6) & 3 == position
                assert (f.word(ACTION) >> 23) & 511 == key
                assert f.word(ACTION + 4) == (flags | (4837 << 16 if start == 0xA1900 else 0))
                assert f.u.mem_read(ACTION + 23, 1)[0] & 7 == 3
                assert f.word(pointer) == f.descriptor(key)
                cases += 1
    print(f'PASS 5G10.252: {cases} native summon origin caller-to-constructor cases')


def check_constructor_source_projection():
    enable(0x21BE4, 0xE2D00, 0xE2778, 0xDEA14, 0xE0F04, 0xDF3F0)
    zones = ((11, 0x0C, 0x120), (12, 0x18, 0x620), (13, 0x10, 0x3A0),
             (14, 0x14, 0x710), (15, 0x1C, 0xA80))
    for player in (0, 1):
        for key in (258, 511):
            records = {}
            for zone, count_offset, array_offset in zones:
                for flags in (1, 0x21):
                    setup()
                    base = f.BASE + player * 0xFAC
                    f.put(base + count_offset, 1)
                    pointer = base + array_offset
                    f.put(pointer, f.descriptor(key))
                    assert f.invoke(0xDEA14, (key,)) == player | (zone << 8)
                    f.invoke(0x21BE4, (player, pointer, 1, flags))
                    assert 0x21B88 in f.executed
                    assert f.word(ACTION + 4) == flags | 4 | (0x20 if zone == 14 else 0)
                    records[zone, flags] = bytes(f.u.mem_read(ACTION, 28))
            assert len(set(records.values())) == 2
            assert records[11, 1] == records[12, 1] == records[13, 1] == records[15, 1]
            assert all(records[zone, 0x21] == records[14, 1] for zone, _, _ in zones)
    print('PASS 5G10.461: 40 source-zone lookups and constructor projection cases')


def check_normal_tribute_material_mask():
    f.EXTRA_CODE_RANGES += ((0x1DAB0,0x1DBD4),(0xCA7FC,0xCA854))
    enable(0xCA7FC)
    f.EXTRA_ENDPOINTS.update({0xBD268:0,0xC9D80:0})
    cases=0
    for side in (0,1):
        a,b=(side,0), (side^1,4)
        for materials in ((),(a,),(a,b),(a,a),(a,b,a)):
            setup()
            f.u.mem_write(ACTION,bytes(28))
            f.u.mem_write(ACTION,bytes([side]))
            f.u.mem_write(ACTION+8,bytes([len(materials),255]))
            encoded=[player|(slot<<8) for player,slot in materials]
            f.u.mem_write(ACTION+16,f.struct.pack('<'+'H'*len(encoded),*encoded))
            f.u.reg_write(UC_MIPS_REG_S0,ACTION)
            f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
            f.calls.clear()
            f.u.emu_start(0x1DAB0,0x1DBD4,count=2000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x1DBD4
            requests=[args for pc,args in f.calls if pc==0xCD700]
            assert requests==[(0x4A | player<<15,slot,0,0) for player,slot in materials]
            calls=[args for pc,args in f.calls if pc==0xC9D80]
            mask=sum(1<<(16*player+slot) for player,slot in set(materials))
            assert len(calls)==1 and calls[0][1:4]==(mask,14,0x1000),(materials,calls)
            runs=sum(i==0 or value!=encoded[i-1] for i,value in enumerate(encoded))
            assert bytes(f.u.mem_read(ACTION+9,1))==bytes([runs])
            cases+=1
    print(f'PASS Normal Summon material loop and release mask: {cases} cases')


def check_ritual_material_routes():
    f.EXTRA_CODE_RANGES += ((0xACB78,0xACBD4),(0xCA898,0xCA8C8))
    enable(0xCA898)
    f.EXTRA_ENDPOINTS.update({0xC38D8:0,0xC9D80:0})
    cases=0
    for controller in (0,1):
        for side in (0,1):
            for zone,index in ((0,0),(4,0),(11,3)):
                setup()
                f.u.mem_write(CONTEXT,f.struct.pack('<6H',4676,controller,0,0,0,1))
                for reg,value in ((f.UC_MIPS_REG_SP,f.STACK),(UC_MIPS_REG_S0,0),
                                  (UC_MIPS_REG_S1,CONTEXT),(UC_MIPS_REG_S2,0),
                                  (f.UC_MIPS_REG_V0,side|(zone<<8)|(index<<16))):
                    f.u.reg_write(reg,value)
                f.calls.clear()
                f.u.emu_start(0xACB78,0xACBD4,count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xACBD4
                hand=[args[:3] for pc,args in f.calls if pc==0xC38D8]
                assert hand==([(side,index,1)] if zone==11 else [])
                mask=0 if zone==11 else 1<<(16*side+zone)
                assert [args for pc,args in f.calls if pc==0xC9D80]==[(CONTEXT,mask,14,0x1000)]
                cases+=1
    print(f'PASS Black Luster Ritual material routing: {cases} field and Hand contrasts')


def check_valkyrion_material_routes():
    f.EXTRA_CODE_RANGES += ((0x2B0A4,0x2B0BC),(0x284B4,0x28538),(0xCA7FC,0xCA854))
    enable(0xCA7FC)
    f.EXTRA_ENDPOINTS.update({0xC38D8:0,0xC9D80:0})
    f.NATIVE_HELPERS.discard(0xDEA14)
    for card, destination in ((5002,0x2B21C),(5097,0x2B22C),(4676,0x2B0BC)):
        setup()
        f.u.reg_write(f.UC_MIPS_REG_A0,card)
        f.u.emu_start(0x2B0A4,destination,count=20)
        assert f.u.reg_read(f.UC_MIPS_REG_PC)==destination
    assert f.word(0x2B21C)==(0x0C000000 | 0x282FC>>2)
    assert f.word(0x2B220)==0
    cases=0
    for side in (0,1):
        for materials in ((),((side,11,3),),((side^1,4,0),),
                          ((side,11,3),(side,0,0),(side^1,4,0))):
            setup()
            f.u.mem_write(0x10D0A4,bytes([side]))
            f.u.mem_write(0x10D0AC,bytes([len(materials)]))
            keys=tuple(range(101,101+len(materials)))
            if keys:
                f.u.mem_write(0x10D0AE,f.struct.pack('<'+'H'*len(keys),*keys))
            coords={key: player|(zone<<8)|(index<<16)
                    for key,(player,zone,index) in zip(keys,materials)}
            f.EXTRA_ENDPOINTS[0xDEA14]=lambda uc,args: coords[args[0]]
            f.u.reg_write(UC_MIPS_REG_S0,0)
            f.calls.clear()
            f.u.emu_start(0x284B4,0x28538,count=500)
            assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x28538
            assert [args[0] for pc,args in f.calls if pc==0xDEA14]==list(keys)
            assert [args[:3] for pc,args in f.calls if pc==0xC38D8]==[
                (player,index,0) for player,zone,index in materials if zone==11]
            mask=sum(1<<(16*player+zone) for player,zone,_ in materials if zone<11)
            assert [args[1:4] for pc,args in f.calls if pc==0xC9D80]==[(mask,14,0x1000)]
            cases+=1
    print(f'PASS Valkyrion material routing: three dispatch contrasts and {cases} release cases')


def check_material_procedure_handoff():
    f.EXTRA_CODE_RANGES += ((0x2B3B8,0x2B5F8),)
    def seed(side, key, mode, alternate):
        setup()
        f.put(ACTION, (5002<<8) | (mode<<6) | side)
        f.u.mem_write(ACTION+2,f.struct.pack('<H',key<<7))
        f.u.mem_write(ACTION+8,bytes([0]))
        f.u.mem_write(ACTION+22,bytes([2 if alternate else 0]))
        f.u.reg_write(f.UC_MIPS_REG_V0,1)
        f.calls.clear()

    for side in (0,1):
        for key in (0,511):
            for alternate in (False,True):
                for slot in (-1,4):
                    seed(side,key,2,alternate)
                    f.NATIVE_HELPERS.discard(0xE2CCC)
                    f.EXTRA_ENDPOINTS.update({
                        0xE2CCC:slot,0x21BF0:0,0x2161C:0,0xF7588:0,
                    })
                    f.u.emu_start(0x2B3B8,0x2B5F8,count=1000)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x2B5F8
                    assert [args[0] for pc,args in f.calls if pc==0xE2CCC]==[side]
                    handoffs=[(pc,args) for pc,args in f.calls if pc in (0x21BF0,0x2161C)]
                    if slot<0:
                        assert handoffs==[]
                        assert [args for pc,args in f.calls if pc==0xF7588]==[(0x29,0,0,0)]
                    else:
                        route=0x21BF0 if alternate else 0x2161C
                        assert handoffs==[(route,(side,key,slot,2 if alternate else 0))], handoffs
                        assert not any(pc==0xF7588 for pc,args in f.calls)
    for state in (-1,0):
        seed(1,511,2,False)
        f.u.reg_write(f.UC_MIPS_REG_V0,state & 0xFFFFFFFF)
        f.u.emu_start(0x2B3B8,0x2B5F8,count=1000)
        assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x2B5F8
        assert f.calls==([(0xF7588,(0x29,0,0,0))] if state<0 else [])
    print('PASS material procedure handoff: 18 slot, route, target key and state contrasts')


def check_material_procedure_constructors():
    f.EXTRA_CODE_RANGES += ((0x2161C,0x2183C),(0x21BF0,0x21D84))
    enable(0x2161C,0x21BF0)
    f.NATIVE_HELPERS.difference_update((0xE0F04,0x213DC))
    f.EXTRA_ENDPOINTS.update({0xE0F04:0,0xDF088:0,0xBA284:0,0x213DC:0})
    cases=0
    for route, action_mode, flags in ((0x2161C,1,2),(0x21BF0,4,5)):
        for side in (0,1):
            for key in (0,258,511):
                for slot in (-1,4):
                    setup()
                    f.put(ACTION,0x00FFFF00)
                    f.put(f.BASE+0x1F6C+4*key,5002)
                    f.u.reg_write(UC_MIPS_REG_T0,0)
                    before=bytes(f.u.mem_read(ACTION,28))
                    f.invoke(route,(side,key,slot & 0xFFFFFFFF,2 if route==0x21BF0 else 0))
                    if slot<0:
                        assert bytes(f.u.mem_read(ACTION,28))==before and not f.calls
                    else:
                        assert f.word(ACTION)&1==side
                        assert (f.word(ACTION)>>1)&15==slot
                        assert (f.word(ACTION)>>8)&8191==5002
                        assert (f.word(ACTION)>>23)&511==key
                        assert f.word(ACTION+4)&65535==flags
                        assert f.u.mem_read(ACTION+23,1)[0]&7==action_mode
                        assert [pc for pc,_ in f.calls][-2:]==[0xBA284,0x213DC]
                    cases+=1
    print(f'PASS material procedure constructors: {cases} identity, mode and slot contrasts')


def check_material_procedure_initializer():
    f.EXTRA_CODE_RANGES += ((0x26528,0x267E8),(0x2AD94,0x2B614))
    enable(0x267A0,0x26528,0x2AD94)
    f.EXTRA_ENDPOINTS.update({0x282FC:1,0xE2CCC:4,0xBA284:0,0x213DC:0})
    cases=0
    for side in (0,1):
        for key in (0,511):
            for special in (0,1):
                setup()
                f.EXTRA_WRITE_RANGES += ((0x111CC8,0x111CCC),)
                f.put(0x111CDC,side)
                f.put(0x111CBC,key)
                f.put(f.BASE+0x1F6C+4*key,5002)
                f.u.mem_write(ACTION+22,bytes([0xFF]))
                f.invoke(0x267A0,(1,special,0,0))
                assert f.u.mem_read(ACTION+22,1)[0]&3==1|(special<<1)
                assert (f.word(ACTION)>>8)&8191==5002
                assert (f.word(ACTION)>>23)&511==key
                assert f.word(ACTION)&1==side
                f.invoke(0x2AD94,())
                assert sum(pc==0x282FC for pc,_ in f.calls)==1
                assert sum(pc==0x213DC for pc,_ in f.calls)==1
                assert f.u.mem_read(ACTION+23,1)[0]&7==(4 if special else 1)
                assert (f.word(ACTION)>>23)&511==key
                cases+=1
    print(f'PASS material procedure initializer: {cases} pending-to-constructor contrasts')


def check_special_result(side, key, card_id, selected_index, source_zone=11, subject_request=False, reindex=True):
    from native_pending_cases import deliver

    enable(0x200D0,0x1F324,0xD82B4,0xDEA14,0xD761C,0xDE644,0xDE664,0xE0650,0xE9ED8,0xE07F8,0xD8044)
    f.EXTRA_CODE_RANGES += ((0x200D0,0x20530),)
    f.EXTRA_WRITE_RANGES += ((0x10D8D0,0x10D8DC),(0x111C5C,0x111C60),
                             (f.BASE+0x1F6C,f.BASE+0x276C))
    f.ZERO_SIZES={4,20,24}
    f.DEPENDENCY_LEVEL=4
    f.EXTRA_ENDPOINTS.update({0xC04EC:0,0xFC300:0,0xC4E64:0,0x45AD8:0})
    slot=(f.word(ACTION)>>1)&15
    base=f.BASE+side*0xFAC
    count_offset,array_offset={
        11:(0x0C,0x120),12:(0x18,0x620),13:(0x10,0x3A0),14:(0x14,0x710),15:(0x1C,0xA80),
    }[source_zone]
    count,source=base+count_offset,base+array_offset
    summon_flags=f.word(ACTION+4)&0xFFFF
    if source_zone!=11:
        remove,end={
            12:(0xDFB10,0xDFBEC),13:(0xDF9F4,0xDFBEC),14:(0xE9118,0xE91C0),15:(0xE9770,0xE9810),
        }[source_zone]
        enable(remove)
        f.EXTRA_CODE_RANGES += ((remove,end),(0xE9078,0xE91C0),(0xE96C0,0xE9810),(0xD90E4,0xD9390))
        f.EXTRA_ENDPOINTS.update({0xDAF0C:0,0xEA4DC:0,0xDADC0:0})
    f.snapshot_queries[0xB030]=1
    f.put(0x10C084,side)
    f.put(0x111C5C,0)
    for phase in (0,1,2):
        assert f.u.mem_read(ACTION+24,1)[0]==phase
        assert f.invoke(0x20530,())==1
    packets=[args for pc,args in f.calls if pc==0xCD700 and args[0]==0x2D]
    assert len(packets)==1 and packets[0][:3]==(0x2D,side|(slot<<8),key),f.calls
    selected=f.word(source+4*selected_index)
    if reindex:
        other_key=511 if key==258 else 258
        other=(f.descriptor(other_key)&~8191)|card_id
        f.put(source,other)
        f.put(source+4,selected)
        f.put(count,2)
        selected_index=1
    descriptors=[f.word(source+4*i) for i in range(f.word(count))]
    assert descriptors.pop(selected_index)==selected
    f.put(0x10D8CC,1)
    f.put(0x10D8D0,0)
    f.put(0x111C6C,0)
    for stage in range(3):
        assert f.word(0x10D8D0)==stage
        deliver(packets[0])
    destination=f.BASE+side*0xFAC+0x30+20*slot
    assert f.word(destination)==selected
    assert f.word(0x10D8D4)==source_zone
    if source_zone==11:
        assert f.word(source+4*len(descriptors))==0
    assert f.word(count)==len(descriptors)
    assert [f.word(source+4*i) for i in range(len(descriptors))]==descriptors
    assert f.invoke(0x20530,())==1
    assert f.u.mem_read(ACTION+24,1)==bytes([9])
    assert [args for pc,args in f.calls if pc==0xCD700]==[(0x45|(side<<15),slot,summon_flags,0)]
    arrival=[args for pc,args in f.calls if pc==0xCD700][0]
    f.EXTRA_CODE_RANGES += ((0x1F938,0x200D0),(0xE0B38,0xE0BA4),(0xA9E94,0xAA018),(0xDEDA4,0xDEE08),(0xCB5D4,0xCB8F0),(0x486CC,0x486FC))
    enable(0xE0B38,0xA9E94)
    f.EXTRA_ENDPOINTS.update({pc:0 for pc in (
        0xEEA24,0xEEA04,0xC14B4,0x22D68,0x66700,0x49E40,0xC05F8,0xE0A38,0xC0B88,0xEEE90,0xB91F4,0xE7E74,0xEF8DC,
    )})
    f.EXTRA_WRITE_RANGES += ((0x10CFA8,0x10D06C),)
    f.u.mem_write(0x10CFA8,bytes(0xC4))
    f.put(0x10CE70,0)
    f.put(0x10D8CC,1)
    f.put(0x10D8D0,0)
    deliver(arrival)
    assert f.word(0x10D8CC)==0 and not f.word(destination+16)&2
    f.executed.clear()
    assert f.invoke(0x20530,())==1
    assert f.u.mem_read(ACTION+24,1)==bytes([10])
    requests=[args for pc,args in f.calls if pc==0x49E40]
    assert len(requests)==int(subject_request), (card_id,requests)
    if subject_request:
        request,serial,payload=requests[0][:3]
        assert request==0x10200000|(side<<31)|(slot<<16)|card_id
        assert serial==key and payload&511==key
    assert f.word(0x10CE70)==0
    assert f.invoke(0x20530,())==1
    assert 0x211E8 in f.executed and f.u.mem_read(0x10CFB8,1)==bytes([8])
    result=f.word(0x10CFD8)
    assert (result&511,(result>>9)&1,(result>>10)&15)==(key,side,slot)
    f.NATIVE_HELPERS.difference_update((0xDEA14,0xD761C))
    f.DEPENDENCY_LEVEL=0


def check_valkyrion_native_hand_selector():
    f.EXTRA_CODE_RANGES += ((0x1C294,0x1C674),(0x314B8,0x315B0),(0x48B68,0x48D64))
    enable(0x1C294,0x314B8,0x48B68,0x48D14,0x23F90)
    f.EXTRA_CODE_RANGES += ((0x23F90,0x24ABC),)
    f.NATIVE_HELPERS.difference_update((0xD761C,0xD8574,0xE42EC))
    enable(0x282FC,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
    f.EXTRA_CODE_RANGES += ((0x282FC,0x28570),)
    cases=0
    for side in (0,1):
        for key in (258,511):
            for eligible in (0,1):
                setup()
                f.EXTRA_WRITE_RANGES += ((0x111CB8,0x111CF0),(0x10C550,0x10C558))
                hand=f.BASE+side*0xFAC+0x120
                f.put(hand,(f.descriptor(key)&~8191)|5002)
                f.put(hand-0x114,1)
                f.put(f.BASE+0x1F6C+4*key,5002)
                f.EXTRA_ENDPOINTS.update({
                    0xD761C:hand,0x225EC:eligible,0xB8BC8:0,0xD8574:1,0xD80D8:1,0xE42EC:0,
                })
                f.put(0x111CCC,0)
                assert f.invoke(0x1C294,(side,0))==eligible
                assert [args[0] for pc,args in f.calls if pc==0x225EC]==[side]
                assert f.word(0x111CCC)==eligible
                if eligible:
                    assert f.word(0x111CD0)==2
                    assert f.word(0x111CBC)==key
                    assert f.invoke(0x48D14,())==1
                    assert f.word(0x111CCC)==0
                    assert f.u.mem_read(ACTION+22,1)[0]&3==3
                    assert f.word(ACTION)&1==side
                    assert (f.word(ACTION)>>8)&8191==5002
                    assert (f.word(ACTION)>>23)&511==key
                    # Resume the native selection procedure with three chosen materials.
                    material_keys=(37,83,115)
                    f.u.mem_write(ACTION+8,bytes([len(material_keys)]))
                    f.u.mem_write(ACTION+10,f.struct.pack('<3H',*material_keys))
                    f.u.mem_write(ACTION+24,bytes([2]))
                    coordinates={
                        37:side|(11<<8)|(1<<16),
                        83:side,
                        115:side|(4<<8),
                    }
                    f.EXTRA_ENDPOINTS.update({
                        0xDEA14:lambda uc,args: coordinates[args[0]],
                        0xE2CCC:2,
                    })
                    f.put(0x10C088+4*side,0)
                    f.executed.clear()
                    assert f.invoke(0x20530,())==1
                    assert f.u.mem_read(ACTION+24,1)[0]==3
                    assert [args[0] for pc,args in f.calls if pc==0xDEA14]==list(material_keys)
                    assert [args[:3] for pc,args in f.calls if pc==0xC38D8]==[(side,1,0)]
                    assert [args[1:4] for pc,args in f.calls if pc==0xC9D80]==[
                        (17<<(side*16),14,0x1000)]
                    assert 0x213DC not in f.executed
                    assert f.invoke(0x20530,())==1
                    assert f.u.mem_read(ACTION+8,1)==bytes([0])
                    assert f.u.mem_read(ACTION+23,1)[0]&7==4
                    assert (f.word(ACTION)>>23)&511==key
                    assert (f.word(ACTION)>>1)&15==2
                    assert (f.word(ACTION)>>8)&8191==5002
                    assert 0x213DC in f.executed
                    assert f.u.mem_read(ACTION+22,1)[0]&0xC0==0x40
                    check_special_result(side,key,5002,0)
                else:
                    assert f.invoke(0x48D14,())==0
                    assert bytes(f.u.mem_read(ACTION,28))==bytes(28)
                cases+=1
    print(f'PASS Valkyrion hand selector: {cases} admission contrasts including four release-to-result replays')


def check_shared_ritual_resolver():
    f.EXTRA_CODE_RANGES += ((0xAC4A8,0xAC55C),(0xACBDC,0xACC6C),(0xACCD4,0xACCF8),
                             (0xEA330,0xEA3BC))
    enable(0xAC4A8,0xEA330,0x21BE4,0xE2D00,0xE2778,0xDEA14,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
    f.NATIVE_HELPERS.difference_update((0xFC148,0xE0F04,0xDF3F0))
    f.EXTRA_ENDPOINTS.update({0xE0F04:0,0xDF3F0:0,0xFC148:lambda uc,args: int(args[0]==args[1])})
    recipes=((4676,0,4362),(4677,1,4366),(5601,18,5600),(6617,24,6612),(6617,25,6613))
    cases=0
    for spell,recipe,target in recipes:
        for side in (0,1):
            for key in (258,511):
                setup()
                assert f.word(0x10AFAC+4*recipe)&8191==target
                hand=f.BASE+side*0xFAC+0x120
                other_key=511 if key==258 else 258
                f.put(hand-0x114,3)
                f.put(hand,f.descriptor(17))
                f.put(hand+4,(f.descriptor(key)&~8191)|target)
                f.put(hand+8,(f.descriptor(other_key)&~8191)|target)
                f.u.mem_write(CONTEXT,f.struct.pack('<5H',spell,side,0,0,recipe)+bytes(14))
                f.put(0x10CF88,0x63)
                f.put(0x10C084,side^1)
                f.put(0x10C088+4*side,0)
                f.executed.clear()
                enable(0xDEA14)
                assert f.invoke(0xAC4A8,(CONTEXT,))==0x62
                assert {0xACBF8,0xACC34,0x213DC}.issubset(f.executed)
                assert [args[:2] for pc,args in f.calls if pc==0xFC148]==[(6092,target),(target,target)]
                assert f.word(ACTION)&1==side
                assert (f.word(ACTION)>>8)&8191==target
                assert f.word(ACTION)>>23==key
                assert f.word(ACTION+4)==5
                assert f.u.mem_read(ACTION+22,2)==bytes([0x40,3])
                check_special_result(side,key,target,1)
                cases+=1
    print(f'PASS shared Ritual phase 0x63: {cases} spell-to-result replays with physical Hand contrasts')


def check_fusion_spell_results():
    f.EXTRA_CODE_RANGES += ((0xA1900,0xA193C),(0xA2C48,0xA2CA4))
    enable(0x21BE4,0xE2D00,0xE2778,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
    cases=0
    for spell,targets in (
        (4837,(6344,6467)),(5276,(6344,6467)),(6398,(6744,)),
        (6748,(6744,)),(6782,(6344,6467)),
    ):
        for target in targets:
            for side in (0,1):
                for key in (258,511):
                    setup()
                    enable(0xDEA14)
                    base=f.BASE+side*0xFAC
                    other_key=511 if key==258 else 258
                    f.put(base+0x18,2)
                    f.put(base+0x620,(f.descriptor(other_key)&~8191)|target)
                    f.put(base+0x624,(f.descriptor(key)&~8191)|target)
                    f.u.mem_write(CONTEXT,f.struct.pack('<HH',spell,side))
                    f.put(0x10C088+4*side,0)
                    for reg,value in ((f.UC_MIPS_REG_SP,f.STACK),(f.UC_MIPS_REG_V0,1),
                                      (UC_MIPS_REG_V1,4),(UC_MIPS_REG_S1,side),
                                      (UC_MIPS_REG_S2,CONTEXT)):
                        f.u.reg_write(reg,value)
                    start,stop=0xA1900,0xA193C
                    if spell==6782:
                        f.EXTRA_WRITE_RANGES += ((0x10CF8C,0x10CF90),)
                        f.u.reg_write(UC_MIPS_REG_S0,side)
                        f.u.reg_write(UC_MIPS_REG_S1,CONTEXT)
                        f.u.reg_write(f.UC_MIPS_REG_S3,base+4)
                        f.put(0x10D078,2)
                        f.put(0x10D07C,3)
                        f.put(0x10D080,4)
                        start,stop=0xA2C48,0xA2CA4
                    f.calls.clear()
                    f.u.emu_start(start,stop,count=4000)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC)==stop
                    if spell==6782:
                        assert [args for pc,args in f.calls if pc==0xCD700 and args[0]&0x7FFF==0x4D]==[
                            (0x4D|(side<<15),2,3,4)]
                    assert f.word(ACTION+4)==(spell<<16)|5
                    assert f.u.mem_read(ACTION+22,2)==bytes([0x40,3])
                    check_special_result(side,key,target,1,source_zone=12)
                    cases+=1
    print(f'PASS shared Fusion spells and Future Fusion: {cases} Fusion Deck-to-result replays with physical identity')


def check_revival_and_deck_results():
    f.EXTRA_CODE_RANGES += ((0x84C50,0x84C78),(0x82A00,0x82A3C),(0x82A44,0x82A8C))
    enable(0x219D8,0xE2D00,0xE2778,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
    cases=0
    for start,stop,zone,count,array,target,spell,flags in (
        (0x84C50,0x84C78,14,0x14,0x710,6344,4966,0x24),
        (0x84C50,0x84C78,14,0x14,0x710,4362,4966,0x24),
        (0x82A00,0x82A3C,13,0x10,0x3A0,4921,4921,4),
        (0x82A44,0x82A8C,13,0x10,0x3A0,4921,4921,4),
    ):
        for side in (0,1):
            for key in (258,511):
                setup()
                enable(0xDEA14)
                base=f.BASE+side*0xFAC
                other_key=511 if key==258 else 258
                f.put(base+count,2)
                f.put(base+array,(f.descriptor(other_key)&~8191)|target)
                descriptor=base+array+4
                f.put(descriptor,(f.descriptor(key)&~8191)|target)
                f.u.mem_write(CONTEXT,f.struct.pack('<HH',spell,side))
                f.EXTRA_ENDPOINTS.update({
                    0xDF158:lambda uc,args: descriptor if args[0]==key else 0,
                    0xDF81C:1,
                })
                f.put(0x10C088+4*side,0)
                for reg,value in (
                    (f.UC_MIPS_REG_SP,f.STACK),
                    (f.UC_MIPS_REG_V0,side if start==0x82A44 else 1),
                    (UC_MIPS_REG_V1,4),(f.UC_MIPS_REG_A0,side),
                    (UC_MIPS_REG_S0,side),(UC_MIPS_REG_S1,key),(UC_MIPS_REG_S2,CONTEXT),
                ):
                    f.u.reg_write(reg,value)
                f.u.emu_start(start,stop,count=4000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==stop
                assert f.word(ACTION+4)==flags,(hex(start),hex(f.word(ACTION+4)))
                assert f.u.mem_read(ACTION+22,2)==bytes([0x40,3])
                check_special_result(side,key,target,1,source_zone=zone)
                cases+=1
    print(f'PASS revival and Deck summon: {cases} physical source-to-result contrasts')


def check_shared_return_source_gate():
    f.EXTRA_CODE_RANGES += ((0x84B70,0x84C84),)
    enable(0x219D8,0xE2D00,0xE2778,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
    cases=0
    for side in (0,1):
        for spell,expected_source in ((4966,14),(6273,14),(6710,15)):
            for zone,count_offset,array_offset in ((14,0x14,0x710),(15,0x1C,0xA80)):
                setup()
                enable(0xDEA14)
                base=f.BASE+side*0xFAC
                source=base+array_offset
                f.put(base+count_offset,2)
                f.put(source,(f.descriptor(511)&~8191)|6344)
                f.put(source+4,(f.descriptor(258)&~8191)|6344)
                f.u.mem_write(CONTEXT,f.struct.pack('<HH',spell,side))
                f.EXTRA_ENDPOINTS.update({
                    0xA3118:258,0xDF158:source+4,0xE9A88:1,0xE9C9C:1,0xC08C4:0,
                })
                f.put(0x10C088+4*side,0)
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.u.reg_write(UC_MIPS_REG_S2,CONTEXT)
                f.calls.clear()
                stop=0x84C78 if zone==expected_source else 0x84C80
                f.u.emu_start(0x84B70,stop,count=4000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==stop
                if zone==expected_source:
                    assert [pc for pc,_ in f.calls if pc in (0xE9A88,0xE9C9C)]==[
                        0xE9A88 if zone==14 else 0xE9C9C]
                    assert f.word(ACTION+4)==0x24
                    check_special_result(side,258,6344,1,source_zone=zone)
                else:
                    assert not any(pc==0xDF158 for pc,_ in f.calls)
                    assert bytes(f.u.mem_read(ACTION,28))==bytes(28)
                cases+=1
    print(f'PASS shared return resolver: {cases} Graveyard versus banished gate and result contrasts')


def check_delegated_fusion_resolver():
    f.EXTRA_CODE_RANGES += (
        (0xA1E24,0xA1EA0),(0xA21C8,0xA21EC),(0xA10C4,0xA1120),
        (0xA18BC,0xA1960),(0xDEF2C,0xDEFA0),
    )
    enable(0x219D8,0x21BE4,0xE2D00,0xE2778,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
    cases=0
    for spell,target in ((6432,6344),(6433,6265),(6783,6734)):
        for side in (0,1):
            for key in (258,511):
                setup()
                enable(0xDEA14)
                base=f.BASE+side*0xFAC
                other_key=511 if key==258 else 258
                f.put(base+0x18,2)
                f.put(base+0x620,(f.descriptor(other_key)&~8191)|target)
                f.put(base+0x624,(f.descriptor(key)&~8191)|target)
                f.u.mem_write(CONTEXT,f.struct.pack('<HH',spell,side)+bytes(20))
                f.put(0x10D078,target)
                f.put(0x10D07C,key)
                f.put(0x10D080,2)
                f.put(0x10CF88,0x63)
                f.put(0x10C088+4*side,0)
                f.executed.clear()
                assert f.invoke(0xA1E24,(CONTEXT,0))==0
                assert {0xA21C8,0xA18E4,0xA1934,0xDEF2C}.issubset(f.executed)
                assert [args for pc,args in f.calls if pc==0xCD700 and args[0]&0x7FFF==0x4D]==[
                    (0x4D|(side<<15),target,key,2)]
                assert f.word(ACTION+4)==(spell<<16)|5
                assert f.u.mem_read(ACTION+22,2)==bytes([0x40,3])
                check_special_result(side,key,target,1,source_zone=12,subject_request=(target==6734))
                cases+=1
    f.EXTRA_CODE_RANGES += ((0xA211C,0xA21C8),)
    for selected_count in (0,1,2,3):
        setup()
        f.EXTRA_WRITE_RANGES += ((0x10D088,0x10D08C),)
        f.put(0x10D078,6265)
        f.put(0x10D080,2)
        f.put(0x10D088,selected_count)
        f.put(0x111CB4,0)
        f.u.reg_write(UC_MIPS_REG_S2,0)
        stop_hook=f.u.hook_add(UC_HOOK_CODE,lambda uc,*_: uc.emu_stop(),begin=0xA21D0,end=0xA21D0)
        try:
            f.u.emu_start(0xA211C,f.STOP,count=200)
        finally:
            f.u.hook_del(stop_hook)
        assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xA21D0
        assert f.u.reg_read(f.UC_MIPS_REG_V0)==(0x7D if selected_count<2 else 0x64)
        assert f.word(0x10D088)==(selected_count if selected_count<2 else 0)
    print('PASS Dragon Mirror: four native material count threshold contrasts')
    print(f'PASS delegated Fusion: {cases} Miracle/Dragon Mirror/Overload result and native self-request contrasts')


def check_defusion_material_returns():
    f.EXTRA_CODE_RANGES += ((0x87384,0x87408),(0x87674,0x87704),(0xA0530,0xA0590),(0xA0454,0xA0494))
    enable(0x21BE4,0xE2D00,0xE2778,0x213DC,0x1D54C,0xC0AF4,0xD7FD0)
    f.NATIVE_HELPERS.discard(0xA30AC)
    f.EXTRA_ENDPOINTS[0xA30AC]=0
    enable(0xA0530,0xA0454)
    cases=0
    for side in (0,1):
        for keys in ((258,511),(511,258)):
            setup()
            f.EXTRA_WRITE_RANGES += ((0x10CF8C,0x10CF90),)
            base=f.BASE+side*0xFAC
            f.put(base+0x14,3)
            cards=(6310,6311)
            decoy=(f.descriptor(37)&~8191)|cards[0]|0x8000
            f.put(base+0x710,decoy)
            for i,(card,physical) in enumerate(zip(cards,keys)):
                descriptor=(f.descriptor(physical)&~8191)|card|0x8000
                f.put(base+0x710+4*(2-i),descriptor)
                f.put(0x10D8EC+4*i,descriptor)
            f.u.mem_write(CONTEXT,f.struct.pack('<6H',5118,side,0,0,0,6344)+bytes(12))
            f.put(0x10CF88,0x7C)
            f.put(0x10CF8C,0)
            f.put(0x10C088+4*side,0)
            slots=[]
            for index,(card,key) in enumerate(zip(cards,keys)):
                enable(0xDEA14)
                f.executed.clear()
                next_phase=f.invoke(0x87384,(CONTEXT,))
                assert next_phase==(0x7C if index==0 else 0x7B)
                assert {0xA0454,0x876A8}.issubset(f.executed)
                assert f.word(0x10CF8C)==index+1
                assert (f.word(ACTION)>>23)==key and f.word(ACTION+4)==0x24
                slots.append((f.word(ACTION)>>1)&15)
                check_special_result(side,key,card,2-index,source_zone=14,reindex=False)
                f.put(0x10CF88,next_phase)
                assert f.word(base+0x14)==2-index
            assert len(set(slots))==2
            assert f.word(base+0x710)==decoy
            for slot,card,key in zip(slots,cards,keys):
                expected=(f.descriptor(key)&~8191)|card|0x8000
                assert f.word(base+0x30+20*slot)&~0x4000==expected
            cases+=1
    print(f'PASS De-Fusion material returns: {cases} two-material consecutive native sequences')


if __name__ == '__main__':
    run()
    check_constructor_source_projection()
    check_normal_tribute_material_mask()
    check_ritual_material_routes()
    check_valkyrion_material_routes()
    check_material_procedure_handoff()
    check_material_procedure_constructors()
    check_material_procedure_initializer()
    check_valkyrion_native_hand_selector()
    check_shared_ritual_resolver()
    check_fusion_spell_results()
    check_revival_and_deck_results()
    check_shared_return_source_gate()
    check_delegated_fusion_resolver()
    check_defusion_material_returns()
