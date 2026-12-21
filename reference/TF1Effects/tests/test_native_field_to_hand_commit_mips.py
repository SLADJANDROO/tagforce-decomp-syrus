#!/usr/bin/env python3
"""Replay field-to-hand moves through the two existing Lua hook boundaries."""
from unicorn import UC_HOOK_CODE

from test_native_sakuretsu_masked_movement_mips import configure_movement, f, native

CLEAR = 0xE07A8
APPEND = 0xE089C
STRIDE = 0xFAC


def off_field_sources():
    f.EXTRA_CODE_RANGES += ((0xDF9F4, 0xDFBEC), (0xE9118, 0xE91C0),
                            (0xE9770, 0xE9810))
    cases = 0
    for side in (0, 1):
        for zone, count_offset, array_offset in (
            (12, 0x18, 0x620), (13, 0x10, 0x3A0),
            (14, 0x14, 0x710), (15, 0x1C, 0xA80),
        ):
            for receiver in (0, 1):
                for index in (0, 1):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x111CAC, 0x111CB0))
                    state = f.BASE + side * STRIDE
                    hand = f.BASE + receiver * STRIDE
                    copies = (f.descriptor(258), f.descriptor(509))
                    f.put(state + count_offset, 2)
                    for k, card in enumerate(copies):
                        f.put(state + array_offset + k * 4, card)
                    f.put(hand + 0xC, 0)
                    f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x40,
                        (index << 6) | (zone << 1) | side, (11 << 1) | receiver, 0))
                    observed = []
                    def observe_append(uc, pc, size, data):
                        observed.append((f.word(state + count_offset), f.word(hand + 0xC)))

                    hook = f.u.hook_add(UC_HOOK_CODE, observe_append, begin=APPEND, end=APPEND)
                    try:
                        native.call(0xCD8C4, ())
                    finally:
                        f.u.hook_del(hook)
                    assert observed == [(1, 0)] and CLEAR not in f.executed
                    assert f.word(state + count_offset) == 1
                    assert f.word(state + array_offset) == copies[index ^ 1]
                    assert f.word(hand + 0xC) == 1
                    assert f.word(hand + 0x120) & 0x3FC03FFF == copies[index] & 0x3FC03FFF
                    cases += 1
    return cases


def cross_side_field_sources():
    cases = 0
    for side in (0, 1):
        for slot in (0, 4, 5, 9):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x111CAC, 0x111CB0))
            source = f.BASE + side * STRIDE
            field = source + 0x30 + slot * 20
            receiver = side ^ 1
            hand = f.BASE + receiver * STRIDE
            descriptor = f.descriptor(258 + side)
            native.q.field(side, slot, 6092)
            f.put(field, descriptor)
            f.put(source + 0xC, 1)
            f.put(hand + 0xC, 0)
            f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x40,
                (slot << 1) | side, (11 << 1) | receiver, 0))
            native.call(0xCD8C4, ())
            assert APPEND in f.executed and CLEAR in f.executed
            assert f.word(field) & 8191 == 0
            assert f.word(source + 0xC) == 1 and f.word(hand + 0xC) == 1
            assert f.word(hand + 0x120) & 0x3FC03FFF == descriptor & 0x3FC03FFF
            cases += 1
    return cases


def keyed_field_sources():
    f.EXTRA_CODE_RANGES += ((0xD3124, 0xD3734),)
    cases = 0
    for side in (0, 1):
        for slot in (0, 4, 5, 9):
            for command in (0x31, 0x46):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x111CAC, 0x111CB0),
                                        (0x10CFA8, 0x10D06C))
                state = f.BASE + side * STRIDE
                field = state + 0x30 + slot * 20
                key = 258 + side
                descriptor = f.descriptor(key)
                native.q.field(side, slot, 6092)
                f.put(field, descriptor)
                f.put(state + 0xC, 0)
                seen = []

                def inspect(uc, pc, size, data):
                    seen.append((f.word(0x10D8D0), f.word(0x10D8CC),
                                 f.word(field) & 8191, f.word(state + 0xC)))

                hook = f.u.hook_add(UC_HOOK_CODE, inspect, begin=APPEND, end=APPEND)
                try:
                    native.call(0xCD700, (command | (side << 15), slot, 11, key))
                    native.drain()
                finally:
                    f.u.hook_del(hook)
                phase = 2 if command == 0x31 else 3
                assert seen == [(phase, 1, 0, 0)], (command, side, slot, seen)
                assert f.word(state + 0xC) == 1
                assert f.word(state + 0x120) & 0x3FC03FFF == descriptor & 0x3FC03FFF
                cases += 1
    return cases


def keyed_off_field_sources():
    f.EXTRA_CODE_RANGES += ((0xDEEB8, 0xDF100),)
    cases = 0
    for side in (0, 1):
        for zone, count_offset, array_offset in (
            (12, 0x18, 0x620), (13, 0x10, 0x3A0),
            (14, 0x14, 0x710), (15, 0x1C, 0xA80),
        ):
            for command in (0x31, 0x46):
                for index, key in enumerate((258 + side, 508 + side)):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x111CAC, 0x111CB0),
                                            (0x10CFA8, 0x10D06C))
                    state = f.BASE + side * STRIDE
                    copies = (f.descriptor(258 + side), f.descriptor(508 + side))
                    f.put(state + count_offset, 2)
                    for k, card in enumerate(copies):
                        f.put(state + array_offset + k * 4, card)
                    seen = []
                    def inspect(uc, pc, size, data):
                        seen.append((f.word(0x10D8D0), f.word(state + count_offset)))

                    hook = f.u.hook_add(UC_HOOK_CODE, inspect, begin=APPEND, end=APPEND)
                    try:
                        source = zone | ((index << 8) if command == 0x31 and zone >= 14 else 0)
                        native.call(0xCD700, (command | (side << 15), source, 11, key))
                        native.drain()
                    finally:
                        f.u.hook_del(hook)
                    phase = 2 if command == 0x31 else 3
                    assert seen == [(phase, 1)], (side, zone, command, index, seen)
                    assert f.word(state + count_offset) == 1
                    assert f.word(state + array_offset) == copies[index ^ 1], (side, zone, command, index, hex(f.word(state + array_offset)))
                    assert f.word(state + 0xC) == 1, (side, zone, command, index, f.word(state + 0xC), seen)
                    assert f.word(state + 0x120) & 0x3FC03FFF == copies[index] & 0x3FC03FFF
                    cases += 1
    return cases


def serial_routed_sources():
    cases = 0
    for side in (0, 1):
        for receiver in (0, 1):
            for zone in (0, 9, 12, 13, 14, 15):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x111CAC, 0x111CB0),
                                        (0x10CFA8, 0x10D06C))
                source = f.BASE + side * STRIDE
                hand = f.BASE + receiver * STRIDE
                key = 258 + side
                descriptor = f.descriptor(key)
                if zone < 11:
                    native.q.field(side, zone, 6092)
                    f.put(source + 0x30 + zone * 20, descriptor)
                else:
                    count, array = {12: (0x18, 0x620), 13: (0x10, 0x3A0),
                                    14: (0x14, 0x710), 15: (0x1C, 0xA80)}[zone]
                    f.put(source + count, 2)
                    f.put(source + array, f.descriptor(key + 2))
                    f.put(source + array + 4, descriptor)
                seen = []

                def inspect(uc, pc, size, data):
                    seen.append((f.word(0x10D8D0), f.word(0x10D8CC)))

                hook = f.u.hook_add(UC_HOOK_CODE, inspect, begin=APPEND, end=APPEND)
                try:
                    native.call(0xCD700, (0x41, (key << 6) | (zone << 1) | side,
                                          (11 << 1) | receiver, 0))
                    native.drain()
                finally:
                    f.u.hook_del(hook)
                assert seen == [(1, 1)], (side, receiver, zone, seen)
                assert f.word(hand + 0xC) == 1
                assert f.word(hand + 0x120) & 0x3FC03FFF == descriptor & 0x3FC03FFF
                if zone < 11:
                    assert f.word(source + 0x30 + zone * 20) & 8191 == 0
                else:
                    assert f.word(source + count) == 1
                    assert f.word(source + array) == f.descriptor(key + 2)
                cases += 1
    return cases


def serial_routed_spell_trap_sets():
    native.enable(0xDE84C, 0xD8044)
    f.EXTRA_ENDPOINTS[0xFC0F0] = 0
    cases = 0
    for side in (0, 1):
        for receiver in (0, 1):
            native.setup()
            source = f.BASE + side * STRIDE
            field = f.BASE + receiver * STRIDE + 0x30 + 7 * 20
            key = 258 + side
            descriptor = f.descriptor(key)
            status = f.BASE + 0x1F6D + 4 * key
            f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x111C5C, 0x111C60),
                                     (0x111CAC, 0x111CB0), (0x10CFA8, 0x10D06C),
                                     (status, status + 1))
            f.put(source + 0x14, 2)
            f.put(source + 0x710, f.descriptor(key + 2))
            f.put(source + 0x714, descriptor)
            visited = []
            def inspect_set(uc, pc, size, data):
                packet = f.struct.unpack('<4H', uc.mem_read(0x10D0C0, 8))
                visited.append((pc, f.word(0x10D8D0), f.word(0x10D8CC), packet))

            hooks = [f.u.hook_add(UC_HOOK_CODE, inspect_set, begin=site, end=site)
                     for site in (0xE08E4, APPEND)]
            try:
                native.call(0xCD700, (0x41, (key << 6) | (14 << 1) | side,
                                      (7 << 1) | receiver, 0))
                native.drain()
            finally:
                for hook in hooks:
                    f.u.hook_del(hook)
            assert visited == [(0xE08E4, 1, 1, (0x41, (key << 6) | (14 << 1) | side,
                                                   (7 << 1) | receiver, 0))], visited
            assert f.word(field) & 0x3FC03FFF == descriptor & 0x3FC03FFF
            assert f.word(field + 8) & 0xFFFF == 0
            assert f.word(source + 0x14) == 1
            assert f.word(source + 0x710) == f.descriptor(key + 2)
            cases += 1
    return cases


def buffered_sources():
    f.EXTRA_CODE_RANGES += ((0xD28F4, 0xD3124),)
    f.EXTRA_ENDPOINTS.update({0xD8D2C: 0, 0xFC2D0: 0})
    cases = 0
    for side in (0, 1):
        for role in (0, 1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10C5CC, 0x10C68C), (0x110448, 0x110450),
                                    (0x10CFA8, 0x10D06C))
            f.COPY_SIZES.add(20)
            f.ZERO_SIZES.add(20)
            f.put(0x10C5A0, side ^ role)
            f.put(0x10C5A4, side ^ role ^ 1)
            f.put(0x10C5BC, 17)
            f.put(0x10C5C0, 18)
            record = 0x10C664 + 20 * role
            key = 258 + side
            f.put(record, f.descriptor(key))
            seen = []

            def inspect(uc, pc, size, data):
                seen.append((f.word(0x10D8D0), f.word(record), uc.reg_read(f.UC_MIPS_REG_A0)))

            hook = f.u.hook_add(UC_HOOK_CODE, inspect, begin=APPEND, end=APPEND)
            try:
                native.call(0xCD700, (0x32 | (side << 15), 17 + role, 11, 0))
                native.drain()
            finally:
                f.u.hook_del(hook)
            assert seen == [(2, 0, side)], (side, role, seen)
            hand = f.BASE + side * STRIDE
            assert f.word(hand + 0xC) == 1
            assert f.word(hand + 0x120) & 0x3FC03FFF == f.descriptor(key) & 0x3FC03FFF
            cases += 1
    return cases


def main():
    configure_movement(native_route=True)
    native.enable(0xE9E0C)
    f.EXTRA_ENDPOINTS[0xFC110] = 0
    f.EXTRA_CODE_RANGES += ((0xCF91C, 0xD0798), (0xE9E0C, 0xE9ED8), (0xE0620, 0xE0650), (0xD9390, 0xD9404))
    cases = 0
    for side in (0, 1):
        for slot in (0, 4, 5, 9):
            for destination in (11, 14):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x10CFA8, 0x10D06C))
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                state = f.BASE + side * STRIDE
                field = state + 0x30 + slot * 20
                key = 258 + side
                descriptor = f.descriptor(key)
                neighbor = f.descriptor(key + 2)
                native.q.field(side, slot, 6092)
                f.put(field, descriptor)
                f.put(state + 0xC, 1)
                f.put(state + 0x120, neighbor)
                seen = []

                def inspect(uc, pc, size, data):
                    if pc == APPEND:
                        assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C0, 8)) == (
                            0x40, (slot << 1) | side, (11 << 1) | side, 0
                        )
                        assert f.word(0x10D8D0) == 0 and f.word(0x10D8CC) == 1
                    seen.append((pc, f.word(field) & 8191, f.word(state + 0xC)))

                clear = f.u.hook_add(UC_HOOK_CODE, inspect, begin=CLEAR, end=CLEAR)
                append = f.u.hook_add(UC_HOOK_CODE, inspect, begin=APPEND, end=APPEND)
                try:
                    assert native.call(0xC9564, (side, slot, 0x100 | destination, 0)) == 1
                    assert f.word(field) == descriptor and f.word(state + 0xC) == 1
                    native.drain()
                finally:
                    f.u.hook_del(clear)
                    f.u.hook_del(append)
                assert seen == ([(CLEAR, 6092, 1), (APPEND, 0, 1)] if destination == 11
                                else [(CLEAR, 6092, 1)]), seen
                assert f.word(field) & 8191 == 0
                assert f.word(state + 0x120) == neighbor
                assert f.word(state + 0xC) == (2 if destination == 11 else 1)
                if destination == 11:
                    assert f.word(state + 0x124) & 0x1FFF == 6092
                    assert f.word(state + 0x124) & 0xFFC02000 == descriptor & 0xFFC02000
                cases += 1
    print(f'PASS field-to-hand commit and Graveyard contrast: {cases} MIPS cases')
    print(f'PASS off-field sources into Hand: {off_field_sources()} MIPS cases')
    print(f'PASS cross-side field sources into Hand: {cross_side_field_sources()} MIPS cases')
    print(f'PASS keyed field sources into Hand: {keyed_field_sources()} MIPS cases')
    print(f'PASS keyed off-field sources into Hand: {keyed_off_field_sources()} MIPS cases')
    print(f'PASS serial-routed CMD 0x41 into Hand: {serial_routed_sources()} MIPS cases')
    print(f'PASS CMD 0x41 Spell/Trap Set: {serial_routed_spell_trap_sets()} MIPS cases')
    print(f'PASS CMD 0x32 battle buffer into Hand: {buffered_sources()} MIPS cases')


if __name__ == '__main__':
    main()
