#!/usr/bin/env python3
"""Replay the hand-return branch through Criosphinx's pending field record."""
from unicorn.mips_const import UC_MIPS_REG_S3, UC_MIPS_REG_S4, UC_MIPS_REG_S7

from test_native_event_zero_battle_mips import QUEUE, block, f, native, put_slot

CARD = 6322
STRIDE = 0xFAC
ACCUMULATOR = f.BASE + 0x3C


def consume(packet):
    f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *packet))
    native.call(0xCD8C4, ())


def route(side, destination, source_slot, token):
    f.u.mem_write(f.STACK + 218, bytes((destination << 3,)))
    f.u.reg_write(UC_MIPS_REG_S3, side)
    f.u.reg_write(UC_MIPS_REG_S4, 6092)
    f.u.reg_write(UC_MIPS_REG_S7, source_slot)
    f.snapshot_queries[0xFC160] = token
    block(0xC7670, 0xC76EC if destination == 11 else 0xC76F0)
    return [args for pc, args in f.calls if pc == 0xCD700]


def check_resolver():
    context = 0x10C9E0
    f.EXTRA_CODE_RANGES += ((0x9D998, 0x9DB08),)
    f.EXTRA_ENDPOINTS[0x2DE14] = 0
    cases = 0
    for turn in (0, 1):
        for lane in (0, 1):
            for matching, entries in ((True, 0), (True, 2), (False, 2)):
                native.setup()
                f.put(0x111C60, turn)
                f.put(0x10CF88, 127)
                f.put(0x10CF8C, turn ^ lane)
                f.put(f.BASE + lane * STRIDE + 12, 3)
                put_slot(turn, 4, CARD, 321)
                f.u.mem_write(context, f.struct.pack('<3H', CARD,
                    (1 << 12) | turn | (4 << 1), (321 if matching else 322) << 6))
                f.put(context + 20, entries << (lane * 8))
                native.call(0x9D998, (context,))
                assert [args for pc, args in f.calls if pc == 0x2DE14] == (
                    [(lane, 1, 0, 0)] if matching and entries else []
                )
                cases += 1
    return cases


def main():
    f.EXTRA_CODE_RANGES += ((0xC7670, 0xC76F0), (0xB8F0C, 0xB8FC4),
                            (0xC4E64, 0xC4EC4), (0xE0A38, 0xE0B38),
                            (0xBC748, 0xBC8A4), (0xCD8C4, 0xCDF90),
                            (0xD183C, 0xD1930))
    f.EXTRA_ENDPOINTS.update({0xB91F4: 0, QUEUE: 1, 0xCD700: 0})
    cases = 0
    for turn in (0, 1):
        for owner in (0, 1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111CAC, 0x111CB0),)
            f.put(0x111C60, turn)
            put_slot(owner, 4, CARD, 321)
            f.snapshot_queries[(0xDF3F0, (owner, 4))] = CARD
            for side, dest, slot, token in ((0, 11, 0, 0), (1, 11, 4, 0),
                                            (1, 11, 4, 0), (1, 11, 5, 0),
                                            (0, 11, 0, 1), (0, 13, 0, 0)):
                packets = route(side, dest, slot, token)
                assert packets == ([(0x3A | (owner << 15), 0x104, 1 << (side * 8), 0)]
                                   if dest == 11 and slot < 5 and not token else [])
                for packet in packets:
                    consume(packet)
                cases += 1
            assert f.word(ACCUMULATOR + owner * STRIDE + 4 * 20) == 0x201
            assert native.call(0xBC748, ()) == 1
            assert [args[:3] for pc, args in f.calls if pc == QUEUE] == [
                (0x200000 | (owner << 31) | (4 << 16) | CARD, 321, 0x201)
            ]
            reset = [args for pc, args in f.calls if pc == 0xCD700]
            assert reset == [(0x3A | (owner << 15), 4, 0, 0)]
            consume(reset[0])
            assert f.word(ACCUMULATOR + owner * STRIDE + 4 * 20) == 0
            assert native.call(0xBC748, ()) == 0
    cases += check_resolver()
    print(f'PASS Criosphinx hand-return record, resolution and reset: {cases} MIPS contrasts')


if __name__ == '__main__':
    main()
