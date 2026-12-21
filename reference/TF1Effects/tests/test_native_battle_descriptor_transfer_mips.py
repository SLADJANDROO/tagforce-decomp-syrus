#!/usr/bin/env python3
"""Move a selected virtual battle descriptor through original CMD 0x2D."""
import native_after_move_cases as native

f = native.f


def run(cross_side=False):
    native.enable(*native.MOVE_HELPERS, 0xCD700)
    f.EXTRA_ENDPOINTS.update({0xF7468: native.observe_packet, 0xD8E90: 0})
    native.enable(0xE0620)
    f.ZERO_SIZES.add(20)
    f.EXTRA_CODE_RANGES += ((0xCBA1C, 0xCBCB4), (0xCEF30, 0xCF23C))
    f.EXTRA_ENDPOINTS[0xF7588] = 0
    for side in (0, 1):
        for role in (0, 1):
            for key in (side, 258 + side, 510 + side):
                native.setup()
                native.PACKETS.clear()
                slot = 2
                actor = 0x10C664 + 20 * role
                other = 0x10C664 + 20 * (1 - role)
                destination = side ^ int(cross_side)
                field = f.BASE + destination * 0xFAC + 0x30 + 20 * slot
                f.EXTRA_WRITE_RANGES += ((0x10C664, 0x10C68C),)
                f.put(0x10C5A0, side ^ role)
                f.put(0x10C5BC, 17)
                f.put(0x10C5A4, 1 ^ side ^ role)
                f.put(0x10C5C0, 18)
                f.put(0x10C084, side)
                f.COPY_SIZES.add(20)
                source_slot = 3
                source = f.BASE + side * 0xFAC + 0x30 + 20 * source_slot
                f.EXTRA_WRITE_RANGES += ((source, source + 20), (0x110448, 0x11044C))
                f.put(source, f.descriptor(key))
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x21 | (side << 15),
                                                     source_slot, role, 0))
                f.put(0x10D8D0, 1)
                f.put(0x10D8CC, 1)
                native.call(0xCEF30, ())
                assert 0xCF194 in f.executed
                assert bytes(f.u.mem_read(source, 20)) == bytes(20)
                assert f.word(actor) == f.descriptor(key)
                f.put(other, f.descriptor(300 + side))
                assert native.call(0xDEA14, (key,)) == 0xFFFF0000 | side | ((17 + role) << 8)
                assert native.call(0xDEA14, (42,)) == 0x1000
                f.put(field, f.descriptor(key))
                assert native.call(0xDEA14, (key,)) & 0xFFFF == destination | (slot << 8)
                f.put(field, 0)
                # Capture the native producer's semantic arguments at the transport
                # boundary, then stage the corresponding local command packet.
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', destination << 15, slot, 1, key))
                f.put(0x10D8D0, 1)
                f.put(0x10D8CC, 1)
                f.snapshot_queries[0xF75D0] = 1
                native.call(0xCBA1C, ())
                assert not any(pc == 0xF7588 for pc, _ in f.calls)
                assert f.word(0x10D8D0) == 1
                f.snapshot_queries[0xF75D0] = 0
                native.call(0xCBA1C, ())
                assert [args for pc, args in f.calls if pc == 0xF7588] == [
                    (0x2D, destination, slot, (1 << 16) | key)]
                assert f.word(0x10D8D0) == 2
                f.put(0x10D8CC, 0)
                f.put(0x10D8D0, 0)
                native.call(0xCD700, (0x2D, destination | (slot << 8), key, 1))
                f.snapshot_queries[0xF75D0] = 1
                assert native.call(0xCE07C, ()) == 1
                assert f.word(actor) == f.descriptor(key) and f.word(field) == 0
                f.snapshot_queries[0xF75D0] = 0
                native.drain()
                assert f.word(field) == f.descriptor(key)
                assert bytes(f.u.mem_read(actor, 20)) == bytes(20)
                assert f.word(other) == f.descriptor(300 + side)
    print(f'PASS 5G10.351: 12 original battle-buffer transfers cross_side={cross_side}')


def compare_hand_only_command():
    native.enable(0xDF088, 0xDE6CC)
    f.EXTRA_CODE_RANGES += ((0xD6E50, 0xD7260),)
    f.EXTRA_ENDPOINTS.update({0xDADC0: 0, 0xD8D2C: 0})
    for side in (0, 1):
        native.setup()
        key = 258 + side
        state = f.BASE + side * 0xFAC
        saved = 0x10C664
        field = state + 0x30 + 20 * 2
        f.put(saved, f.descriptor(510 + side))
        f.put(state + 0x0C, 1)
        f.put(state + 0x120, f.descriptor(key))
        assert native.call(0xDF088, (side, key)) == 0
        assert native.call(0xDF088, (side, 510 + side)) & 0xFFFFFFFF == 0xFFFFFFFF
        f.u.mem_write(0x10D0C0, f.struct.pack('<4H', (side << 15) | 0x4F,
                                             2, 2 << 1, key << 1))
        f.put(0x10D8D0, 1)
        f.put(0x10D8CC, 1)
        native.call(0xD6E50, ())
        assert {0xD6ED0, 0xD7084, 0xD70A0}.issubset(f.executed)
        assert f.word(state + 0x0C) == 0
        assert f.word(field) & 8191 == f.descriptor(key) & 8191
        assert (((f.word(field) >> 22) & 255) << 1) | ((f.word(field) >> 13) & 1) == key
        assert f.word(saved) == f.descriptor(510 + side)
    print('PASS 5G10.350: two original CMD 0x4F Hand-only transfers')


def check_hand_set_departure():
    native.enable(0xDF088, 0xDE84C)
    f.EXTRA_CODE_RANGES += ((0xD7260, 0xD761C),)
    f.EXTRA_ENDPOINTS[0xFC0F0] = 0
    for side in (0, 1):
        for busy in (0, 1):
            native.setup()
            state = f.BASE + side * 0xFAC
            key = 258 + side
            field = state + 0x30 + 20 * 5
            serial_status = f.BASE + 0x1F6D + 4 * key
            f.EXTRA_WRITE_RANGES += ((0x111C5C, 0x111C60), (serial_status, serial_status + 1))
            f.put(field, 0)
            f.put(state + 0x0C, 2)
            f.put(state + 0x120, f.descriptor(key ^ 2))
            f.put(state + 0x124, f.descriptor(key))
            f.u.mem_write(0x10D0C0, f.struct.pack('<4H', (side << 15) | 0x50, 0, 5 << 1, key))
            f.put(0x10D8D0, 1)
            f.put(0x10D8CC, 1)
            f.snapshot_queries[0xF75D0] = busy
            native.call(0xD7260, ())
            assert f.word(state + 0x0C) == 1 + busy
            assert f.word(state + 0x120) == f.descriptor(key ^ 2)
            assert (0xD7474 in f.executed) == (not busy)
            assert (0xD748C in f.executed) == (not busy)
            if busy:
                assert f.word(field) == 0
            else:
                placed = f.word(field)
                assert placed & 8191 == f.descriptor(key) & 8191
                assert (((placed >> 22) & 255) << 1) | ((placed >> 13) & 1) == key
                assert f.word(field + 8) & 0xFFFF == 0
                assert 0xDE990 in f.executed
    print('PASS CMD 0x50: two actual Hand-to-field Sets and two UI-busy negatives')


if __name__ == '__main__':
    run()
    run(cross_side=True)
    compare_hand_only_command()
    check_hand_set_departure()
