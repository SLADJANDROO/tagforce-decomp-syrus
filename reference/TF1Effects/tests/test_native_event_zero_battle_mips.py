#!/usr/bin/env python3
"""Replay three distinct Group-1 code-zero producers in the EU battle frame."""
from unicorn.mips_const import (
    UC_MIPS_REG_A2, UC_MIPS_REG_PC, UC_MIPS_REG_S2, UC_MIPS_REG_S3,
    UC_MIPS_REG_S5, UC_MIPS_REG_SP, UC_MIPS_REG_V0,
)

import native_constructor_cases as native

f = native.f
QUEUE = 0x49E40
TURN = 0x111C60
STRIDE = 0xFAC
RECORD = f.BASE + 0x276C + 8


def block(start, stop, value=0):
    f.calls.clear()
    f.executed.clear()
    f.u.reg_write(UC_MIPS_REG_SP, f.STACK)
    f.u.reg_write(UC_MIPS_REG_V0, value)
    f.u.emu_start(start, stop, count=1000)
    assert f.u.reg_read(UC_MIPS_REG_PC) == stop
    return [args[:3] for pc, args in f.calls if pc == QUEUE]


def put_slot(player, slot, card, key, active=1, flags=0):
    address = f.BASE + player * STRIDE + 20 * slot + 0x30
    f.u.mem_write(address, f.struct.pack('<I4xH6xI',
                  card | ((key & 1) << 13) | ((key >> 1) << 22), active, flags))


def participant_cases():
    cases = 0
    for player in (0, 1):
        for slot in (0, 4):
            for present in (0, 1):
                native.setup()
                participant = 0x10C5CC + 56 * player
                f.put(0x10C5BC, slot)
                f.u.mem_write(participant + 12, f.struct.pack('<H', 321))
                f.u.reg_write(UC_MIPS_REG_S2, participant)
                f.u.reg_write(UC_MIPS_REG_S3, present)
                f.u.reg_write(UC_MIPS_REG_S5, player)
                f.u.reg_write(UC_MIPS_REG_A2, 6092)
                expected = [(0x200000 | (player << 31) | (slot << 16) | 6092,
                             321, 0)] if present else []
                assert block(0x394C4, 0x3950C) == expected
                cases += 1
    return cases


def relation_cases():
    cases = 0
    for player in (0, 1):
        for slot in (0, 4):
            for card, tag, active, flags in ((6814, 10, 1, 0), (6814, 11, 1, 0),
                                             (6814, 10, 0, 0), (6814, 10, 1, 2),
                                             (6814, 10, 1, 32), (6813, 10, 1, 0)):
                native.setup()
                f.u.mem_write(RECORD, f.struct.pack('<HHHH', (slot << 8) | player, tag, 0, 0))
                put_slot(player, slot, card, 321, active, flags)
                expected = [(0x200000 | (player << 31) | (slot << 16) | card, 321, 0)]
                if (card, tag, active, flags) != (6814, 10, 1, 0):
                    expected = []
                assert block(0x39544, 0x3971C, 1) == expected
                cases += 1
    return cases


def slot_search_cases():
    cases = 0
    for turn in (0, 1):
        for player in (0, 1):
            for card, active, flags, masked in ((5182, 1, 0, 0), (5181, 1, 0, 0),
                                                  (5182, 0, 0, 0), (5182, 1, 2, 0),
                                                  (5182, 1, 32, 0), (5182, 1, 0, 1)):
                native.setup()
                f.put(TURN, turn)
                f.put(0x110448, masked << (10 + 16 * player))
                for side in (0, 1):
                    slot_id = card if side == player else 0
                    put_slot(side, 10, slot_id, 222 + side, active, flags)
                    f.snapshot_queries[(0xDF3F0, (side, 10))] = slot_id
                found = (card, active, flags, masked) == (5182, 1, 0, 0)
                expected = [(0x2A143E | (player << 31) | ((player != turn) << 24),
                             222 + player, 0)] if found else []
                assert block(0x39728, 0x397D4) == expected
                assert [args[:2] for pc, args in f.calls if pc == 0xDF3F0] == [
                    (0, 10), (1, 10)
                ]
                cases += 1
    return cases


def arena_resolution_cases():
    # The original G1 row for Arena delle Amazzoni.
    assert f.struct.unpack('<6I', f.u.mem_read(0x1056CC, 24)) == (
        5182, 0x89014, 0, 0, 0x5C820, 0,
    )
    assert f.struct.unpack('<6I', f.u.mem_read(0x10785C, 24)) == (
        6814, 0x7835C, 0x591E0, 0, 0, 0xA4330,
    )
    context = 0x10C9E0
    f.EXTRA_CODE_RANGES += ((0x5C820, 0x5C8D8),)
    f.EXTRA_ENDPOINTS.update({0x5B564: 100, 0x5C4D8: 1, 0xBD2E8: 0})
    cases = 0
    for side in (0, 1):
        for other in (0, 1):
            for lp, resolve in ((100, 1), (101, 0), (101, 1)):
                native.setup()
                f.u.mem_write(context, f.struct.pack('<HBB', 5182, side, other << 6))
                recipient = side ^ other
                f.put(f.BASE + recipient * STRIDE, lp)
                f.snapshot_queries[0x5C4D8] = resolve
                expected_return = 0xFFFFFFFF if lp == 100 else resolve
                assert native.call(0x5C820, (context, 0)) == expected_return
                assert [args[:2] for pc, args in f.calls if pc == 0xBD2E8] == (
                    [(recipient, 100)] if lp > 100 and resolve else []
                )
                cases += 1
    return cases


def cleanup_continuation_cases():
    stage, substage, phase_guard = 0x111C9C, 0x111CA0, 0x111CA4
    dispatcher = 0x3A760
    native.enable(dispatcher, 0x38D6C)
    f.EXTRA_CODE_RANGES += ((dispatcher, 0x3A7C8), (0x38D6C, 0x39BF4))
    f.EXTRA_ENDPOINTS.update({0x3ECF4: 0, 0xDAF9C: 0, 0xE5020: 0, 0xC14B4: 0})
    assert f.word(0x10AB3C + 11 * 4) == 0x38D6C
    cases = 0
    for side in (0, 1):
        for terminal, record, used, legal in ((1, 0, 0, 0), (0, 0, 0, 0),
                                               (0, 1, 1, 1), (0, 1, 0, 0),
                                               (0, 1, 0, 1)):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((stage, phase_guard + 4), (0x10C5B8, 0x10C5BC))
            for address, value in ((stage, 11), (substage, 1), (phase_guard, 1),
                                   (0x10C5A0, side), (0x10C5A4, 0),
                                   (0x10C5B8, 0), (0x10C5BC, 0), (0x10C5C0, 0)):
                f.put(address, value)
            for additional in (side, side ^ 1):
                f.u.mem_write(0x10C5CC + 56 * additional, bytes(24))
            put_slot(side, 0, 5835, 0, flags=used << 23)
            f.snapshot_queries.update({0x3ECF4: terminal, 0xDAF9C: record, 0xE5020: legal})
            assert native.call(dispatcher, (side,)) == 0
            assert 0x39A94 in f.executed
            assert [args for pc, args in f.calls if pc == 0xCD700] == [(0x1E, 0, 0, 0)]
            assert not any(pc == QUEUE for pc, _ in f.calls)
            extra_attack = not terminal and record and not used and legal
            assert f.word(stage) == (12 if terminal else 2 if extra_attack else 11)
            assert f.word(substage) == (0 if terminal or extra_attack else 2)
            assert f.word(0x10C5B8) == int(extra_attack)
            if not terminal and not extra_attack:
                assert native.call(dispatcher, (side,)) == 0
                assert (f.word(stage), f.word(substage)) == (1, 0)
                assert not any(pc in (QUEUE, 0xCD700) for pc, _ in f.calls)
            cases += 1
    return cases


def main():
    f.EXTRA_CODE_RANGES += ((0x394C4, 0x3950C), (0x39544, 0x3971C),
                            (0x39728, 0x397D4), (0xE0A38, 0xE0B38))
    f.EXTRA_ENDPOINTS[QUEUE] = 1
    count = (participant_cases() + relation_cases() + slot_search_cases() +
             arena_resolution_cases() + cleanup_continuation_cases())
    print(f'PASS code-zero battle producers: {count} MIPS contrasts')


if __name__ == '__main__':
    main()
