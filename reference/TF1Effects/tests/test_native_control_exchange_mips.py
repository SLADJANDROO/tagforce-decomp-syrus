#!/usr/bin/env python3
"""Original control exchange submission and physical slot swap."""
from unicorn import UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1

from test_native_attack_group0_matcher_mips import f, native

ENTRY = 0xC2F54
CONSUMER = 0xD09D8


def descriptor(key, marker, head=0):
    return f.struct.pack('<5I', f.descriptor(key), marker, 1|(head<<16), 0, 0)


def run():
    f.EXTRA_CODE_RANGES += ((ENTRY, 0xC3068), (CONSUMER, 0xD0E88), (0xD9994, 0xD9A5C))
    f.EXTRA_ENDPOINTS.update({0xC2B74: 0, 0xC2C44: 0})
    native.enable(0xD9994)
    assert f.word(0x10A21C + 4 * 0x3E) == 0xCDCDC
    cases = 0
    for first_side in (0, 1):
        for first_slot in range(5):
            for second_slot in range(5):
                native.setup()
                f.COPY_SIZES.add(20)
                second_side = 1 - first_side
                first = f.BASE + first_side * 0xFAC + 0x30 + 20 * first_slot
                second = f.BASE + second_side * 0xFAC + 0x30 + 20 * second_slot
                f.EXTRA_WRITE_RANGES += ((first, first + 20), (second, second + 20))
                first_bytes = descriptor(258 + first_side, 0x1234, 1)
                second_bytes = descriptor(510 + second_side, 0x4321, 2)
                f.u.mem_write(first, first_bytes)
                f.u.mem_write(second, second_bytes)
                a = first_side | first_slot << 8
                b = second_side | second_slot << 8
                pool = f.BASE + 0x276C
                witness = f.BASE + 0x30 + 10 * 20
                f.u.mem_write(witness, descriptor(77, 0, 3))
                records = ((b,10,0),(a,11,0),(a,10,4),(b,11,5),(a,1,6),(0xA01,10,0))
                f.u.mem_write(pool+8,b''.join(f.struct.pack('<HBBHH',key,kind,0,0,nxt)
                                              for key,kind,nxt in records))
                f.EXTRA_WRITE_RANGES += ((pool,pool+56),)
                native.call(ENTRY, (first_side, a, b))
                command = [args for pc, args in f.calls if pc == 0xCD700]
                assert command == [(0x3E | first_side << 15, a, b, 0)]
                assert not any(pc == 0xA9E94 for pc, _ in f.calls)
                assert bytes(f.u.mem_read(first, 20)) == first_bytes
                assert bytes(f.u.mem_read(second, 20)) == second_bytes

                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *command[0]))
                rekeys = []

                def observe_rekey(uc, pc, size, data):
                    rekeys.append((uc.reg_read(UC_MIPS_REG_A0), uc.reg_read(UC_MIPS_REG_A1)))

                hook = f.u.hook_add(UC_HOOK_CODE, observe_rekey, begin=0xD9994, end=0xD9994)
                try:
                    f.put(0x10D8D0, 0)
                    native.call(CONSUMER, ())
                    assert f.word(0x10D8D0) == 1
                    assert len(rekeys)==3
                    assert not (f.word(first) & 0x1FFF) and not (f.word(second) & 0x1FFF)
                    f.put(0x10D8CC, 1)
                    native.call(CONSUMER, ())
                    assert f.word(0x10D8D0) == 2
                    native.call(CONSUMER, ())
                finally:
                    f.u.hook_del(hook)
                assert len(rekeys)==3 and rekeys[0][1] not in (a,b)
                temp=rekeys[0][1]
                assert rekeys==[(a,temp),(b,a),(temp,b)], (a,b,rekeys)
                assert f.struct.unpack('<H',f.u.mem_read(first+10,2))==(2,)
                assert f.struct.unpack('<H',f.u.mem_read(second+10,2))==(1,)
                assert f.struct.unpack('<H',f.u.mem_read(witness+10,2))==(3,)
                expected_keys=(a,b,b,a,a,0xA01)
                for node,((_,kind,nxt),key) in enumerate(zip(records,expected_keys),1):
                    assert bytes(f.u.mem_read(pool+8*node,8))==f.struct.pack('<HBBHH',key,kind,0,0,nxt)
                assert not f.word(0x10D8CC)
                identity_mask = 0x3FC03FFF
                assert f.word(first) & identity_mask == f.descriptor(510 + second_side) & identity_mask
                assert f.word(second) & identity_mask == f.descriptor(258 + first_side) & identity_mask
                cases += 1

    for side in (0, 1):
        for slot in range(5):
            native.setup()
            first = f.BASE + side * 0xFAC + 0x30 + 20 * slot
            f.u.mem_write(first, descriptor(258 + side, 0))
            native.call(ENTRY, (side, side | slot << 8, 1 - side))
            assert not any(pc == 0xCD700 for pc, _ in f.calls)
    print(f'PASS 5G10.244: {cases} original control exchange and 10 empty-slot cases')


if __name__ == '__main__':
    run()
