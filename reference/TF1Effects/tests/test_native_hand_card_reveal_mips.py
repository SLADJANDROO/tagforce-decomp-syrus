#!/usr/bin/env python3
"""Replay the individual Hand reveal request through the native dispatcher."""
import native_constructor_cases as native

f = native.f
PACKET = 0x10D0C0
ACTIVE = 0x10D8CC
STAGE = 0x10D8D0
STRIDE = 0xFAC


def run():
    native.enable(0xCD8C4, 0xD6C8C, 0xDF088)
    f.EXTRA_ENDPOINTS[0xCD700]=0
    f.EXTRA_CODE_RANGES += ((0xC0504,0xC0528),(0xD6C8C,0xD6D74))
    assert f.word(0x10A21C+4*0x51)==0xCDE0C
    cases=0
    for side in (0,1):
        for key in (258,511,401):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((STAGE,STAGE+4),)
            state=f.BASE+side*STRIDE
            f.put(state+0x0C,2)
            records=[f.descriptor(258),f.descriptor(511)]
            f.u.mem_write(state+0x120,f.struct.pack("<2I",*records))
            f.put(state+0x11C,0x81)
            native.call(0xC0504,(side,key))
            commands=[args for pc,args in f.calls if pc==0xCD700]
            assert commands==[(side<<15|0x51,key,0,0)]
            f.u.mem_write(PACKET,f.struct.pack("<4H",*commands[0]))
            f.put(ACTIVE,1)
            f.put(STAGE,0)
            native.call(0xCD8C4,())
            assert f.word(STAGE)==1 and f.word(state+0x11C)==0x81
            native.call(0xCD8C4,())
            expected=[(0x11,side,(258,511).index(key),0)] if key in (258,511) else []
            assert [args for pc,args in f.calls if pc==0xF7588]==expected
            assert f.word(state+0x11C)==(0x85 if expected else 0x81)
            assert f.word(STAGE)==2 and f.word(ACTIVE)==1
            f.snapshot_queries[0xF75D0]=1
            native.call(0xCD8C4,())
            assert f.word(ACTIVE)==1 and not any(pc==0xF7588 for pc,_ in f.calls)
            f.snapshot_queries[0xF75D0]=0
            native.call(0xCD8C4,())
            assert f.word(ACTIVE)==0 and not any(pc==0xF7588 for pc,_ in f.calls)
            assert f.word(state+0x0C)==2
            assert f.struct.unpack("<2I",f.u.mem_read(state+0x120,8))==tuple(records)
            assert f.word(f.BASE+(side^1)*STRIDE+0x11C)==0
            cases+=1
    print(f"PASS CMD51 keyed Hand reveal: {cases} contrasts, no zone move and no publish on missing key")


def check_hand_ui_cycle():
    native.enable(0xD6BF0)
    f.EXTRA_CODE_RANGES += ((0xD6BF0, 0xD6C8C),)
    assert f.word(0x10A21C + 4 * 0x53) == 0xCDE2C
    for site in (0x2E778, 0x2E980, 0x2ED2C, 0x83FB0):
        assert tuple(f.word(site + offset) for offset in range(-16, 8, 4)) == (
            0x34420053, 0x3044FFFF, 0x00002821, 0x00003021, 0x0C0335C0, 0x00003821,
        )
    for side in (0, 1):
        for count in (0, 1, 2, 5):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((STAGE, STAGE + 4), (ACTIVE, ACTIVE + 4))
            state = f.BASE + side * STRIDE
            f.put(state + 0x0C, count)
            array = state + 0x120
            records = f.struct.pack("<5I", *(f.descriptor(258+i) for i in range(5)))
            f.u.mem_write(array, records)
            f.u.mem_write(PACKET, f.struct.pack("<4H", side << 15 | 0x53, 0, 0, 0))
            f.put(ACTIVE, 1)
            f.put(STAGE, 0)
            for tick in range(34 if count >= 2 else 1):
                native.call(0xCD8C4, ())
                expected = [(7, side, 11, (tick//2) % count)] if count >= 2 and tick < 33 else []
                assert [args for pc, args in f.calls if pc == 0xF7588] == expected
                assert f.word(ACTIVE) == bool(expected)
                assert f.word(state + 0x0C) == count
                assert bytes(f.u.mem_read(array, len(records))) == records
    print("PASS CMD53: eight Hand UI cycles, 33 notifications when count >= 2, no card-state change")


if __name__=="__main__":
    run()
    check_hand_ui_cycle()
