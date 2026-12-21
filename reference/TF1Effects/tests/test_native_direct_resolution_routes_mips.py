#!/usr/bin/env python3
"""Execute direct dispatch callers outside the chain-acceptance hooks."""
import native_after_move_cases as native

f = native.f
DISPATCH = 0x49744
ACTIVE = 0x10CCE0
STAGE = 0x10C9DF
RESULT = 0x10CF88


def active_record_dispatch():
    for depth in (0, 2):
        for stage in (0, 1, 2):
            for result in (0, 127):
                native.setup()
                record = ACTIVE + depth * 24
                f.put(0x10CE64, depth)
                f.u.mem_write(STAGE, bytes([stage]))
                f.EXTRA_WRITE_RANGES += ((STAGE, STAGE + 1), (RESULT, RESULT + 12))
                f.EXTRA_ENDPOINTS[DISPATCH] = result
                native.call(0x2F7B8, ())
                dispatches = [args[:2] for pc, args in f.calls if pc == DISPATCH]
                if stage == 2:
                    assert not dispatches
                    assert 0x2F898 in f.executed
                else:
                    assert dispatches == [(record, record - 24 if depth else 0)]
                    assert f.word(0x10CE6C) == record
                    assert f.word(RESULT) == result
                    assert f.u.mem_read(STAGE, 1)[0] == (2 if result == 0 else 1)
    print('PASS direct active-record dispatch: 12 depth/stage/return cases')


def substituted_card_dispatch():
    context, source = 0x201400, 0x201440
    for copied_id in (4844, 5799):
        for result in (0, 127):
            native.setup()
            f.put(context, 6206 | (0xABCD << 16))
            f.put(source, copied_id)
            f.EXTRA_WRITE_RANGES += ((context, context + 2),)

            def dispatch(uc, args):
                assert args[:2] == (context, source)
                assert f.word(context) == copied_id | (0xABCD << 16)
                return result

            f.EXTRA_ENDPOINTS[DISPATCH] = dispatch
            assert native.call(0x9BFD8, (context, source)) == result
            assert sum(pc == DISPATCH for pc, _ in f.calls) == 1
            assert f.word(context) == 6206 | (0xABCD << 16)
    print('PASS direct substituted-card dispatch: 4 ID restoration cases')


def registry_copy_gate():
    row = 0x103BE4
    context, source = 0x201440, 0x201428
    f.EXTRA_CODE_RANGES += ((0x73240, 0x73354), (0x592B0, 0x592E4),
                            (0xA9214, 0xA9248))
    scenarios = (
        (0, 5, 0, 22, 0, 1, 1, 2),
        (1, 5, 0, 22, 0, 1, 1, 0),
        (0, 11, 0, 22, 0, 1, 1, 0),
        (0, 5, 3, 22, 0, 1, 1, 0),
        (0, 5, 0, 21, 0, 1, 1, 0),
        (0, 5, 0, 22, 1, 1, 1, 0),
        (0, 5, 0, 22, 0, 0, 1, 0),
        (0, 5, 0, 22, 0, 1, 0, 0),
    )
    for owner in (0, 1):
        for other, slot, flags, kind, subtype, allowed, copied, expected in scenarios:
            native.setup()
            assert f.struct.unpack('<6I', f.u.mem_read(row, 24)) == (
                6206, 0x9BFD8, 0x592B0, 0x73240, 0x61934, 0xA9214)
            f.put(context, 6206 | (owner << 16))
            f.put(source, 4844 | (((owner ^ other) | (slot << 1)) << 16) | (flags << 28))
            f.put(context + 4, 258 << 6)
            f.EXTRA_ENDPOINTS.update({
                0xFC0F0: kind, 0xFC108: subtype, 0x677A4: 4,
                0x675F0: allowed, 0x67844: copied,
            })
            actual = native.call(0x73240, (context, source))
            assert actual == expected, (owner, other, slot, flags, kind, subtype, allowed, copied, actual)
            assert f.word(context) & 65535 == 6206
            if expected:
                assert [args[:3] for pc, args in f.calls if pc == 0x675F0] == [(owner, 4, 258)]
                assert [args[:2] for pc, args in f.calls if pc == 0x67844] == [(context, source)]

        native.setup()
        assert native.call(0x73240, (context, 0)) == 0

    for caller, endpoint in ((0x592B0, 0x48F1C), (0xA9214, 0x496C4)):
        for outcome in (0, 1):
            native.setup()
            f.put(context, 6206 | (0xABCD << 16))
            f.put(source, 4844)
            f.EXTRA_WRITE_RANGES += ((context, context + 2),)

            def forwarded(uc, args):
                assert args[0] == context
                assert f.word(context) == 4844 | (0xABCD << 16)
                return outcome

            f.EXTRA_ENDPOINTS[endpoint] = forwarded
            assert native.call(caller, (context, source)) == outcome
            assert sum(pc == endpoint for pc, _ in f.calls) == 1
            assert f.word(context) == 6206 | (0xABCD << 16)
    print('PASS registry copy admission and ID restoration: 22 cases')


def proxy_gate():
    context, source = 0x201440, 0x201428
    f.EXTRA_CODE_RANGES += ((0x67844, 0x678B8),)
    f.EXTRA_ENDPOINTS.pop(0x67844)
    for owner in (0, 1):
        for code, allowed, expected in ((0, 0, 0), (0, 1, 1), (0x23, 0, 1)):
            native.setup()
            f.put(context, 6206 | ((owner | (code << 6)) << 16))
            f.put(context + 4, 258 << 6)
            f.EXTRA_ENDPOINTS.update({0x5BAB8: 4, 0x675CC: allowed})
            assert native.call(0x67844, (context, source)) == expected
            calls = [args[:4] for pc, args in f.calls if pc == 0x675CC]
            assert calls == ([] if code == 0x23 else [(owner, 4, 258, 0)])
    print('PASS proxy nested gate: 6 normal and raw 0x23 cases')


def native_registry_admission():
    context, source = 0x201440, 0x201428
    prior_context = 0x201480
    native.enable(0x49520, 0x48D74)
    f.EXTRA_CODE_RANGES += ((0x4A16C, 0x4A418),)
    f.EXTRA_ENDPOINTS[0x49BB0] = 1
    for owner in (0, 1):
        for code, group, other, use_source, expected in (
            (0, 0, 0, True, 1),
            (0, 0, 1, True, 0),
            (0, 0, 0, False, 0),
            (0x23, 2, 0, True, 1),
            (0x23, 2, 1, True, 0),
            (0x23, 2, 0, False, 0),
        ):
            native.setup()
            f.put(context, 6206 | ((owner | (code << 6) | (group << 12)) << 16))
            f.put(context + 4, 258 << 6)
            f.put(source, 4844 | (((owner ^ other) | (5 << 1)) << 16))
            f.put(0x10CE6C, prior_context)
            f.EXTRA_ENDPOINTS.update({
                0xFC0F0: 22, 0xFC108: 0, 0x677A4: 4, 0x675F0: 1,
                0x5BAB8: 4, 0x675CC: 1,
            })
            assert native.call(0x48D74, (context,)) == 0x103BE4
            assert native.call(0x49520, (context, source if use_source else 0)) == expected
            assert 0x49570 in f.executed and 0x73240 in f.executed
            assert 0x495D4 not in f.executed
            assert f.word(0x10CE6C) == prior_context
            assert f.word(context) & 65535 == 6206
            f.put(0x10CFB0, 0)
            request = 6206 | (5 << 16) | (group << 21) | (owner << 31)
            native.call(0x4A16C, (request, 258, source if use_source else 0))
            assert 0x4A374 in f.executed
            assert 0x4A2AC not in f.executed
            assert (0x73240 in f.executed) == (group == 0)
            queued = [args[:3] for pc, args in f.calls if pc == 0x49BB0]
            if group == 0:
                assert queued == ([(1, request, 258)] if expected else [])
            else:
                assert queued == [(1, request, 258)]

    for other in (0, 1):
        for codes in ((0x23,), (0x24,), (0x24, 0x23), (0x23, 0x24)):
            native.setup()
            f.put(context, 6206 | ((0x24 << 6 | 2 << 12) << 16))
            assert native.call(0x48D74, (context,)) == 0
            f.put(0x10CFB0, len(codes))
            f.u.mem_write(0x10CFB8, bytes(codes))
            for i, code in enumerate(codes):
                f.put(0x10CFD8 + i * 4, 511 if code == 0x23 else 0)
            f.put(source, 4844 | ((other | (5 << 1)) << 16))
            request = 6206 | (5 << 16) | (2 << 21)
            native.call(0x4A16C, (request, 258, source))
            assert 0x4A2AC in f.executed
            assert (0x73240 in f.executed) == (codes[0] == 0x23)
            queued = [args for pc, args in f.calls if pc == 0x49BB0]
            accepted = next((code for code in codes if code == 0x24 or not other), None)
            assert queued == ([] if accepted is None else
                              [(1, request | (accepted << 25), 258,
                                511 if accepted == 0x23 else 0)]), (other, codes, queued)
    print('PASS native lookup and admission: 12 primary and group-2 raw 0x23 cases')
    print('PASS upstream paired candidate producer: 20 cases, including raw 0x24 contrasts')


def caller_source_forwarding():
    source = 0x201428
    f.EXTRA_CODE_RANGES += ((0x2FA20, 0x2FDD4),)
    f.EXTRA_ENDPOINTS.update({0x4A16C: 0, 0x49ECC: 0, 0xBA284: 0, 0xC2454: 0})
    for side in (0, 1):
        for route in (0x2FA20, 0x2FB98, 0x2FCB8, 0x4A800):
            for linked in (False, True):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x111CB8, 0x111CEC),)
                for offset, value in (
                    (0xB8, 6206), (0xBC, 258), (0xC8, 1), (0xD4, 2),
                    (0xD8, side), (0xDC, side), (0xE0, 5), (0xE4, 0), (0xE8, 5),
                ):
                    f.put(0x111C00 + offset, value)
                f.put(0x10CFB4, 0)
                field = f.BASE + side * 0xFAC + 0x38 + 5 * 20
                f.u.mem_write(field, b'\x01\x00')
                f.EXTRA_WRITE_RANGES += ((field, field + 2),)
                f.put(source, 4844 | ((side | (5 << 1)) << 16))
                pointer = source if linked else 0
                args = (pointer,)
                if route == 0x2FCB8:
                    args = (1, int(linked), source)
                elif route == 0x4A800:
                    f.EXTRA_CODE_RANGES += ((0x4A800, 0x4AC60),)
                    f.put(0x10D058, 31)
                    args = (pointer, side)
                native.call(route, args)
                paired = [args[:3] for pc, args in f.calls if pc == 0x4A16C]
                single = [args[:2] for pc, args in f.calls if pc == 0x49ECC]
                if linked:
                    route_bits = {0x2FA20: 0x650000, 0x2FB98: 0x4E0000, 0x2FCB8: 0x050000, 0x4A800: 0x650000}
                    request = (side << 31) | route_bits[route] | 6206
                    assert paired == [(request, 258, source)], (hex(route), paired)
                    assert not single
                else:
                    assert not paired and len(single) == 1
                assert f.word(source) == 4844 | ((side | (5 << 1)) << 16)
    print('PASS paired and unpaired source forwarding: 16 caller and selector cases')


def selector_tail_source():
    chain = 0x10CCE0
    for depth in (1, 2, 3):
        for owner in (0, 1):
            for stage in (12, 14):
                native.setup()
                f.put(0x10CE60, depth)
                f.put(0x10CE64, 0)
                f.put(0x10CF7C, stage)
                for index in range(depth):
                    side = owner if index == depth - 1 else 1 - owner
                    f.u.mem_write(chain + index * 24, f.struct.pack(
                        '<3H18x', 4844, side | (5 << 1), (258 + index) << 6))
                saved = bytes(f.u.mem_read(chain, depth * 24))

                def observe(uc, args):
                    assert args[:2] == (chain + (depth - 1) * 24,
                                        1 - owner if stage == 12 else owner)
                    assert f.word(args[0] + 4) == (257 + depth) << 6
                    return 0

                f.EXTRA_ENDPOINTS[0x4A800] = observe
                assert native.call(0x4AC60, ()) == 1
                assert sum(pc == 0x4A800 for pc, _ in f.calls) == 1
                assert f.word(0x10CE64) == 0
                assert bytes(f.u.mem_read(chain, depth * 24)) == saved
    print('PASS selector source is the active tail: 12 depth/side/stage cases')


def selector_tail_after_admission():
    chain = 0x10CCE0
    f.EXTRA_ENDPOINTS.pop(0xF7650, None)
    for owner in (0, 1):
        for kept in (False, True):
            native.setup()
            entries = [
                f.struct.pack('<3H18x', 4844, owner | (5 << 1) | 0x8000, (258 << 6) | 1),
                f.struct.pack('<3H18x', 4844, (1 - owner) | (6 << 1) | 0x8000,
                              (511 << 6) | int(kept)),
            ]
            f.u.mem_write(chain, b''.join(entries))
            f.put(0x10CE60, 2)
            f.put(0x10CE64, 1)
            f.put(0x10CF7C, 6)
            f.put(0x10CF78, 1)
            f.put(0x10CF80, 0)
            assert native.call(0x4AC60, ()) == 1
            assert f.word(0x10CE60) == 1 + int(kept)
            assert f.word(0x10CE64) == 1 + int(kept)

            # Resume at the observed source-dispatch stage with the actual
            # chain left by the admission step.
            f.put(0x10CF7C, 14)
            expected = entries[int(kept)]

            def observe(uc, args):
                assert args[:2] == (chain + 24 * int(kept), owner ^ int(kept))
                assert bytes(uc.mem_read(args[0], 24)) == expected
                return 0

            f.EXTRA_ENDPOINTS[0x4A800] = observe
            assert native.call(0x4AC60, ()) == 1
            assert sum(pc == 0x4A800 for pc, _ in f.calls) == 1
    print('PASS source dispatch after tail selection: 4 keep/reject cases')


def field_confirmation_group():
    source = 0x201428
    slot = 5
    for owner in (0, 1):
        for face_state in (0, 1, 2):
            for paired in (False, True):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x111CB8, 0x111CEC),)
                for offset, value in (
                    (0xB8, 4844), (0xBC, 258), (0xC8, 1),
                    (0xD8, owner), (0xDC, owner), (0xE0, slot), (0xE4, 0),
                ):
                    f.put(0x111C00 + offset, value)
                field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
                f.put(field, 4844)
                f.u.mem_write(field + 8, bytes((face_state, 0)))
                f.EXTRA_WRITE_RANGES += ((field + 8, field + 10),)
                def observe_matcher(uc, args):
                    assert bytes(uc.mem_read(field + 8, 2)) == bytes((face_state or 1, 0))
                    if paired:
                        assert args[2] == source
                    return 0

                f.EXTRA_ENDPOINTS[0x4A16C if paired else 0x49ECC] = observe_matcher
                native.call(0x2FA20, (source if paired else 0,))
                matcher = [args for pc, args in f.calls if pc == (0x4A16C if paired else 0x49ECC)]
                assert len(matcher) == 1
                request, key = matcher[0][:2]
                assert (request & 8191, (request >> 16) & 31, request >> 31, key) == (
                    4844, slot, owner, 258)
                assert ((request >> 21) & 7) == (3 if face_state else 0)
                assert (0x2FAA0 in f.executed) == (face_state == 0)
                assert f.u.mem_read(field + 8, 2) == bytes((face_state, 0))
                assert f.word(0x111CC8) == 0
    print('PASS field confirmation command and group selection: 12 cases')


def complete_replay_frame():
    f.EXTRA_CODE_RANGES += ((0x2F8B0, 0x2FA00),)
    flag = 0x10C9D1
    for cursor in (0, 1, 3):
        for initial_result in (0, 127):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((flag, flag + 1), (STAGE, STAGE + 1),
                                     (RESULT, RESULT + 12))
            record = ACTIVE + cursor * 24
            start = record - 24 if cursor else record
            frame = bytes(range(48 if cursor else 24))
            f.u.mem_write(start, frame)
            f.put(0x10CE64, cursor)
            f.u.mem_write(flag, b'\x42')
            f.u.mem_write(STAGE, b'\x00')
            f.EXTRA_ENDPOINTS[DISPATCH] = initial_result

            def publish(uc, args):
                assert args == (0x19, 0xFFFFFFFF, start, len(frame))
                assert bytes(uc.mem_read(start, len(frame))) == frame
                return 0

            f.EXTRA_ENDPOINTS[0xEFA80] = publish
            assert native.call(0x2F8B0, ()) == 1
            assert f.u.mem_read(flag, 1)[0] == 0x42
            if initial_result:
                f.EXTRA_ENDPOINTS[DISPATCH] = 0
                assert native.call(0x2F8B0, ()) == 1
                assert f.u.mem_read(flag, 1)[0] == 0x42
            assert f.u.mem_read(STAGE, 1)[0] == 2
            assert native.call(0x2F8B0, ()) == 1
            assert any(pc == 0xEFA80 for pc, _ in f.calls)
            assert not any(pc == DISPATCH for pc, _ in f.calls)
            assert f.u.mem_read(flag, 1)[0] == 2
            assert native.call(0x2F8B0, ()) == 0
            assert not f.calls
    print('PASS 5G10.422: six original replay completions and no-repeat checks')


def replay_scheduler_selection():
    f.EXTRA_CODE_RANGES += ((0x4827C, 0x483C4), (0x2FA00, 0x2FA20))
    for turn_side in (0, 1):
        for route in (0, 2):
            for waiting in (0, 1):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x111C84, 0x111C88), (STAGE, STAGE + 1),
                                         (RESULT, RESULT + 12))
                f.EXTRA_ENDPOINTS.update({address: 0 for address in (
                    0x45BFC, 0x48AEC, 0x2D808, 0x20530, 0x48D14,
                    0x4E0A0, 0x47D40, 0x481E0, DISPATCH)})
                f.put(0x111C60, turn_side)
                f.put(0x111C7C, 1)
                f.put(0x10C088, 0)
                f.put(0x10C088 + turn_side * 4, route)
                f.put(0x110454, 0)
                f.put(0x10C9D0, waiting << 14)
                f.put(0x10CE64, 0)
                f.u.mem_write(STAGE, b'\0')
                assert native.call(0x4827C, ()) == 0
                assert (0x48398 in f.executed) == (route == 2)
                assert (0x483A8 in f.executed) == (route == 0)
                assert (0x2F84C in f.executed) == (route == 2 and bool(waiting))
    print('PASS 5G10.427: eight original replay scheduler route contrasts')


def replay_scheduler_route_change():
    f.EXTRA_CODE_RANGES += ((0xF6EDC, 0xF6EF4),)
    for side in (0, 1):
        native.setup()
        route = 0x10C088 + side * 4
        f.EXTRA_WRITE_RANGES += ((route, route + 4), (0x111C84, 0x111C88),
                                 (STAGE, STAGE + 1), (RESULT, RESULT + 12))
        f.put(0x111C60, side)
        f.put(0x111C7C, 1)
        f.put(0x110454, 0)
        f.put(0x10C9D0, 1 << 14)
        f.put(0x10CE64, 0)
        f.u.mem_write(STAGE, b'\0')
        f.EXTRA_ENDPOINTS[DISPATCH] = 127
        native.call(0xF6EDC, (side, 2))
        assert f.word(route) == 2
        assert native.call(0x4827C, ()) == 0
        assert 0x2F84C in f.executed and f.u.mem_read(STAGE, 1)[0] == 1
        native.call(0xF6EDC, (side, 0))
        assert f.word(route) == 0
        assert native.call(0x4827C, ()) == 0
        assert 0x483A8 in f.executed and 0x2F84C not in f.executed
        assert f.u.mem_read(STAGE, 1)[0] == 1
        assert f.u.mem_read(0x10C9D1, 1)[0] & 0x40
    print('PASS 5G10.428: native mode setter can switch a pending replay route')


if __name__ == '__main__':
    f.EXTRA_CODE_RANGES += ((0x2F7B8, 0x2F8B0), (0x9BFD8, 0x9C00C))
    f.EXTRA_ENDPOINTS[0xEFA80] = 0
    active_record_dispatch()
    substituted_card_dispatch()
    registry_copy_gate()
    proxy_gate()
    native_registry_admission()
    caller_source_forwarding()
    selector_tail_source()
    selector_tail_after_admission()
    field_confirmation_group()
    complete_replay_frame()
    replay_scheduler_selection()
    replay_scheduler_route_change()
