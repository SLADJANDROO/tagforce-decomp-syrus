#!/usr/bin/env python3
"""Exercise original 0x36 record allocation and field-chain insertion."""
from unicorn import UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3, UC_MIPS_REG_T0, UC_MIPS_REG_V0

import native_g1_selection_cases as selection

a, f = selection.a, selection.f
POOL = f.BASE + 0x276C


def run():
    f.EXTRA_CODE_RANGES += ((0xD1568, 0xD15FC), (0xD8AB0, 0xD8AE0),
                            (0xD8D2C, 0xD8DEC))
    f.EXTRA_ENDPOINTS[0xD8DEC] = 0
    cases = 0
    assert f.word(0x10A21C + 0x36 * 4) == 0xCDC5C
    assert f.word(0xCDC5C) == 0x0C03455A
    for owner in (0, 1):
        for slot in (0, 2, 4):
            for prior in (0, 1, 2):
                for bonus in (0, 300, 1500):
                    selection.init()
                    f.EXTRA_WRITE_RANGES += ((POOL, POOL + 32),)
                    f.u.mem_write(POOL, bytes(32))
                    head = f.BASE + owner * 0xFAC + 0x3A + 20 * slot
                    if prior:
                        f.u.mem_write(head, f.struct.pack('<H', 1))
                    for index in range(1, prior + 1):
                        link = index + 1 if index < prior else 0
                        f.u.mem_write(POOL + 8 * index,
                                      f.struct.pack('<HBBHH', 6092, 2, 0, 21, link))
                    f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x36 | owner << 15,
                                                         0x300 | slot, 6550, bonus))
                    f.put(0x10D8CC, 1)
                    a.call(0xCD8C4, ())
                    assert all(pc in f.executed for pc in (0xD1568, 0xD8D2C, 0xD8AB0))
                    link_address = POOL + prior * 8 + 6 if prior else head
                    assert f.struct.unpack('<H', f.u.mem_read(link_address, 2))[0] == prior + 1
                    assert bytes(f.u.mem_read(POOL + 8 * (prior + 1), 8)) == (
                        f.struct.pack('<HBBHH', 6550, 3, 0, bonus, 0))
                    assert f.word(0x10D8CC) == 0
                    assert [args for pc, args in f.calls if pc == 0xF7588] == [(0x24, 0, 0, 0)]
                    cases += 1

        selection.init()
        f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x36 | owner << 15,
                                             0x302, 0x8000 | 6550, 900))
        f.put(0x10D8CC, 1)
        a.call(0xCD8C4, ())
        assert [args for pc, args in f.calls if pc == 0xD8DEC] == [(4 + owner, 3, 6550, 900)]
        assert 0xD8D2C not in f.executed
        cases += 1
    print(f'PASS 5G10.197: {cases} native 0x36 dispatch and record cases')


def check_relation_commit():
    f.EXTRA_CODE_RANGES += ((0xD4534, 0xD466C),)
    assert f.word(0x10A21C + 0x42 * 4) == 0xCDD1C
    assert f.word(0xCDD1C) == 0x0C03514D
    cases = 0
    for source in (0, 1):
        for target in (0, 1):
            for kind in (10, 11):
                for prior in (0, 1):
                    selection.init()
                    f.EXTRA_WRITE_RANGES += ((POOL, POOL + 32),)
                    f.u.mem_write(POOL, bytes(32))
                    source_ref = source | 6 << 8
                    target_ref = target | 2 << 8
                    source_field = f.BASE + source * 0xFAC + 0x30 + 6 * 20
                    target_field = f.BASE + target * 0xFAC + 0x30 + 2 * 20
                    f.put(source_field, f.descriptor(258))
                    f.put(target_field, f.descriptor(511))
                    head = target_field + 10
                    if prior:
                        f.u.mem_write(head, f.struct.pack('<H', 1))
                        f.u.mem_write(POOL + 8, f.struct.pack('<HBBHH', 6092, 2, 0, 21, 0))
                    f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x42, source_ref, target_ref, kind))
                    f.put(0x10D8CC, 1)
                    f.put(0x10D8D0, 0)
                    a.call(0xCD8C4, ())
                    assert f.word(0x10D8D0) == 1 and 0xD4630 not in f.executed
                    f.snapshot_queries[0xF75D0] = 1
                    a.call(0xCD8C4, ())
                    assert f.word(0x10D8CC) == 1 and 0xD4630 not in f.executed
                    f.snapshot_queries[0xF75D0] = 0
                    boundary = []

                    def inspect_record_call(uc, pc, size, unused):
                        if pc == 0xD8D2C:
                            registers = (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2,
                                         UC_MIPS_REG_A3, UC_MIPS_REG_T0)
                            boundary.append(tuple(uc.reg_read(reg) for reg in registers))
                        else:
                            boundary.append(uc.reg_read(UC_MIPS_REG_V0))

                    hooks = [f.u.hook_add(UC_HOOK_CODE, inspect_record_call, begin=pc, end=pc)
                             for pc in (0xD8D2C, 0xD4638)]
                    try:
                        a.call(0xCD8C4, ())
                    finally:
                        for hook in hooks:
                            f.u.hook_del(hook)
                    assert boundary == [(target, 2, kind, source_ref, 0), prior + 1]
                    assert 0xD4630 in f.executed and 0xD8DD4 in f.executed
                    link = POOL + 14 if prior else head
                    assert f.struct.unpack('<H', f.u.mem_read(link, 2))[0] == prior + 1
                    assert bytes(f.u.mem_read(POOL + 8 * (prior + 1), 8)) == (
                        f.struct.pack('<HBBHH', source_ref, kind, 0, 0, 0))
                    assert f.word(0x10D8CC) == 0
                    cases += 1
    print(f'PASS 5G10.282: {cases} original CMD42 relation commit cases')


def check_internal_record_5346():
    f.EXTRA_CODE_RANGES += ((0x8BCA0,0x8BCF0),(0xC04EC,0xC0504),(0xC14B4,0xC14E4))
    a.enable(0xC04EC,0xC14B4)
    cases=0
    for side in (0,1):
        for serial in (0,258,511):
            selection.init()
            f.EXTRA_WRITE_RANGES += ((POOL,POOL+32),)
            f.u.mem_write(POOL,bytes(32))
            context=0x201400
            f.u.mem_write(context,f.struct.pack('<HBBH',5346,side,0,serial<<6))
            a.call(0x8BCA0,(context,))
            commands=[args for pc,args in f.calls if pc==0xCD700]
            assert commands==[(0x36 | side<<15,0x10B,5346,serial)]
            a.call(0xC04EC,(side,5346,2,0))
            commands=[args for pc,args in f.calls if pc==0xCD700]
            assert commands==[(0x36 | side<<15,0x20B,5346,0)]
            for kind,value in ((1,serial),(2,0)):
                f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x36 | side<<15,
                                                     kind<<8 | 11,5346,value))
                f.put(0x10D8CC,1)
                a.call(0xCD8C4,())
                assert f.word(0x10D8CC)==0
                assert f.u.mem_read(POOL+kind*8,6)==f.struct.pack('<HBBH',5346,kind,0,value)
            head=f.BASE+side*0xFAC+0x3A+11*20
            assert f.struct.unpack('<H',f.u.mem_read(head,2))==(1,)
            assert f.struct.unpack('<H',f.u.mem_read(POOL+14,2))==(2,)
            cases+=1
    print(f'PASS native 5346 slot-11 record producers and commit: {cases} cases')


def check_super_rejuvenation_resolve():
    f.EXTRA_CODE_RANGES += ((0x8D2B4,0x8D330),)
    f.EXTRA_ENDPOINTS[0xBEBFC]=0
    cases=0
    for side in (0,1):
        for count in (0,1,3):
            selection.init()
            context=0x201400
            f.u.mem_write(context,f.struct.pack('<HBB',5346,side,0))
            f.put(context+20,count)
            f.EXTRA_WRITE_RANGES += ((0x10CF88,0x10CF90),)
            f.put(0x10CF88,128)
            f.put(0x10CF8C,99)
            for remaining in range(count,-1,-1):
                expected=127 if remaining else 0
                assert a.call(0x8D2B4,(context,))==expected
                assert [args[:2] for pc,args in f.calls if pc==0xBEBFC]==(
                    [(side,1)] if remaining else [])
                assert f.word(0x10CF8C)==max(0,remaining-1)
                f.put(0x10CF88,127)
            f.put(0x10CF88,126)
            f.put(0x10CF8C,99)
            assert a.call(0x8D2B4,(context,))==0
            assert not any(pc==0xBEBFC for pc,_ in f.calls)
            assert f.word(0x10CF8C)==99
            cases+=1
    print(f'PASS Super Ringiovanimento group-2 resolver: {cases} draw-loop contrasts')


if __name__ == '__main__':
    run()
    check_relation_commit()
    check_internal_record_5346()
    check_super_rejuvenation_resolve()
