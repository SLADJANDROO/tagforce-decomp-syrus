#!/usr/bin/env python3
"""Trace command 0x33 phase 2 through native source removal and banish insertion."""
import native_g1_command29_cases as command

a, f = command.a, command.f


def run():
    f.EXTRA_CODE_RANGES += ((0xD3710, 0xD3D78), (0xE8FA0, 0xE9078))
    f.EXTRA_ENDPOINTS[0xE8D68] = 0
    a.enable(*a.MOVE_HELPERS, 0xE9118, 0xE9078)
    f.NATIVE_HELPERS.difference_update((0xDEA14,))
    cases = 0
    for source_zone, count_offset, array_offset, remove_site, remover in (
        (14, 0x14, 0x710, 0xE06E0, 0xE9118),
        (11, 0x0C, 0x120, 0xE0710, 0xE9ED8),
    ):
        for owner in (0, 1):
            for busy in (0, 1):
                base, values = command.init(owner, 14, 2 if source_zone == 14 else 0)
                if source_zone == 11:
                    values = [f.descriptor(258), f.descriptor(259)]
                    f.put(base + count_offset, len(values))
                    f.u.mem_write(base + array_offset, f.struct.pack('<2I', *values))
                key = command.key(values[1])
                f.put(0x10C084, owner)
                f.snapshot_queries[0xDEA14] = owner | (source_zone << 8) | (1 << 16)
                f.snapshot_queries[0xF75D0] = busy
                f.put(0x10D8CC, 1)
                f.put(0x10D8D0, 2)
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x33 | owner << 15, source_zone, 0, key))
                a.call(0xCD8C4, ())
                assert f.word(0x10D8D0) == (2 if busy else 3)
                removals = [args[:3] for pc, args in f.calls if pc == 0xE0650]
                insertions = [args for pc, args in f.calls if pc == 0xE07F8]
                if busy:
                    assert not removals and not insertions
                    assert remove_site not in f.executed
                    assert f.word(base + array_offset + 4) == values[1]
                else:
                    assert 0xE0650 in f.executed and f.word(base + count_offset) == 1, (source_zone, owner, removals, f.word(base + count_offset), [hex(pc) for pc in f.executed if 0xE0600 < pc < 0xE0800])
                    assert f.word(base + array_offset) == values[0]
                    assert remove_site in f.executed and remover in f.executed
                    assert 0xE8FA0 in f.executed
                    destination = f.BASE + (key & 1) * 0xFAC
                    assert f.word(destination + 0x1C) == 1
                    assert command.key(f.word(destination + 0xA80)) == key
                    assert command.key(f.word(0x10D8D8)) == key
                    assert f.word(0x10D8D8) & 0x1FFF == values[1] & 0x1FFF
                    a.call(0xCD8C4, ())
                    assert f.word(0x10D8D0) == 4
                    f.snapshot_queries[0xF75D0] = 1
                    a.call(0xCD8C4, ())
                    assert f.word(0x10D8CC) == 1
                    f.snapshot_queries[0xF75D0] = 0
                    a.call(0xCD8C4, ())
                    assert f.word(0x10D8CC) == 0
                    assert f.word(destination + 0x1C) == 1

                cases += 1
    print(f'PASS 5G10.198: {cases} native 0x33 phase-2 cases across Hand and Graveyard')


def check_command_46_hand_transfer():
    f.EXTRA_CODE_RANGES += ((0xD3124, 0xD3710), (0xE8EFC, 0xE9078))
    f.EXTRA_ENDPOINTS.update({0xE8D68: 0, 0x48688: 0, 0xE8E38: 0})
    a.enable(*a.MOVE_HELPERS)
    f.NATIVE_HELPERS.difference_update((0xDEA14,))
    for side in (0, 1):
        for destination, count_offset, array_offset in ((14, 0x14, 0x710), (15, 0x1C, 0xA80)):
            base, _ = command.init(side, 14, 0)
            key = 258 + side
            retained, moving = f.descriptor(key ^ 2), f.descriptor(key)
            f.put(base + 0x0C, 2)
            f.u.mem_write(base + 0x120, f.struct.pack('<2I', retained, moving))
            f.put(0x10C084, side)
            f.put(0x10D8CC, 1)
            f.put(0x10D8D0, 2)
            f.snapshot_queries[0xDEA14] = side | (11 << 8) | (1 << 16)
            f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x46 | side << 15, 11, destination, key))
            f.snapshot_queries[0xF75D0] = 1
            a.call(0xCD8C4, ())
            assert f.word(0x10D8D0) == 2 and f.word(base + 0x0C) == 2
            assert 0xD35D4 not in f.executed
            f.snapshot_queries[0xF75D0] = 0
            a.call(0xCD8C4, ())
            assert f.word(0x10D8D0) == 3 and f.word(base + 0x0C) == 2
            a.call(0xCD8C4, ())
            assert {0xD35D4, 0xE0710, 0xE9ED8, 0xD360C} <= set(f.executed)
            assert f.word(base + 0x0C) == 1 and f.word(base + 0x120) == retained
            assert f.word(base + count_offset) == 1
            placed = f.word(base + array_offset)
            assert command.key(placed) == key and placed & 8191 == moving & 8191
    print('PASS CMD 0x46: four Hand commits to Graveyard or banished zone after UI wait')


def check_command_3f_hand_to_graveyard():
    f.EXTRA_CODE_RANGES += ((0xCF23C, 0xCF91C), (0xE8EFC, 0xE9078))
    f.EXTRA_ENDPOINTS.update({0xE8D68: 0, 0x48688: 0, 0xE8E38: 0})
    a.enable(*a.MOVE_HELPERS)
    f.NATIVE_HELPERS.difference_update((0xDEA14,))
    for side in (0, 1):
        for slot in (0, 1):
            base, _ = command.init(side, 14, 0)
            key = 258 + side
            retained, moving = f.descriptor(key ^ 2), f.descriptor(key)
            hand = (moving, retained) if slot == 0 else (retained, moving)
            f.put(base + 0x0C, 2)
            f.u.mem_write(base + 0x120, f.struct.pack('<2I', *hand))
            f.put(0x10C084, side)
            f.put(0x10D8CC, 1)
            f.put(0x10D8D0, 1)
            f.snapshot_queries[0xDEA14] = side | (11 << 8) | (slot << 16)
            source = (key << 6) | (11 << 1) | side
            destination = (key << 6) | (14 << 1) | side
            f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x3F | side << 15, source, destination, 0))
            f.snapshot_queries[0xF75D0] = 1
            a.call(0xCD8C4, ())
            assert f.word(0x10D8D0) == 1 and f.word(base + 0x0C) == 2
            assert 0xCF7B8 not in f.executed
            f.snapshot_queries[0xF75D0] = 0
            a.call(0xCD8C4, ())
            assert {0xCF7B8, 0xE0710, 0xE9ED8, 0xCF800} <= set(f.executed)
            assert f.word(base + 0x0C) == 1 and f.word(base + 0x120) == retained
            assert f.word(base + 0x14) == 1
            placed = f.word(base + 0x710)
            assert command.key(placed) == key and placed & 8191 == moving & 8191
    print('PASS CMD 0x3F: four Hand commits to Graveyard after UI wait')


if __name__ == '__main__':
    run()
    check_command_46_hand_transfer()
    check_command_3f_hand_to_graveyard()
