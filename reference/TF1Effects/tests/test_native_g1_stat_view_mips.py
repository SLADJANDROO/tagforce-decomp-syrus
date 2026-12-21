#!/usr/bin/env python3
"""Exercise native viewpoint dispatch and its visible/estimated stat outputs."""
from test_native_g1_stat_entry_mips import OUTPUT, POOL, a, configure, f, selection


def run():
    configure()
    f.EXTRA_CODE_RANGES += ((0x12D8, 0x1478),)
    cases = 0
    for owner in (0, 1):
        for slot in range(5):
            for visible in (False, True):
                selection.init()
                f.EXTRA_WRITE_RANGES += ((POOL, POOL + 16), (0x10C384, 0x10C388))
                f.u.mem_write(POOL, bytes(16))
                a.q.field(owner, slot, 6550, 1, 0x80 if visible else 0)
                f.u.mem_write(0x10D0C0, f.struct.pack(
                    '<4H', 0x36 | owner << 15, 0x300 | slot, 6550, 900))
                a.call(0xCD8C4, ())
                field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
                f.u.mem_write(field + 8, bytes(2))
                f.put(0x10C384, 1 - owner)
                for level, estimate in ((4, (1200, 1000)), (5, (2100, 1800))):
                    f.EXTRA_ENDPOINTS[0xFC100] = level
                    f.u.mem_write(OUTPUT, b'\xa5' * 44)
                    a.call(0x143C, (owner, slot, OUTPUT))
                    assert (0xEB5A8 in f.executed) == visible
                    assert f.word(OUTPUT) == (6550 if visible else 0)
                    assert (f.word(OUTPUT + 20), f.word(OUTPUT + 24)) == (
                        (3100, 1400) if visible else estimate)
                    assert f.u.mem_read(field + 8, 2) == bytes(2)
                f.put(0x10C384, owner)
                a.call(0x143C, (owner, slot, OUTPUT))
                assert 0x12D8 in f.executed and 0xEB5A8 in f.executed
                assert (f.word(OUTPUT + 20), f.word(OUTPUT + 24)) == (3100, 1400)
                assert f.u.mem_read(field + 8, 2) == bytes(2)
                f.put(0x10C384, 1 - owner)
                f.u.mem_write(field + 8, b'\x01\x00')
                a.call(0x143C, (owner, slot, OUTPUT))
                assert 0x1420 in f.executed and 0xEB5A8 in f.executed
                assert (f.word(OUTPUT + 20), f.word(OUTPUT + 24)) == (3100, 1400)
                assert f.u.mem_read(field + 8, 2) == b'\x01\x00'
                cases += 1
    assert cases == 20
    print(f'PASS 5G10.206: {cases} viewpoint scenarios, four queries per scenario')


if __name__ == '__main__':
    run()
