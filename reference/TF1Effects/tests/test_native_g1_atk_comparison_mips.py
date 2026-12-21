#!/usr/bin/env python3
"""Exercise a decision caller using the original opposite-side maximum ATK."""
from test_native_g1_stat_entry_mips import POOL, a, configure, f, selection


def run():
    configure()
    f.EXTRA_CODE_RANGES += ((0x12D8, 0x17F0),)
    f.EXTRA_ENDPOINTS.update({0x6064: 0, 0xE2354: 1, 0xE3C50: 0,
                              0xE5020: 1, 0xFC120: 900})
    count = 0
    for owner in (0, 1):
        opponent = 1 - owner
        for slot in range(5):
            for bonus, expected in ((0, 0), (599, 0), (600, 0), (601, 1), (900, 1)):
                selection.init()
                f.EXTRA_WRITE_RANGES += ((POOL, POOL + 16),)
                f.u.mem_write(POOL, bytes(16))
                f.put(0x10C384, owner)
                a.q.field(opponent, slot, 6550, 1)
                if bonus:
                    f.u.mem_write(0x10D0C0, f.struct.pack(
                        '<4H', 0x36 | opponent << 15, 0x300 | slot, 6550, bonus))
                    a.call(0xCD8C4, ())
                result = a.call(0x1580, (owner, 1400, 0))
                assert result == expected, (owner, slot, bonus, result, f.word(f.BASE + owner * 0xFAC))
                assert all(pc in f.executed for pc in (0x1478, 0x143C, 0xEB5A8))
                assert [args[:2] for pc, args in f.calls if pc == 0xE5020] == [(opponent, slot)]
                count += 1
    print(f'PASS 5G10.208: {count} native maximum-ATK decision cases')


if __name__ == '__main__':
    run()
