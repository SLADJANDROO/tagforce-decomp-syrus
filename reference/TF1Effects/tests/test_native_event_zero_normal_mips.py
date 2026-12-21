#!/usr/bin/env python3
"""Replay the code-zero request for Precious Cards from Beyond."""
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_S0

from test_native_event_zero_battle_mips import QUEUE, f, native, put_slot

ACTION = 0x10D0A4
CARD = 5730


def check_native_tribute_count():
    f.EXTRA_CODE_RANGES += ((0x1DAB0, 0x1DB38),)
    f.EXTRA_ENDPOINTS[0xCD700] = 0
    cases = 0
    for side in (0, 1):
        for choices in ((), (0x0200,), (0x0200, 0x0200), (0x0200, 0x0301),
                        (0x0200, 0x0200, 0x0301), (0x0200, 0x0301, 0x0400)):
            native.setup()
            f.u.mem_write(ACTION + 8, bytes((len(choices), 0xFF)))
            for i, choice in enumerate(choices):
                f.u.mem_write(ACTION + 0x10 + i * 2, f.struct.pack('<H', choice ^ side))
            f.u.reg_write(UC_MIPS_REG_S0, ACTION)
            f.calls.clear()
            f.u.emu_start(0x1DAB0, 0x1DB34, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0x1DB30, 0x1DB34)
            count = sum(i == 0 or value != choices[i - 1] for i, value in enumerate(choices))
            assert f.u.mem_read(ACTION + 9, 1)[0] == count
            assert [args for pc, args in f.calls if pc == 0xCD700] == [
                (0x4A | (((choice ^ side) & 1) << 15), choice >> 8, 0, 0)
                for choice in choices
            ]
            cases += 1
    return cases


def check_normal_publication():
    f.EXTRA_CODE_RANGES += ((0x1E440, 0x1E898),)
    f.EXTRA_ENDPOINTS.update({0xB97F4: 0, 0xE0B38: 1})
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for count in range(4):
                for face_up in (0, 1):
                    native.setup()
                    card = 6611  # native Normal self producer whitelist
                    key = 123 + slot
                    word = side | (slot << 1) | (face_up << 5) | (card << 8) | (key << 23)
                    f.put(ACTION, word)
                    f.u.mem_write(ACTION + 8, bytes((count, count)))
                    put_slot(side, slot, card, key)
                    f.u.reg_write(UC_MIPS_REG_S0, ACTION)
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    f.put(f.STACK + 36, 0)
                    f.calls.clear()
                    f.u.emu_start(0x1E440, 0x1E898 if face_up else 0x1E9AC, count=1000)
                    assert [args[:2] for pc, args in f.calls if pc == 0xB97F4] == (
                        [(side, slot)] if face_up else []
                    )
                    requests = [args[:3] for pc, args in f.calls if pc == QUEUE]
                    if face_up:
                        assert len(requests) == 1
                        header, serial, payload = requests[0]
                        assert header == 0x0C200000 | (side << 31) | (slot << 16) | card
                        assert serial == key
                        assert payload & 0xBFFF == 0x8000 | key | (side << 9) | (slot << 10)
                        assert ((payload >> 18) & 3) == count
                    else:
                        assert not requests
                    cases += 1
    return cases


def check_draw_callback():
    context = 0x10C9E0
    f.EXTRA_CODE_RANGES += ((0x79EA0, 0x7A264),)
    f.EXTRA_ENDPOINTS[0xBEBFC] = 0
    assert (f.word(0x79F70), f.word(0x7A0C4), f.word(0x7A240)) == (
        0x10C20054, 0x24100002, 0x0C02FAFF,
    )
    for side in (0, 1):
        for card in (CARD, CARD - 1):
            native.setup()
            f.u.mem_write(context, f.struct.pack('<HBB', card, side | (5 << 1), 0x10))
            native.call(0x79EA0, (context,))
            assert [args[:2] for pc, args in f.calls if pc == 0xBEBFC] == (
                [(side, 2)] if card == CARD else []
            )
    return 4


def main():
    f.EXTRA_CODE_RANGES += ((0x1E2E0, 0x1E3E8), (0xE0A38, 0xE0B38))
    f.EXTRA_ENDPOINTS[QUEUE] = 1
    assert (f.word(0x1E3CC), f.word(0x1E3D0)) == (0x0C012790, 0x3045FFFF)
    cases = 0
    for side in (0, 1):
        for choices in ((), (257,), (257, 257), (257, 258), (257, 257, 258)):
            for mode in ('active', 'masked', 'inactive', 'other_side', 'wrong_id'):
                native.setup()
                f.u.mem_write(ACTION, f.struct.pack('<B', side))
                for i, key in enumerate(choices):
                    f.u.mem_write(ACTION + 0x10 + i * 2, f.struct.pack('<H', key))
                actor = side ^ (mode == 'other_side')
                card = CARD if mode != 'wrong_id' else CARD - 1
                for slot in (5, 9):
                    key = 123 + slot
                    put_slot(actor, slot, card, key, active=int(mode != 'inactive'))
                    f.snapshot_queries[(0xDF3F0, (actor, slot))] = card
                if mode == 'masked':
                    f.put(0x110448, ((1 << 5) | (1 << 9)) << (16 * actor))
                f.u.reg_write(UC_MIPS_REG_S0, ACTION)
                f.u.reg_write(UC_MIPS_REG_A0, len(choices))
                expected = []
                if len(set(choices)) >= 2 and mode == 'active':
                    expected = [(0x200000 | (side << 31) | (slot << 16) | CARD,
                                 123 + slot, 0) for slot in (5, 9)]
                f.calls.clear()
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.emu_start(0x1E2E0, 0x1E3E8, count=1000)
                # Unicorn can stop before the final reset following the branch-likely loop.
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0x1E3E4, 0x1E3E8)
                actual = [args[:3] for pc, args in f.calls if pc == QUEUE]
                assert actual == expected, (side, choices, mode, actual)
                cases += 1
    cases += check_native_tribute_count() + check_normal_publication() + check_draw_callback()
    print(f'PASS Normal code-zero producer and draw callback: {cases} MIPS contrasts')


if __name__ == '__main__':
    main()
