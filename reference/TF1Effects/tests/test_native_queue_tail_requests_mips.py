#!/usr/bin/env python3
"""Verify the two direct tail jumps into the EU queue."""
import native_after_move_cases as native


def run():
    f = native.f
    f.EXTRA_CODE_RANGES += ((0x317C0, 0x31810),)
    registrations = (
        (0x100158, 0x1315, 13, 0x315F8, 0x317C0),
        (0x1001A8, 0x1449, 14, 0x315F8, 0x317C0),
        (0x1001B8, 0x144C, 14, 0x315F8, 0x317C0),
        (0x1001C8, 0x1452, 14, 0x315F8, 0x317C0),
        (0x1001D8, 0x1457, 14, 0x315F8, 0x317C0),
        (0x1001E8, 0x193A, 14, 0x31620, 0x317E8),
        (0x1001F8, 0x1AAC, 14, 0x31620, 0x317E8),
        (0x100208, 0x1B2C, 14, 0x31620, 0x317E8),
    )
    for site, *fields in registrations:
        assert [f.word(site - 12 + 4*i) for i in range(4)] == fields
    cases = 0
    for pc, prefix in ((0x317C0, 0x00500000), (0x317E8, 0x004E0000)):
        for owner in (0, 1):
            for card_id in (6092, 6550, 0x12345):
                for key in (0, 258, 511, 0x10203):
                    native.setup()
                    native.call(pc, (owner, card_id, key))
                    requests = [args[:3] for target, args in f.calls if target == 0x49E40]
                    assert requests == [(prefix | (owner << 31) | (card_id & 0xFFFF),
                                         (key & 0xFFFF) if pc == 0x317E8 else 0, 0)]
                    assert (requests[0][0] >> 25) & 63 == 0
                    assert (requests[0][0] >> 21) & 7 == 2
                    cases += 1
    print(f'PASS 5G10.211: {cases} original queue tail argument cases and eight registry references')


def check_feasibility():
    f = native.f
    f.EXTRA_CODE_RANGES += ((0x315F8, 0x316C8), (0xE93F0, 0xE9484))
    f.EXTRA_ENDPOINTS[0x65AE0] = 1
    f.EXTRA_ENDPOINTS[0xFC148] = lambda uc, args: int(args[0] == args[1])
    card = 0x193A
    for side in (0, 1):
        for matching in ((), (0,), (0, 2)):
            native.setup()
            state = f.BASE + side * 0xFAC
            f.put(state + 0x14, 3)
            keys = (258 + side, 260 + side, 262 + side)
            for i, key in enumerate(keys):
                descriptor = (f.descriptor(key) & ~8191) | (card if i in matching else 6092)
                f.put(state + 0x710 + i * 4, descriptor)
            other = f.BASE + (side ^ 1) * 0xFAC
            f.put(other + 0x14, 1)
            f.put(other + 0x710, (f.descriptor(362) & ~8191) | card)
            assert native.call(0x31620, (side, card)) == int(bool(matching))
            calls = [args[:3] for pc, args in f.calls if pc == 0x65AE0]
            assert calls == ([((side << 31) | 0x004E0000 | card, keys[matching[-1]], 0)]
                             if matching else [])
            assert native.call(0x315F8, (side, 0x1315)) == 1
            calls = [args[:3] for pc, args in f.calls if pc == 0x65AE0]
            assert calls == [((side << 31) | 0x00500000 | 0x1315, 0, 0)]
    print("PASS 12 off-field feasibility cases, including last matching Graveyard copy")


def check_registry_dispatch():
    f = native.f
    f.EXTRA_CODE_RANGES += ((0x31D18, 0x31DDC),)
    f.EXTRA_ENDPOINTS[0xDB044] = 0  # no separate copied-spell path
    for side in (0, 1):
        for admitted in (False, True):
            for zone, card, key, prefix in (
                (13, 0x1315, 258 + side, 0x00500000),
                (14, 0x1449, 258 + side, 0x00500000),
                (14, 0x193A, 258 + side, 0x004E0000),
            ):
                native.setup()
                f.EXTRA_ENDPOINTS[0x49E40] = int(admitted)
                result = native.call(0x31D18, (side, zone, card, key))
                assert result == int(admitted)
                assert 0x31DA0 in f.executed
                requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
                assert requests == [(prefix | side << 31 | card,
                                     key if prefix == 0x004E0000 else 0, 0)]
    print("PASS 12 off-field dispatch cases through the original 23-row registry")


def check_native_insertion():
    f = native.f
    native.enable(0x49E40, 0x49BB0)
    f.EXTRA_ENDPOINTS[0xDB044] = 0
    for side in (0, 1):
        for admitted in (False, True):
            native.setup()
            card, key = 0x193A, 258 + side
            f.EXTRA_ENDPOINTS[0x65AE0] = int(admitted)
            assert native.call(0x31D18, (side, 14, card, key)) == int(admitted)
            assert f.word(0x10CE70) == int(admitted)
            if admitted:
                record = f.u.mem_read(0x10C9E0, 24)
                queued_card, source, serial = f.struct.unpack_from('<3H', record)
                assert queued_card == card
                assert source == (2 << 12) | (14 << 1) | side
                assert (serial >> 6) & 511 == key
                assert f.struct.unpack_from('<I', record, 20)[0] == 0
    print("PASS four Graveyard dispatch-to-pending cases with controlled feasibility")


if __name__ == '__main__':
    run()
    check_feasibility()
    check_registry_dispatch()
    check_native_insertion()
