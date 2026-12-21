#!/usr/bin/env python3
"""Original battle damage payload construction, command submission and publication."""
from unicorn.mips_const import UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S4
from test_native_attack_group0_matcher_mips import f, native

RECORD = 0x201400


def execute(start, stop):
    f.u.emu_start(start, stop, count=1000)
    assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop, stop - 4)


def run():
    f.EXTRA_CODE_RANGES += ((0xBD674, 0xBD760), (0xBE198, 0xBE1A4),
                            (0xA9E94, 0xAA018))
    cases = 0
    for amount in (1, 8000, 65535, 65536):
        for source_side in (0, 1):
            for receiving_side in (0, 1):
                for battle_flag in (0, 1):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                    f.u.mem_write(0x10CFA8, bytes(0xC4))
                    f.u.mem_write(RECORD, f.struct.pack(
                        '<5I', amount, source_side, 4, receiving_side, 2))
                    f.put(f.STACK + 44, 0)
                    f.put(0x10C5A8, battle_flag)
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    f.u.reg_write(UC_MIPS_REG_S0, receiving_side)
                    f.u.reg_write(UC_MIPS_REG_S1, 6484)
                    f.u.reg_write(UC_MIPS_REG_S4, RECORD)
                    f.calls.clear()
                    execute(0xBD674, 0xBD760)
                    clamped = min(amount, 65535)
                    payload = (clamped | source_side << 16 | 4 << 17 |
                               receiving_side << 21 | 2 << 22 | battle_flag << 26)
                    assert f.word(f.STACK + 44) == payload
                    assert [args for pc, args in f.calls if pc == 0xCD700] == [
                        (0x25 | receiving_side << 15, clamped, 1, 6484)]
                    execute(0xBE198, 0xBE1A4)
                    assert f.word(0x10CFB0) == 1
                    assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x0f'
                    assert f.word(0x10CFD8) == payload
                    assert all(f.word(f.BASE + p * 0xFAC) == 8000 for p in (0, 1))
                    cases += 1
    print(f'PASS 5G10.240: {cases} original battle damage payload cases')


if __name__ == '__main__':
    run()
