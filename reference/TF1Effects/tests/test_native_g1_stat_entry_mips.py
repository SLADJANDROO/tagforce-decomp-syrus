#!/usr/bin/env python3
"""Native stat entrypoint reads the slot and returns the computed output."""
from test_native_g1_stat_output_mips import a, f, selection, OUTPUT, RULES

POOL = f.BASE + 0x276C


def category(uc, args):
    uc.mem_write(args[2], bytes(4))
    return 0


def configure():
    f.EXTRA_CODE_RANGES += ((0xEAF98, 0xEE434), (0xD1568, 0xD15FC),
                            (0xD8AB0, 0xD8AE0), (0xD8D2C, 0xD8DEC),
                            (0xEEA04, 0xEEA24), (0xEEA44, 0xEEA64))
    f.EXTRA_ENDPOINTS.update(RULES)
    f.EXTRA_ENDPOINTS.update({0xEEE90: 0, 0xEF344: category, 0xEEA84: 0,
                              0xFC120: 2200, 0xFC128: 1400, 0xE7C30: 0, 0xE7EA4: 0,
                              0xFC358: 0, 0xFC370: 0, 0xE9568: 0, 0xEA9E4: 0, 0xDADC0: 0, 0xFC320: 0, 0xEEA24: 0})
    a.enable(0xDF3F0, 0xEEA04, 0xEEA44)

def run():
    configure()
    cases = 0
    for owner in (0, 1):
        for slot in (0, 2, 4):
            for bonuses in ((), (300,), (300, 900)):
                selection.init()
                f.EXTRA_WRITE_RANGES += ((POOL, POOL + 24),)
                f.u.mem_write(POOL, bytes(24))
                a.q.field(owner, slot, 6550, 1)
                for value in bonuses:
                    f.u.mem_write(0x10D0C0, f.struct.pack(
                        '<4H', (owner << 15) | 0x36, 0x300 | slot, 6550, value))
                    a.call(0xCD8C4, ())
                f.u.mem_write(OUTPUT, bytes(44))
                a.call(0xEB5A8, (owner, slot, OUTPUT))
                assert 0xEAF98 in f.executed
                assert f.word(OUTPUT) == 6550
                assert f.word(OUTPUT + 20) == 2200 + sum(bonuses)
                assert f.word(OUTPUT + 24) == 1400
                assert (0xED258 in f.executed) == bool(bonuses)
                assert a.call(0xEEA04, (owner, slot)) == 2200 + sum(bonuses)
                assert a.call(0xEEA44, (owner, slot)) == 1400
                other_slot = (slot + 1) % 5
                f.u.mem_write(OUTPUT, bytes(44))
                a.call(0xEB5A8, (owner, other_slot, OUTPUT))
                assert f.word(OUTPUT) == 0 and 0xEAF98 not in f.executed
                a.q.field(owner, other_slot, 6550, 1)
                a.call(0xEB5A8, (owner, other_slot, OUTPUT))
                assert f.word(OUTPUT + 20) == 2200
                assert 0xED258 not in f.executed
                cases += 1
    print(f'PASS 5G10.205: {cases} native stat entry-to-return cases and native getter checks')


if __name__ == '__main__':
    run()
