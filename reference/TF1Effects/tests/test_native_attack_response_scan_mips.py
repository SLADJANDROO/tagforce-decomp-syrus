#!/usr/bin/env python3
"""Original pending-notification response availability scan."""
from test_native_attack_group0_matcher_mips import f, native


def run():
    f.EXTRA_CODE_RANGES += ((0xAA698, 0xAA7FC), (0xAA0C0, 0xAA62C),
                            (0x63FE0, 0x64150), (0xA9E94, 0xAA018))
    f.EXTRA_ENDPOINTS.update({0x644DC: 0, 0x64244: 0, 0xB8C28: 0})
    cases = 0
    for owner in (0, 1):
        for candidate_side in (0, 1):
            for slot, key in ((5, 258), (9, 511)):
                for eligibility in (0, 1):
                    for code, payload in ((0x12, 0), (0x12, 1), (0x1A, 1)):
                        for legal in (0, 1):
                            native.setup()
                            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                            f.u.mem_write(0x10CFA8, bytes(0xC4))
                            native.q.field(candidate_side, slot, 5799, active=0)
                            field = f.BASE + candidate_side * 0xFAC + 0x30 + slot * 20
                            f.put(field, (f.descriptor(key) & ~0x1FFF) | 5799)

                            def feasibility(uc, args):
                                card, source, serial = f.struct.unpack(
                                    '<3H', uc.mem_read(args[0], 6))
                                assert (card, source & 1, (source >> 1) & 31) == (
                                    5799, candidate_side, slot)
                                assert (serial >> 6) & 511 == key
                                return legal

                            f.EXTRA_ENDPOINTS[0x644DC] = feasibility
                            native.call(0xA9E94, (code, payload))
                            assert native.call(0xAA698, (owner, eligibility)) == (
                                legal and (not eligibility or code == 0x12))
                            assert (0xAA0C0 in f.executed) == bool(legal and eligibility)
                            assert f.word(0x10CE70) == 0
                            cases += 1
    print(f'PASS 5G10.229: {cases} original attack response scan scenarios')


if __name__ == '__main__':
    run()
