#!/usr/bin/env python3
"""Original summon-attempt publisher before the scheduler result."""
from test_native_attack_group0_matcher_mips import f, native


def run():
    f.EXTRA_CODE_RANGES += ((0x1D590, 0x1D910), (0xA9E94, 0xAA018))
    f.EXTRA_ENDPOINTS[0x4E140] = 0
    cases = 0
    for code in (0x1F, 0x20, 0x21):
        for side in (0, 1):
            for busy in (0, 1):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x10D0BC, 0x10D0BF))
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                f.u.mem_write(0x10D0A4, bytes(28))
                slot = 4
                key = 258 + side
                native.q.field(side, slot, 6092)
                field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                f.put(field, f.descriptor(key))
                f.u.mem_write(0x10D0A4, bytes([side | slot << 1]))
                f.u.mem_write(0x10D0BC, b'\x03')
                f.snapshot_queries[0x4E140] = busy
                assert native.call(0x1D590, (code,)) == 0
                assert f.word(0x10CFB0) == 1
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([code])
                payload = f.word(0x10CFD8)
                assert payload & 511 == key
                assert (payload >> 9) & 1 == side
                assert (payload >> 10) & 15 == slot
                assert bytes(f.u.mem_read(0x10D0BC, 1)) == bytes([7 if busy else 8])
                assert f.word(0x10CE70) == 0
                cases += 1
    print(f'PASS 5G10.251: {cases} original summon-attempt publication cases')


def check_action_replacement(code):
    f.EXTRA_CODE_RANGES += ((0x2161C, 0x219D8),)
    f.EXTRA_ENDPOINTS.update({0xFC168: 0, 0xBA284: 0})
    assert f.word(0x1EC78) == 0x0C007564
    assert f.word(0x1EC7C) == 0x24040020
    for side in (0, 1):
        for live_key in (258, 511):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.snapshot_queries[0x4E140] = 0
            field = f.BASE + side * 0xFAC + 0x30 + 4 * 20
            f.put(field, f.descriptor(258))
            if code == 0x1F:
                f.put(f.BASE + 0x1F6C + 4 * 258, 6092)
                f.u.reg_write(f.UC_MIPS_REG_T0, 0)
                native.call(0x2161C, (side, 258, 4, 0))
            else:
                native.call(0x2183C, (side, 4))
            action = f.word(0x10D0A4)
            assert (action >> 23, (action >> 8) & 8191) == (258, 6092)
            assert f.u.mem_read(0x10D0BB, 1)[0] & 7 == code - 0x1E
            f.put(field, f.descriptor(live_key))
            f.u.mem_write(0x10D0BC, b'\x03')
            assert native.call(0x1D590, (code,)) == 0
            assert f.u.mem_read(0x10CFB8, 1) == bytes([code])
            assert f.word(0x10CFD8) & 511 == live_key
            assert f.word(0x10D0A4) == action
    print(f'PASS four native attempt identity contrasts for {code:#04x}')


if __name__ == '__main__':
    run()
    check_action_replacement(0x1F)
    check_action_replacement(0x20)
