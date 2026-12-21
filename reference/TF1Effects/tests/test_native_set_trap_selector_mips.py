#!/usr/bin/env python3
"""Original field scan and physical selection of same-ID traps."""
from test_native_attack_group0_matcher_mips import f, native

ROW = 0x201400
PREDICATE = 0x201500
CARD = 5799
COPIES = ((5, 258), (9, 511))


def run():
    f.EXTRA_CODE_RANGES += ((0x10C20, 0x10FF0), (0x314B8, 0x315AC),
                            (0x2FA20, 0x2FB98), (0xC2454, 0xC24E4),
                            (0xA9E94, 0xAA018), (0x49ECC, 0x4A16C),
                            (0x6A070, 0x6A0BC), (0x571A0, 0x572B4),
                            (0xAAD84, 0xAB230))
    native.enable(0xD761C, 0xCD700, 0x6A070)
    f.EXTRA_ENDPOINTS.update({0xE0F04: 0, 0x66D68: 0, 0x64244: 1,
                              0x644DC: 1, 0x1BE94: 0, 0xEA330: 0, 0x6F40: 0,
                              0xE80AC: 1, 0xE7FD8: 0, 0xC0B88: 0})
    f.u.mem_write(ROW, f.struct.pack('<II', CARD, PREDICATE))
    cases = 0
    for owner in (0, 1):
        for admitted_slots in ((5,), (9,), (5, 9), ()):
            native.setup()
            f.kind = 23
            f.EXTRA_WRITE_RANGES += ((0x111CB8, 0x111CE8),)
            f.u.mem_write(0x111CB8, bytes(0x30))
            for slot, key in COPIES:
                native.q.field(owner, slot, CARD, active=0)
                field = f.BASE + owner * 0xFAC + 0x30 + 20 * slot
                f.put(field, (f.descriptor(key) & ~0x1FFF) | CARD)
            attacker = 1 - owner
            native.q.field(attacker, 2, 6092)
            f.put(0x10C5A0, attacker)
            f.put(0x10C5BC, 2)
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            native.call(0xA9E94, (0x12, 1))
            visited = []

            def predicate(uc, args):
                assert args[1] == 42
                card, source, serial = f.struct.unpack('<3H', uc.mem_read(args[0], 6))
                slot = (source >> 1) & 31
                assert (card, source & 1) == (CARD, owner)
                visited.append((slot, (serial >> 6) & 511))
                return int(slot in admitted_slots)

            f.EXTRA_ENDPOINTS[PREDICATE] = predicate
            assert native.call(0x10C20, (owner, ROW, 42)) == int(bool(admitted_slots))
            expected = COPIES[:1] if 5 in admitted_slots else COPIES
            assert visited == list(expected)
            assert f.word(0x111CC8) == int(bool(admitted_slots))
            if admitted_slots:
                slot = admitted_slots[0]
                assert f.word(0x111CDC) == f.word(0x111CD8) == owner
                assert f.word(0x111CE0) == slot and f.word(0x111CE4) == 0
                assert f.word(0x111CB8) == CARD
                assert f.word(0x111CBC) == dict(COPIES)[slot]
                assert f.word(0x111CD0) == 3
                status = f.BASE + owner * 0xFAC + 0x38 + 20 * slot
                f.EXTRA_WRITE_RANGES += ((status, status + 2),)
                f.put(0x10D05C, 11)
                assert native.call(0xAAD84, ()) == 1
                assert f.word(0x10D05C) == 30 and f.word(0x10CE70) == 0
                assert native.call(0xAAD84, ()) == 1
                assert 0xAB1B8 in f.executed and 0x2FA20 in f.executed
                assert f.word(0x10D068) == 1 and f.word(0x10D064) == 0
                assert f.word(0x111CC8) == 0
                assert f.word(0x10CE70) == 1
                card, source, serial = f.struct.unpack('<3H', f.u.mem_read(0x10C9E0, 6))
                assert (card, source & 1, (source >> 1) & 31, (serial >> 6) & 511) == (
                    CARD, owner, slot, dict(COPIES)[slot])
            else:
                assert 0x314B8 not in f.executed
                f.put(0x10D05C, 11)
                assert native.call(0xAAD84, ()) == 1
                assert f.word(0x10D05C) == 5
                assert f.word(0x10CE70) == 0
            cases += 1
    print(f'PASS 5G10.228: {cases} original same-ID field selector scenarios')


if __name__ == '__main__':
    run()
