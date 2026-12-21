#!/usr/bin/env python3
"""Original local publication into the group-0 candidate matcher."""
import native_after_move_cases as native
from test_native_sakuretsu_masked_movement_mips import configure_movement

f = native.f


ACTIVE_ENTRY = 0x10CCE0


def configure_dispatch():
    f.EXTRA_CODE_RANGES += ((0xA4988, 0xA49B4), (0xA2D1C, 0xA2E18), (0xA2EAC, 0xA300C),
                            (0xA3174, 0xA32E0), (0xC45C8, 0xC45F0),
                            (0x7835C, 0x7837C), (0x780D8, 0x78168),
                            (0x48F78, 0x48FD8), (0xCA1AC, 0xCA218))
    native.enable(0xA2EAC, 0xA3174, 0x48F78, 0xCA1AC, 0xCD700)
    f.EXTRA_ENDPOINTS.update({0xE8290: 1, 0xCA0C0: 0})


def check_dispatch(accepted, pending, attacker, replace_attacker, movement, frame, early_frame):
    native.call(0x4DE54, ())
    assert f.word(0x10CE60) == int(accepted)
    assert f.word(0x10CE70) == 0
    if not accepted:
        return
    assert bytes(f.u.mem_read(ACTIVE_ENTRY, 24)) == pending

    field = f.BASE + attacker * 0xFAC + 0x30 + 2 * 20
    # Match the original fixture’s physical key parity to the card owner.
    attacker_key = 136 + attacker
    f.put(field, f.descriptor(attacker_key))
    f.u.mem_write(f.BASE + 0x1F6D + 4 * attacker_key, b'\x20')
    assert native.call(0x496C4, (ACTIVE_ENTRY,)) == 1
    assert 0xA4988 in f.executed
    operand = f.struct.unpack('<H', f.u.mem_read(ACTIVE_ENTRY + 8, 2))[0]
    assert operand == attacker | (2 << 1) | (attacker_key << 5) | (1 << 14)
    assert f.word(ACTIVE_ENTRY + 20) == f.struct.unpack_from('<I', pending, 20)[0]

    if replace_attacker:
        f.put(field, f.descriptor(attacker_key + 2))
    mask = 1 << (16 * attacker + 2)
    if movement:
        f.EXTRA_ENDPOINTS.pop(0xCA0C0)
        f.EXTRA_ENDPOINTS[0xA9E94] = 0
        f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450),)
        f.EXTRA_ENDPOINTS[0xC7B2C] = lambda uc, args: f.put(0x110448, mask) or 0
    else:
        f.snapshot_queries[0xCA0C0] = mask
    if frame:
        f.put(0x10CF84, 0 if early_frame else 5)
        f.put(0x10CE64, 0)
        f.put(0x111C7C, 0)
        if early_frame:
            for before, after in ((0, 2), (2, 4), (4, 5)):
                assert f.word(0x10CF84) == before
                assert native.call(0x4BA48, ()) == 1
                assert f.word(0x10CF84) == after
                assert not f.dispatches
        assert native.call(0x4BA48, ()) == 1
        assert f.word(0x10CF84) == 6 and f.word(0x10CF88) == 128
        assert f.word(0x10CE6C) == ACTIVE_ENTRY and not f.dispatches
        assert native.call(0x4BA48, ()) == 1
        assert f.dispatches == [(ACTIVE_ENTRY, 0, 128)]
        assert f.word(0x10CF84) == 7 and f.word(0x10CF88) == 0
    else:
        assert native.call(0x49744, (ACTIVE_ENTRY, 0)) == 0
    assert 0x7835C in f.executed
    if movement:
        assert (0xCA0C0 in f.executed) == (not replace_attacker)
        assert f.word(0x10D8C8) == (1 if replace_attacker else 2)
        assert f.struct.unpack("<4H", f.u.mem_read(0x10D0C8, 8)) == (
            0x29 | attacker << 15, 2, attacker_key, 1)
        if not replace_attacker:
            assert f.struct.unpack('<4H', f.u.mem_read(0x10D0D0, 8)) == (
                0x31 | attacker << 15, 2, 0x10E, attacker_key)
        native.drain()
        gy = f.BASE + attacker * 0xFAC
        assert f.word(gy + 0x14) == int(not replace_attacker)
        assert f.word(f.BASE + (1 - attacker) * 0xFAC + 0x14) == 0
        if replace_attacker:
            assert f.word(field) == f.descriptor(attacker_key + 2)
        else:
            assert f.word(field) & 0x1FFF == 0
            identity_mask = 0x1FFF | (1 << 13) | (0xFF << 22)
            assert f.word(gy + 0x710) & identity_mask == f.descriptor(attacker_key)
        return
    assert [args[:2] for pc, args in f.calls if pc == 0xCA0C0] == (
        [] if replace_attacker else [(ACTIVE_ENTRY, mask)])


def confirm_set_trap(owner, slot, key):
    # The selected position is base plus offset. The original helper
    # temporarily sets the zero status halfword at field + 8.
    status = f.BASE + owner * 0xFAC + 0x38 + slot * 20
    f.u.mem_write(status, bytes(2))
    f.EXTRA_WRITE_RANGES += ((status, status + 2), (0x111CB8, 0x111CE8))
    f.put(status - 8, (f.descriptor(key) & ~0x1FFF) | 5799)
    f.put(0x111CD8, owner)
    native.call(0x314B8, (owner, 5, slot - 5, 0))
    assert f.word(0x111CB8) == 5799
    assert f.word(0x111CBC) == key
    assert f.word(0x111CC8) == 1
    native.call(0x2FA20, (0,))
    assert all(pc in f.executed for pc in (0xC2454, 0x2FB60, 0x49ECC))
    assert f.word(0x111CC8) == 0
    assert bytes(f.u.mem_read(status, 2)) == bytes(2)
    assert f.word(0x10D8C8) == 1
    assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == (
        0x35 | owner << 15, slot, 1, 4)


def run(via_activation=False, dispatch=False, replace_attacker=False, movement=False, frame=False, field_confirmation=False, early_frame=False):
    f.EXTRA_CODE_RANGES += ((0xA9E94, 0xAA018), (0x49ECC, 0x4A16C),
                            (0x6A070, 0x6A0BC), (0x571A0, 0x572B4),
                            (0x2FCB8, 0x2FDD4))
    native.enable(0x6A070)
    f.EXTRA_ENDPOINTS.update({0xE80AC: 1, 0xE7FD8: 0, 0xC0B88: 0})
    if dispatch:
        configure_dispatch()
    if movement:
        configure_movement(native_route=True)
        f.EXTRA_CODE_RANGES += ((0xD1D80, 0xD203C),)
    if frame:
        f.EXTRA_ENDPOINTS.update({0x4A42C: 1, 0xFC108: 0})
    if field_confirmation:
        f.EXTRA_CODE_RANGES += ((0x2FA20, 0x2FB98), (0xC2454, 0xC24E4),
                                (0x314B8, 0x315AC))
        native.enable(0xCD700, 0xD761C)
        if frame:
            f.EXTRA_CODE_RANGES += ((0xD11FC, 0xD1568),)
    if early_frame:
        f.EXTRA_CODE_RANGES += ((0x4BDC8, 0x4D088),)
        f.EXTRA_ENDPOINTS.update({0x66ED0: 0, 0xA32E0: 0, 0xFC188: 0})
    sequences = (
        (False, ((0x12, 0),), None),
        (False, ((0x12, 1),), 1),
        (False, ((0x13, 1),), None),
        (False, ((0x24, 0),), None),
        (True, ((0x24, 0), (0x12, 258)), 258),
        (True, ((0x12, 258), (0x24, 0)), 258),
        (False, ((0x12, 511), (0x12, 258)), 258),
        (True, ((0x13, 7), (0x12, 0), (0x12, 258), (0x12, 511)), 258),
        (True, ((0x12, 511), (0x12, 258)), 511),
        (False, (), None),
    )
    cases = 0
    for owner in (0, 1):
        for attacker in (0, 1):
            for slot in (5, 9):
                for key in (258, 511):
                    for append, entries, expected_payload in sequences:
                        native.setup()
                        f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                        f.u.mem_write(0x10CFA8, bytes(0xC4))
                        native.q.field(owner, slot, 5799)
                        f.put(0x10C5A0, attacker)
                        native.q.field(attacker, 2, 6092, active=1)
                        f.put(0x10C5BC, 2)
                        f.put(0x10CFA8, int(append))
                        if movement:
                            f.EXTRA_ENDPOINTS.pop(0xA9E94, None)
                            f.EXTRA_ENDPOINTS[0xCA0C0] = 0
                            for player in (0, 1):
                                f.put(f.BASE + player * 0xFAC + 0x14, 0)
                            f.put(0x111C60, owner)
                        for code, payload in entries:
                            native.call(0xA9E94, (code, payload))
                        buffered = entries if append else entries[-1:]
                        assert f.word(0x10CFB0) == len(buffered)
                        for index, (code, payload) in enumerate(buffered):
                            assert bytes(f.u.mem_read(0x10CFB8 + index, 1)) == bytes([code])
                            assert f.word(0x10CFD8 + 4 * index) == payload
                        header = (owner << 31) | (slot << 16) | 5799
                        if field_confirmation:
                            confirm_set_trap(owner, slot, key)

                        elif via_activation:
                            f.EXTRA_WRITE_RANGES += ((0x111CC8, 0x111CCC),)
                            for address, value in ((0x111CB8, 5799), (0x111CBC, key),
                                                   (0x111CC8, 1), (0x111CD4, 2),
                                                   (0x111CDC, owner), (0x111CE8, slot)):
                                f.put(address, value)
                            native.call(0x2FCB8, (1, 0))
                            assert 0x49ECC in f.executed
                            assert f.word(0x111CC8) == 0
                        else:
                            native.call(0x49ECC, (header, key))
                        accepted = expected_payload is not None and attacker != owner
                        assert 0x6A070 in f.executed
                        assert (0x49BB0 in f.executed) == accepted
                        assert f.word(0x10CE70) == int(accepted)
                        if accepted:
                            entry = bytes(f.u.mem_read(0x10C9E0, 24))
                            card, source, serial = f.struct.unpack_from('<3H', entry)
                            assert (card, source & 1, (source >> 1) & 31) == (5799, owner, slot)
                            assert (source >> 6) & 63 == 0x12
                            assert (serial >> 6) & 511 == key
                            assert f.struct.unpack_from('<I', entry, 20)[0] == expected_payload, (entries, entry.hex())
                        if field_confirmation and frame:
                            native.drain()
                            status = f.BASE + owner * 0xFAC + 0x38 + slot * 20
                            assert bytes(f.u.mem_read(status, 2)) == b"\x01\x00"
                        if dispatch:
                            check_dispatch(accepted, entry if accepted else None,
                                           attacker, replace_attacker, movement, frame, early_frame)
                        cases += 1
    path = 'via activation callback' if via_activation else 'direct matcher'
    if dispatch:
        path += ', promotion and registry dispatch'
        path += ", replaced attacker" if replace_attacker else ", unchanged attacker"
    milestone = '5G10.222' if dispatch else '5G10.221'
    if movement:
        milestone = '5G10.223'
        path += ', movement FIFO'
    if frame:
        milestone = '5G10.224'
        path += ', native chain stages 5–6'
    if field_confirmation:
        milestone = '5G10.225'
        path = 'set-trap confirmation'
        if frame:
            milestone = '5G10.226'
            path += ', command 0x35 and native chain stages 5–6'
    if early_frame:
        milestone = '5G10.227'
        path += ', early frame'
    print(f'PASS {milestone}: {cases} original publication-to-group-0 cases ({path})')


if __name__ == '__main__':
    run()
    run(via_activation=True)
    run(via_activation=True, dispatch=True)
    run(via_activation=True, dispatch=True, replace_attacker=True)
    run(via_activation=True, dispatch=True, movement=True)
    run(via_activation=True, dispatch=True, replace_attacker=True, movement=True)
    run(via_activation=True, dispatch=True, movement=True, frame=True)
    run(via_activation=True, dispatch=True, replace_attacker=True, movement=True, frame=True)
    run(field_confirmation=True)
    run(field_confirmation=True, dispatch=True, movement=True, frame=True)
    run(field_confirmation=True, dispatch=True, replace_attacker=True,
        movement=True, frame=True)
    run(field_confirmation=True, dispatch=True, movement=True, frame=True,
        early_frame=True)
    run(field_confirmation=True, dispatch=True, replace_attacker=True,
        movement=True, frame=True, early_frame=True)
