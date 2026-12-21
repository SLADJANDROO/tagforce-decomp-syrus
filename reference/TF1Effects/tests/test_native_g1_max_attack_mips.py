#!/usr/bin/env python3
"""Verify the native highest-ATK scan with controlled eligibility predicates."""
from test_native_g1_stat_entry_mips import POOL, a, configure, f, selection


def run():
    configure()
    f.EXTRA_CODE_RANGES += ((0x12D8, 0x1578 + 8),)
    cases = 0
    for owner in (0, 1):
        for excluded in range(5):
            for policy in (0, 1):
                selection.init()
                f.EXTRA_WRITE_RANGES += ((POOL, POOL + 24),)
                f.u.mem_write(POOL, bytes(24))
                f.put(0x10C384, owner)
                high_slot = excluded
                low_slot = (excluded + 1) % 5
                blocked_slot = (excluded + 2) % 5
                for slot, bonus in ((high_slot, 900), (low_slot, 300), (blocked_slot, 1500)):
                    a.q.field(owner, slot, 6550, 1)
                    f.u.mem_write(0x10D0C0, f.struct.pack(
                        '<4H', 0x36 | owner << 15, 0x300 | slot, 6550, bonus))
                    a.call(0xCD8C4, ())
                eligible = {high_slot, low_slot}

                def eligibility(uc, args):
                    assert args[0] == owner and args[2] == 1
                    return int(args[1] in eligible)

                f.EXTRA_ENDPOINTS.update({0xE4ED0: eligibility, 0xE5020: eligibility})
                assert a.call(0x1478, (owner, excluded, policy)) == 2500
                predicate = 0xE4ED0 if policy else 0xE5020
                assert sorted(args[1] for pc, args in f.calls if pc == predicate) == sorted(
                    [low_slot, blocked_slot])
                assert a.call(0x1478, (owner, 255, policy)) == 3100
                eligible.clear()
                assert a.call(0x1478, (owner, 255, policy)) == 0xFFFFFFFF
                cases += 1
    print(f'PASS 5G10.207: {cases} highest-ATK scenarios, three scans each')


if __name__ == '__main__':
    run()
