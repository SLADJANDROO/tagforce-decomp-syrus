#!/usr/bin/env python3
"""Original Sakuretsu resolve through masked movement routing."""
from test_native_sakuretsu_callbacks_mips import CONTEXT, f, native, setup


def configure_movement(native_route):
    f.EXTRA_CODE_RANGES += ((0x780D8, 0x78168), (0x48F78, 0x48FD8),
                            (0x571A0, 0x572B4), (0xA3174, 0xA32E0),
                            (0xCA0C0, 0xCA0CC), (0xCA1AC, 0xCA218),
                            (0xC77F4, 0xC7B2C), (0xC9D80, 0xCA0C0),
                            (0xC08C4, 0xC0974), (0xC0A10, 0xC0A94))
    native.enable(0xDADC0, 0xDAAC8)
    f.EXTRA_ENDPOINTS.update({0xE80AC: 1, 0xE7FD8: 0, 0xE8290: 1,
                              0xE858C: 1, 0xD9CB8: 0, 0xD8700: 0, 0xFC1C8: 0})
    if native_route:
        f.EXTRA_CODE_RANGES += ((0xC9564, 0xC9D80), (0xD203C, 0xD28F4), (0xDE618, 0xDE644), (0xE8EFC, 0xE8FA0))
        native.enable(0xC9564, 0xCD700, *native.MOVE_HELPERS)
        f.EXTRA_ENDPOINTS.update({0xE0A38: 0, 0xA9E94: 0, 0xC8844: 0, 0xC55DC: 0, 0xE8D68: 0, 0xFC100: 0, 0x48688: 0, 0xE8E38: 0, 0xFC2B8: 0, 0xFC0F8: 0})


def run(native_route=False):
    configure_movement(native_route)
    cases = 0
    for owner in (0, 1):
        attacker = 1 - owner
        key = 258 + attacker
        for slot in range(5):
            for protected in ((0,) if native_route else (0, 1)):
                setup(owner)
                f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x10CFA8, 0x10CFB0))
                f.put(0x10CFA8, 0)
                f.put(0x111C60, owner)
                native.q.field(attacker, slot, 6092)
                field = f.BASE + attacker * 0xFAC + 0x30 + 20 * slot
                f.put(field, f.descriptor(key))
                f.put(0x10C5A0, attacker)
                f.put(0x10C5BC, slot)
                f.u.mem_write(CONTEXT + 6, f.struct.pack('<BBH', 1, 1,
                                                        attacker | slot << 1 | key << 5))
                bit = 1 << (16 * attacker + slot)
                prepares, routes = [], []

                def prepare(uc, args):
                    prepares.append(args)
                    f.put(0x110448, bit)
                    return 0

                def route(uc, args):
                    routes.append(args)
                    if not protected:
                        f.put(0x110448, bit)
                    return 1

                f.EXTRA_ENDPOINTS.update({0xC7B2C: prepare, 0xC9564: route})
                assert native.call(0x780D8, (CONTEXT,)) == int(not protected)
                assert all(pc in f.executed for pc in (0xCA0C0, 0xC9D80, 0xC7A50, 0xC77F4))
                assert [args[:2] for args in prepares] == [(attacker, slot)]
                if native_route:
                    assert 0xC9564 in f.executed
                    assert f.word(0x10D8C8) == 1
                    assert f.struct.unpack("<4H", f.u.mem_read(0x10D0C8, 8)) == (
                        0x31 | attacker << 15, slot, 0x10E, key)
                else:
                    assert [args[:3] for args in routes] == [(attacker, slot, 14)]
                assert f.word(0x110448) == (0 if protected else bit)
                if native_route:
                    native.drain()
                    assert f.word(field) & 0x1FFF == 0
                    graveyard = f.BASE + attacker * 0xFAC
                    assert f.word(graveyard + 0x14) == 1
                    assert f.word(graveyard + 0x710) & 0x1FFF == 6092
                    moved = f.word(graveyard + 0x710)
                    assert ((moved >> 13) & 1) | (((moved >> 22) & 255) << 1) == key
                cases += 1
    milestone = 217 if native_route else 216
    print(f'PASS 5G10.{milestone}: {cases} native Sakuretsu masked movement cases')


def check_expiry_movement():
    configure_movement(True)
    f.EXTRA_CODE_RANGES += ((0xCA0CC, 0xCA16C + 4),)
    for side in (0, 1):
        for slot in (0, 4):
            setup(side ^ 1)
            key = 258 + side
            state = f.BASE + side * 0xFAC
            field = state + 0x30 + slot * 20
            moved = state + 0x710
            bit = 1 << (side * 16 + slot)
            native.q.field(side, slot, 6092)
            f.put(field, f.descriptor(key))
            f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x10CFA8, 0x10CFB0))
            f.put(0x10CFA8, 0)
            f.put(0x111C60, side ^ 1)
            f.put(0x110448, 0)

            def prepare(uc, args):
                assert args[:2] == (side, slot)
                f.put(0x110448, bit)
                return 0

            f.EXTRA_ENDPOINTS[0xC7B2C] = prepare
            assert native.call(0xCA12C, (side, slot, 1, 0)) == 1
            assert {0xCA0CC, 0xC9D80, 0xC9564, 0xC9D1C} <= f.executed
            departures = [args[1] for pc, args in f.calls if pc == 0xA9E94 and args[0] == 0x1B]
            assert len(departures) == 1
            assert departures[0] & (1 << 15)
            assert departures[0] & 0x1FF == key
            assert f.word(0x10D8C8) == 1
            assert f.struct.unpack("<4H", f.u.mem_read(0x10D0C8, 8)) == (
                0x31 | side << 15, slot, 0x10E, key)
            assert f.word(field) & 0x1FFF == 6092
            native.drain()
            assert f.word(field) & 0x1FFF == 0
            assert f.word(state + 0x14) == 1
            assert f.word(moved) & 0x1FFF == 6092
            assert ((f.word(moved) >> 13) & 1) | (((f.word(moved) >> 22) & 255) << 1) == key
    print("PASS CMD47 expiry movement: four native masked routes to matching Graveyard identity")


def check_card_local_counter_movement():
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2

    configure_movement(True)
    native.enable(0xDF1D4)
    f.EXTRA_CODE_RANGES += (
        (0xCA0CC, 0xCA170), (0x3DB14, 0x3DB5C), (0x3DB78, 0x3DBBC),
        (0xC4EBC, 0xC4F70), (0xDF1D4, 0xDF294), (0xD466C, 0xD487C),
    )
    f.EXTRA_ENDPOINTS[0xFC1F0] = 1
    for side in (0, 1):
        for start, stop, threshold in ((0x3DB14, 0x3DB5C, 3), (0x3DB78, 0x3DBBC, 2)):
            for at_threshold in (False, True):
                setup(side)
                slot, key = 4, 258 + side
                state = f.BASE + side * 0xFAC
                field = state + 0x30 + slot * 20
                bit = 1 << (side * 16 + slot)
                native.q.field(side, slot, 6092)
                f.put(field, f.descriptor(key))
                f.put(field + 12, threshold - (1 if at_threshold else 2))
                f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450), (0x10CFA8, 0x10CFB0), (field, field + 20))
                f.put(0x10CFA8, 0)
                f.put(0x111C60, side)
                f.put(0x110448, 0)

                def prepare(uc, args):
                    assert args[:2] == (side, slot)
                    f.put(0x110448, bit)
                    return 0

                f.EXTRA_ENDPOINTS[0xC7B2C] = prepare
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.reg_write(UC_MIPS_REG_A0, side)
                f.u.reg_write(UC_MIPS_REG_S0, side)
                f.u.reg_write(UC_MIPS_REG_S1, 0)
                f.u.reg_write(UC_MIPS_REG_S2, slot)
                f.calls.clear()
                f.executed.clear()
                f.u.emu_start(start, stop, count=40000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
                assert f.word(0x10D8C8) == (2 if at_threshold else 1)
                assert f.struct.unpack("<4H", f.u.mem_read(0x10D0C8, 8)) == (
                    0x3B | side << 15, slot, 1, 0)
                if at_threshold:
                    assert f.struct.unpack("<4H", f.u.mem_read(0x10D0D0, 8)) == (
                        0x31 | side << 15, slot, 14, key)
                    departures = [args[1] for pc, args in f.calls if pc == 0xA9E94 and args[0] == 0x1B]
                    assert len(departures) == 1 and departures[0] & (1 << 15)
                    assert departures[0] & 0x1FF == key
                native.drain()
                assert f.word(state + 0x14) == int(at_threshold)
                if at_threshold:
                    assert not f.word(field) & 0x1FFF
                    moved = f.word(state + 0x710)
                    assert moved & 0x1FFF == 6092
                    assert ((moved >> 13) & 1) | (((moved >> 22) & 255) << 1) == key
                else:
                    assert f.word(field) & 0x1FFF == 6092
                    assert f.word(field + 12) == threshold - 1
    print("PASS CMD3B expiry: eight threshold positives and negatives through original FIFO and placement")


if __name__ == '__main__':
    run()
    run(native_route=True)
    check_expiry_movement()
    check_card_local_counter_movement()
