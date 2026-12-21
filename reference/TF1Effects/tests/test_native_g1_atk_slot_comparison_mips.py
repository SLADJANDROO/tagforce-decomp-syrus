#!/usr/bin/env python3
"""Drive the original comparison through the caller that reads the acting slot."""
from test_native_g1_stat_entry_mips import POOL, a, configure, f, selection


def run():
    configure()
    f.EXTRA_CODE_RANGES += ((0x12D8, 0x1C88),)
    f.EXTRA_ENDPOINTS.update({
        0x6064: 0, 0xE2354: 1, 0xE3C50: 0, 0xE5020: 1, 0xFC1C0: 0,
        0xFC120: lambda uc, args: 900 if args[0] == 6550 else 1400,
        0xFC128: 0,
    })
    cases = 0
    for owner in (0, 1):
        opponent = 1 - owner
        for slot in range(5):
            for face in (0, 1):
                for bonus, expected in ((600, 0), (601, 1)):
                    selection.init()
                    f.EXTRA_WRITE_RANGES += ((POOL, POOL + 16),)
                    f.u.mem_write(POOL, bytes(16))
                    f.put(0x10C384, owner)
                    a.q.field(owner, slot, 6092, face)
                    a.q.field(opponent, slot, 6550, 1)
                    f.u.mem_write(0x10D0C0, f.struct.pack(
                        '<4H', 0x36 | opponent << 15, 0x300 | slot, 6550, bonus))
                    a.call(0xCD8C4, ())
                    result = a.call(0x17F0, (owner, slot))
                    assert result == expected, (owner, slot, face, bonus, result)
                    assert (0x1C40 if not face else 0x1C24) in f.executed
                    assert all(pc in f.executed for pc in (0x1C54, 0x1580, 0x1478, 0xED258))
                    field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
                    assert f.u.mem_read(field + 8, 2) == f.struct.pack('<H', face)
                    f.EXTRA_ENDPOINTS[0xFC128] = lambda uc, args: 1500 if args[0] == 6092 else 0
                    result = a.call(0x17F0, (owner, slot))
                    assert result == (0xFFFFFFFF if bonus == 600 else 1)
                    assert f.u.mem_read(field + 8, 2) == f.struct.pack('<H', face)
                    f.EXTRA_ENDPOINTS[0xFC128] = 0
                    cases += 1
    print(f'PASS 5G10.209: {cases} native acting-slot comparison scenarios with two DEF inputs')


if __name__ == '__main__':
    run()
