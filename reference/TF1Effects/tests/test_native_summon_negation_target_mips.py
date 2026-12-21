#!/usr/bin/env python3
"""Original summon-negation target selection and physical-key guard."""
from test_native_attack_group0_matcher_mips import configure_movement, f, native

CONTEXT = 0x201400


def run(consume=False):
    f.EXTRA_CODE_RANGES += ((0x810C4, 0x8123C), (0xC4790, 0xC4850))
    f.EXTRA_ENDPOINTS.update({0xC4850: 0, 0xCA2A8: 0})
    if consume:
        f.EXTRA_CODE_RANGES += ((0xCA2A8, 0xCA2FC), (0xD4388, 0xD4534))
        f.EXTRA_ENDPOINTS.pop(0xCA2A8)
        native.enable(0xCD700, 0xDEA14)
        assert f.word(0x10A21C + 0x43 * 4) == 0xCDD2C
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for occupancy in ('same', 'different_key', 'empty'):
                native.setup()
                key = 258 + side
                payload = key | side << 9 | slot << 10
                f.u.mem_write(CONTEXT, f.struct.pack('<HH16xI', 4861, 1 - side, payload))
                if occupancy != 'empty':
                    native.q.field(side, slot, 6092)
                    field = f.BASE + side * 0xFAC + 0x30 + slot * 20
                    f.put(field, f.descriptor(key if occupancy == 'same' else key + 2))
                if consume:
                    f.EXTRA_ENDPOINTS[0xC9D80] = 0
                assert native.call(0x810C4, (CONTEXT, 0)) == 0
                assert 0x81194 in f.executed
                assert [args[:3] for pc, args in f.calls if pc == 0xC4850] == (
                    [(side, slot, 1)] if occupancy == 'same' else [])
                if consume:
                    assert [args for pc, args in f.calls if pc == 0xC9D80] == (
                        [] if occupancy == 'empty' else [
                            (CONTEXT, 1 << (16 * side + slot), 14, 10)])
                    assert f.word(0x10D8C8) == int(occupancy != 'empty')
                    if occupancy != 'empty':
                        assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == (
                            0x43 | side << 15, slot, key, 0)
                    packets = []

                    def emit(uc, args):
                        packets.append(args)
                        return 0

                    f.EXTRA_ENDPOINTS[0xF7588] = emit
                    native.drain()
                    assert packets == ([] if occupancy == 'empty' else [(33, side, slot, 0)])
                    if occupancy != 'empty':
                        assert f.word(field) == f.descriptor(
                            key if occupancy == 'same' else key + 2)
                else:
                    assert [args[:3] for pc, args in f.calls if pc == 0xCA2A8] == (
                        [] if occupancy == 'empty' else [(CONTEXT, side, slot)])
                    assert [args for pc, args in f.calls if pc == 0xCD700] == (
                        [] if occupancy == 'empty' else [(0x43 | side << 15, slot, key, 0)])
                cases += 1
    milestone = '5G10.254' if consume else '5G10.253'
    print(f'PASS {milestone}: {cases} native summon negation target cases')


def run_mark_commit():
    f.EXTRA_CODE_RANGES += ((0xC4850, 0xC48F4), (0xC4E40, 0xC4E70),
                            (0xC0B88, 0xC0C38))
    f.EXTRA_ENDPOINTS.pop(0xC4850)
    f.EXTRA_ENDPOINTS.update({0xCA2A8: 0, 0xDF3F0: 6092})
    native.enable(0xC0B88, 0xD8044)
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for offset in (0, 2):
                for marked in (False, True):
                    native.setup()
                    key = 258 + side
                    payload = key | side << 9 | slot << 10
                    f.u.mem_write(CONTEXT, f.struct.pack('<HH16xI', 4861, 1 - side, payload))
                    field = f.BASE + side * 0xFAC + 0x30 + slot * 20
                    descriptor = f.descriptor(key + offset)
                    initial = 32 if marked else 0
                    f.put(field, descriptor)
                    f.put(field + 16, initial)
                    assert native.call(0x810C4, (CONTEXT, 0)) == 0
                    committed = not offset and not marked
                    assert (0xD808C in f.executed) == committed
                    assert f.word(field + 16) == initial | (32 if committed else 0)
                    assert f.word(field) == descriptor
                    assert f.word(0x10D8C8) == (2 if committed else 1)
                    if committed:
                        assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == (
                            0x2A | side << 15, slot, 5, 1)
                    cases += 1
    print(f'PASS 5G10.298: {cases} original physical negation-mark cases')


def run_resume_after_mark():
    native.enable(0x1D910, 0x1E9EC, 0x1F324)
    f.EXTRA_CODE_RANGES += ((0x1D910, 0x200D0),)
    cases = 0
    for route in (0x1D910, 0x1E9EC, 0x1F324):
        for side in (0, 1):
            for occupied, marked in ((True, False), (True, True), (False, True)):
                native.setup()
                slot = 4
                field = f.BASE + side * 0xFAC + 0x30 + slot * 20
                f.put(field, f.descriptor(258 + side) if occupied else 0)
                f.put(field + 16, 32 if marked else 0)
                f.u.mem_write(native.ACTION, bytes([side | slot << 1]))
                f.u.mem_write(native.ACTION + 24, b'\x08')
                result = native.call(route, ())
                assert result == int(not occupied)
                assert bytes(f.u.mem_read(native.ACTION + 24, 1)) == bytes([9 if occupied else 8])
                assert f.word(0x10D8C8) == int(occupied)
                if occupied:
                    command, destination = f.struct.unpack('<2H', f.u.mem_read(0x10D0C8, 4))
                    assert (command, destination) == (0x45 | side << 15, slot)
                cases += 1
    print(f'PASS 5G10.298: {cases} original stage-8 occupancy and mark contrasts')


def run_negation_movement():
    configure_movement(True)
    f.EXTRA_CODE_RANGES += ((0xD5E0C, 0xD5E68),)
    f.EXTRA_ENDPOINTS.pop(0xCA2A8, None)
    f.EXTRA_ENDPOINTS.pop(0xC9D80, None)
    f.EXTRA_ENDPOINTS[0xF7588] = 0
    for side in (0, 1):
        for offset in (0, 2):
            native.setup()
            slot, key = 4, 258 + side
            state = f.BASE + side * 0xFAC
            field = state + 0x30 + slot * 20
            f.put(field, f.descriptor(key + offset))
            f.u.mem_write(CONTEXT, f.struct.pack('<HH16xI', 4861, 1 - side,
                                                 key | side << 9 | slot << 10))
            f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x10CFA8, 0x10CFB0))
            f.put(0x110448, 0)

            def prepare(uc, args):
                assert args[:2] == (side, slot)
                f.put(0x110448, 1 << (side * 16 + slot))
                return 0

            f.EXTRA_ENDPOINTS[0xC7B2C] = prepare
            assert native.call(0x810C4, (CONTEXT, 0)) == 0
            assert {0xCA2A8, 0xC9D80, 0xC9564}.issubset(f.executed)
            assert (0xD808C in f.executed) == (offset == 0)
            assert bool(f.word(field + 16) & 32) == (offset == 0)
            count = f.word(0x10D8C8)
            assert count == (3 if offset == 0 else 2)
            packets = [f.struct.unpack('<4H', f.u.mem_read(0x10D0C8 + 8 * i, 8))
                       for i in range(count)]
            prefix = [(0x2A | side << 15, slot, 5, 1)] if offset == 0 else []
            assert packets == prefix + [
                (0x43 | side << 15, slot, key, 0),
                (0x31 | side << 15, slot, 0x110E, key + offset),
            ]
            native.drain()
            assert f.word(field) & 0x1FFF == 0
            assert f.word(state + 0x14) == 1
            moved = f.word(state + 0x710)
            assert moved & 0x1FFF == f.descriptor(key + offset) & 0x1FFF
            assert ((moved >> 13) & 1) | (((moved >> 22) & 255) << 1) == key + offset
            for route in (0x1D910, 0x1E9EC, 0x1F324):
                f.u.mem_write(native.ACTION, bytes([side | slot << 1]))
                f.u.mem_write(native.ACTION + 24, b'\x08')
                assert native.call(route, ()) == 1
                assert f.word(0x10D8C8) == 0
            native.setup()
            f.put(field, f.descriptor(key + offset))
            f.u.mem_write(CONTEXT, f.struct.pack('<HH20x', 6092, 1 - side))
            f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x10CFA8, 0x10CFB0))
            native.call(0xCA2A8, (CONTEXT, side, slot))
            assert f.word(0x10D8C8) == 1
            assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == packets[-1]
    print('PASS 5G10.300: 4 FIFO provenance contrasts plus 12 stage-8 exits')


def run_response_promotion(resolve=False):
    # Run the native window scheduler and actual whitelist. The selector is
    # held at its entry so only the promotion and pending compaction run.
    f.EXTRA_CODE_RANGES += ((0x4DF78, 0x4E0A0), (0x4E140, 0x4E290),
                            (0xDBB0C, 0xDBB5C))
    f.EXTRA_ENDPOINTS[0x4AC60] = 1
    if resolve:
        native.enable(0x49744, 0x48D74)
        f.EXTRA_CODE_RANGES += ((0x483C4, 0x48508),)
    cases = 0
    for side in (0, 1):
        for code in (0x1F, 0x20, 0x21):
            for index in (0, 1, 2, None):
                native.setup()
                key = 258 + side
                attempt = key | side << 9 | 4 << 10
                pending = []
                for position in range(3):
                    card = 4861 if position == index else 6092
                    payload = attempt if position == index else 0xA5000000 + position
                    pending.append(f.struct.pack(
                        '<3H14xI', card, (1 - side) | (5 + position) << 1 | code << 6,
                        (300 + position) << 6, payload))
                f.u.mem_write(0x10C9E0, b''.join(pending))
                f.put(0x10CE70, len(pending))
                f.u.mem_write(native.ACTION + 25, b'\x02')
                assert native.call(0x4E140, ()) == int(index is not None)
                assert 0x4E204 in f.executed and 0xDBB0C in f.executed
                if index is not None:
                    assert bytes(f.u.mem_read(0x10CCE0, 24)) == pending.pop(index)
                    assert [pc for pc, _ in f.calls if pc == 0x4AC60] == [0x4AC60]
                    assert bytes(f.u.mem_read(native.ACTION + 25, 1)) == b'\x03'
                else:
                    assert not any(pc == 0x4AC60 for pc, _ in f.calls)
                assert f.word(0x10CE60) == int(index is not None)
                assert f.word(0x10CE70) == len(pending)
                assert bytes(f.u.mem_read(0x10C9E0, 24 * len(pending))) == b''.join(pending)
                if resolve and index is not None:
                    resolve_promoted_attempt(side, code, index, key, pending)
                cases += 1
    label = 'promote–resolve–outer tick' if resolve else 'counter-response promotion'
    milestone = '5G10.304' if resolve else '5G10.302'
    print(f'PASS {milestone}: {cases} {label} cases')


def resolve_promoted_attempt(side, code, index, key, pending):
    slot = 4
    state = f.BASE + side * 0xFAC
    field = state + 0x30 + slot * 20
    # Position of the response in the original pool controls the fixture's
    # occupied, replaced and empty alternatives, independently of its code.
    occupied = index != 2
    actual_key = key + (2 if index == 1 else 0)
    f.put(field, f.descriptor(actual_key) if occupied else 0)
    f.put(field + 16, 0)
    f.put(0x110448, 0)
    f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x10CFA8, 0x10CFB0))

    def prepare(uc, args):
        assert args[:2] == (side, slot)
        f.put(0x110448, 1 << (side * 16 + slot))
        return 0

    f.EXTRA_ENDPOINTS[0xC7B2C] = prepare
    f.put(0x10CF78, 0)
    f.put(0x10CF80, 1)
    f.put(0x10CF84, 6)
    f.put(0x10CF88, 0x80)
    f.u.mem_write(native.ACTION + 25, b'\x04')
    # Unrelated flag command precedes the negation sequence in the real FIFO.
    native.call(0xCD700, (0x2A | side << 15, 0, 5, 1))
    assert f.word(0x10D8C8) == 1
    assert native.call(0x4E140, ()) == 1
    assert {0x4E260, 0x4D200, 0x49744, 0x810C4, 0x81194}.issubset(f.executed)
    assert f.word(0x10CF84) == 7 and f.word(0x10CF88) == 0
    assert (0xD808C in f.executed) == (index == 0)
    assert f.word(0x10D8C8) == (4 if index == 0 else 3 if occupied else 1)
    old_context = bytes(f.u.mem_read(0x10CCE0, 24))
    assert f.word(0x10AC9C + 4) == 0x4827C
    f.put(0x111C88, 1)
    f.put(0x111C7C, 0)
    phase_calls = []

    def phase_tick(uc, args):
        assert f.word(0x10D8C8) == 0 and f.word(0x111CF4) == 0
        assert f.word(0x10D8CC) == 0
        phase_calls.append(1)
        return 0

    f.EXTRA_ENDPOINTS[0x4827C] = phase_tick
    # The real outer tick must keep the frame parked even if transport
    # delays the first dequeue. Stop before triggering the next phase tick.
    f.snapshot_queries[0xF75D0] = 1
    assert native.call(0x483C4, ()) == 0
    assert 0x48418 in f.executed and 0x48444 not in f.executed
    assert f.word(0x10D8C8) == (4 if index == 0 else 3 if occupied else 1)
    f.snapshot_queries[0xF75D0] = 0
    for _ in range(48):
        if not (f.word(0x10D8C8) or f.word(0x111CF4)):
            break
        assert native.call(0x483C4, ()) == 0
        assert 0x48418 in f.executed
        assert (0x48444 in f.executed) == bool(phase_calls)
        assert f.word(0x10CF84) == 7 and f.word(0x10CE60) == 1
    else:
        raise AssertionError('outer tick did not drain command FIFO')
    assert phase_calls == [1]
    assert f.word(state + 0x40) & 32
    assert bytes(f.u.mem_read(0x10CCE0, 24)) == old_context
    assert bytes(f.u.mem_read(0x10C9E0, 24 * len(pending))) == b''.join(pending)
    assert f.word(0x10CE70) == len(pending)
    assert f.word(field) & 0x1FFF == 0
    assert f.word(state + 0x14) == int(occupied)
    if occupied:
        moved = f.word(state + 0x710)
        assert ((moved >> 13) & 1) | (((moved >> 22) & 255) << 1) == actual_key
    assert (f.struct.unpack_from('<H', old_context, 2)[0] >> 6) & 63 == code



if __name__ == '__main__':
    run()
    run(consume=True)
    run_mark_commit()
    run_resume_after_mark()
    run_negation_movement()
    run_response_promotion()
    run_response_promotion(resolve=True)
