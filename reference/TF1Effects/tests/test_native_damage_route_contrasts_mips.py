#!/usr/bin/env python3
"""Ten pending-battle and effect-damage producer comparisons."""
from unicorn.mips_const import UC_MIPS_REG_S0
from test_native_attack_group0_matcher_mips import f, native

BUFFER = 0x10CFA8
PENDING = 0x10C5A0 + 156
PENDING_CASES = ((0, 0, 0), (0, 1, 1), (1, 1, 7999),
                 (1, 0, 65535), (0, 1, 65536))
EFFECT_CASES = ((0, 0, 0, 0), (1, 125, 0, 0), (0, 65536, 0, 0),
                (0, 125, 1, 6149), (1, 125, 0, 6224))


def reset():
    native.setup()
    f.EXTRA_WRITE_RANGES += ((BUFFER, 0x10D06C),)
    f.u.mem_write(BUFFER, bytes(0xC4))
    f.calls.clear()
    f.executed.clear()


def check_publication(code, masked_payload, mask):
    assert f.word(0x10CFB0) == 1
    assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([code])
    assert f.word(0x10CFD8) & mask == masked_payload
    assert [f.word(f.BASE + p * 0xFAC) for p in (0, 1)] == [8000, 8000]


def run():
    f.EXTRA_CODE_RANGES += ((0x36554, 0x3661C), (0xBD4B4, 0xBD5E8),
                            (0xA9E94, 0xAA018))
    f.EXTRA_ENDPOINTS.update({0xDADC0: 0, 0xE0C90: 0, 0xBBF38: 0})
    for index, receiver, amount in PENDING_CASES:
        reset()
        record = PENDING + 20 * index
        for i, value in enumerate((amount, 1 - receiver, 4, receiver, 2)):
            f.put(record + 4 * i, value)
        f.put(f.STACK + 92, 0)
        f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
        f.u.reg_write(UC_MIPS_REG_S0, index)
        stop = 0x36618 if amount else 0x3661C
        f.u.emu_start(0x36554, stop, count=2000)
        assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
        if amount:
            packed = min(amount, 65535) | (1 - receiver) << 16 | 4 << 17 | receiver << 21 | 2 << 22
            check_publication(0x0E, packed, 0x03FFFFFF)
        else:
            assert f.word(0x10CFB0) == 0
        assert not any(pc == 0xCD700 for pc, _ in f.calls)

    for receiver, amount, mode, blocker in EFFECT_CASES:
        reset()

        def damage_gate(uc, args):
            assert args[:2] == (receiver, 11)
            return int(args[2] == blocker)

        f.EXTRA_ENDPOINTS[0xDADC0] = damage_gate
        accepted = bool(amount and not blocker)
        assert native.call(0xBD4B4, (receiver, amount, mode, 5531)) == int(accepted)
        commands = [args for pc, args in f.calls if pc == 0xCD700]
        if accepted:
            clamped = min(amount, 65535)
            assert commands == [(0x25 | receiver << 15, clamped, 0, 0)]
            check_publication(0x10, clamped | receiver << 16, 0x1FFFF)
        else:
            assert not commands and f.word(0x10CFB0) == 0
    print('PASS 5G10.242: 5 pending battle and 5 effect damage producer scenarios')


if __name__ == '__main__':
    run()
