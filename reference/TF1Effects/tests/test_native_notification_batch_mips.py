#!/usr/bin/env python3
"""Original publication sites contrasted with the response eligibility filter."""
from unicorn.mips_const import UC_MIPS_REG_S4, UC_MIPS_REG_S6
from test_native_attack_group0_matcher_mips import f, native

STACK_SITES = (
    (0x0A, 0xC04B4, 60),
    (0x0D, 0x35FB0, 44),
    (0x0E, 0x36610, 92),
    (0x0F, 0xBE19C, 44),
    (0x10, 0xBD5C4, 28),
    (0x11, 0xBE288, 28),
    (0x1A, 0xC43D0, 44),
)


def eligible(code, card, side, current):
    if code in (0x0D, 0x0E, 0x0F):
        return 1
    if code == 0x10:
        return int(card in (4954, 4946))
    if code == 0x17:
        return int(card == 4851 and side != current)
    if code == 0x18:
        return int(card == 4942)
    return 0


def run():
    sites = [(code, jal - 4, jal + 8, offset) for code, jal, offset in STACK_SITES]
    sites += [
        (0x17, 0x39C48, 0x39C54, None),
        (0x18, 0xC1A8C, 0xC1AA0, None),
    ]
    native.setup()
    # The original eligibility scanner jumps past its dispatch table for raw >= 34.
    assert f.word(0xAA0F4) == 0x2C410022
    assert f.word(0xAA0F8) == 0x50200140
    sites += [(0x24, jal - 4, jal + 8, None)
              for jal in (0x8AAB8, 0xBF520, 0xBF6F8, 0xC30F0, 0xC31A8)]
    f.EXTRA_CODE_RANGES += ((0xA9E94, 0xAA018), (0xAA0C0, 0xAA62C))
    f.EXTRA_CODE_RANGES += tuple((start, stop) for _, start, stop, _ in sites)
    cases = 0
    for code, start, stop, offset in sites:
        for side in (0, 1):
            for payload in (0x10000001, 0x200001FF):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                f.put(0x111C60, side)
                if offset is not None:
                    f.put(f.STACK + offset, payload)
                if code == 0x18:
                    f.u.reg_write(UC_MIPS_REG_S4, payload >> 16)
                    f.u.reg_write(UC_MIPS_REG_S6, payload & 0xFFFF)
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.emu_start(start, stop, count=2000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop, stop - 4)
                assert f.word(0x10CFB0) == 1
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([code])
                assert f.word(0x10CFD8) == (0 if code in (0x17, 0x24) else payload)
                for candidate in (0, 1):
                    for card in (4851, 4942, 4946, 4954, 6092):
                        assert native.call(0xAA0C0, (candidate, card)) == eligible(
                            code, card, candidate, side)
                        assert f.word(0x10CE70) == 0
                        cases += 1
    print(f'PASS 5G10.239: {len(sites) * 4} original publications, {cases} original eligibility calls')


def check_battle_end_entry():
    f.EXTRA_CODE_RANGES += ((0x39BF4, 0x39C70),)
    assert f.word(0x1002F8)==0x39C48
    for side in (0,1):
        native.setup()
        f.EXTRA_WRITE_RANGES += ((0x10CFA8,0x10D06C),(0x111CA0,0x111CA4))
        f.u.mem_write(0x10CFA8,bytes(0xC4))
        f.put(0x111C60,side)
        f.put(0x111CA0,0)
        f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
        f.u.emu_start(0x39BF4,0x3A694,count=2000)
        assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x3A694
        assert f.word(0x111CA0)==1
        assert f.word(0x111C60)==side
        assert f.word(0x10CFB0)==1
        assert bytes(f.u.mem_read(0x10CFB8,1))==b'\x17'
        assert f.word(0x10CFD8)==0
    print('PASS 5G10.272: two original Battle Phase end dispatches')


if __name__ == '__main__':
    run()
    check_battle_end_entry()
