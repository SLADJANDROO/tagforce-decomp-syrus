#!/usr/bin/env python3
"""Native 6825 row under the pending-event matcher, with controlled DB leaves."""
from test_native_attack_group0_matcher_mips import f, native

CARD = 6825
ROW = 0x104DE4


def run():
    f.EXTRA_CODE_RANGES += ((0xA9E94, 0xAA018), (0x49ECC, 0x4A16C),
                            (0x77E20, 0x77F48))
    f.EXTRA_ENDPOINTS.update({0xE37B8: 0, 0xC0B88: 0})
    assert (f.word(ROW), f.word(ROW + 12)) == (CARD, 0x77E20)
    cases = 0
    for owner in (0, 1):
        for key in (258, 511):
            for code in (0x16, 0x1B, 0x1C):
                for destination in (11, 14, 15):
                    for occupied in (2, 3):
                        for reason_bit in (0, 1):
                            native.setup()
                            f.kind = 9
                            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                            f.u.mem_write(0x10CFA8, bytes(0xC4))
                            f.put(f.BASE + 0x1F6C + 4*key, 5799)

                            def field_predicate(uc, args):
                                assert args[0] == 1 - owner
                                return int(5 <= args[1] < 5 + occupied)

                            f.EXTRA_ENDPOINTS[0xE37B8] = field_predicate
                            payload = key | owner << 9 | reason_bit << 15 | destination << 19
                            native.call(0xA9E94, (code, payload))
                            native.call(0x49ECC, (owner << 31 | 5 << 16 | CARD, 137))
                            assert 0x77E20 in f.executed
                            admitted = reason_bit and code in (0x16, 0x1B) and destination == 14 and occupied == 3
                            assert f.word(0x10CE70) == int(admitted)
                            if admitted:
                                assert f.word(0x10C9E0 + 20) == payload
                            cases += 1
    print(f'PASS 5G10.233: {cases} original group-0 movement admission cases')


if __name__ == '__main__':
    run()
