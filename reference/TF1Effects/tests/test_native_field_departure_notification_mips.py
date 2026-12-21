#!/usr/bin/env python3
"""Original off-field destination gate for notification 0x1B."""
from unicorn.mips_const import UC_MIPS_REG_S2, UC_MIPS_REG_S3, UC_MIPS_REG_S4, UC_MIPS_REG_S6
from test_native_attack_group0_matcher_mips import f, native


def run():
    f.EXTRA_CODE_RANGES += ((0xA9E94, 0xAA018), (0xC9CDC, 0xC9D24))
    f.EXTRA_ENDPOINTS.update({0xC55DC: 0, 0xFC160: 0})
    cases = 0
    for destination in (0, 5, 10, 11, 12, 13, 14, 15, 16):
        for key in (258, 511):
            for excluded in (0, 1):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                payload = 0x12340000 | key
                f.put(f.STACK + 92, payload)
                f.put(f.STACK + 88, 0x201400)
                f.snapshot_queries[0xFC160] = excluded
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.reg_write(UC_MIPS_REG_S3, destination)
                f.u.reg_write(UC_MIPS_REG_S6, 5799)
                f.u.reg_write(f.UC_MIPS_REG_S1, 0)
                f.executed.clear()
                f.u.emu_start(0xC9CDC, 0xC9D24, count=2000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xC9D24
                expected = destination >= 11 and not excluded
                assert (0xFC160 in f.executed) == (destination >= 11)
                assert f.word(0x10CFB0) == int(expected)
                if expected:
                    assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x1b'
                    assert f.word(0x10CFD8) == payload
                cases += 1
    print(f'PASS 5G10.232: {cases} original field departure notification gate cases')


def graveyard_payload():
    f.EXTRA_CODE_RANGES += ((0xBF054, 0xBF10C), (0xBF26C, 0xBF278))
    for side in (0, 1):
        for cause_side in (0, 1):
            for key in (0, 258, 511):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                f.put(f.STACK + 44, 0)
                for reg, value in ((f.UC_MIPS_REG_SP, f.STACK),
                                   (UC_MIPS_REG_S2, cause_side),
                                   (UC_MIPS_REG_S3, key), (UC_MIPS_REG_S4, side)):
                    f.u.reg_write(reg, value)
                f.u.emu_start(0xBF054, 0xBF10C, count=2000)
                expected = 0xE000 | key | side << 9 | (side ^ cause_side) << 11
                assert f.word(f.STACK + 44) == expected
                f.u.emu_start(0xBF26C, 0xBF278, count=2000)
                assert f.word(0x10CFB0) == 1
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x1c'
                assert f.word(0x10CFD8) == expected
    print('PASS 5G10.232: 12 original 0x1C payload construction/publication cases')


if __name__ == '__main__':
    run()
    graveyard_payload()
