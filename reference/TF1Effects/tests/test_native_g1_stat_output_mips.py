#!/usr/bin/env python3
"""Exercise the native record loop and final stat writes under controlled rules."""
from test_native_g1_bonus_reader_mips import ENTRY, a, f, selection

OUTPUT = 0x201500
RULES = {0xE0F04: 0, 0xE0A38: 0, 0xE0C90: 0, 0xD9D50: 0, 0xE23B4: 0}


def run():
    f.EXTRA_CODE_RANGES += ((0xD1568, 0xD15FC), (0xD8AB0, 0xD8AE0),
                            (0xD8D2C, 0xD8DEC), (ENTRY, 0xED264),
                            (0xEE264, 0xEE404))
    f.EXTRA_ENDPOINTS.update(RULES)
    cases = 0
    for owner in (0, 1):
        for amounts in ((), (300,), (300, 900), (65535,)):
            for subtract in (0, 1):
                for zero_attack in (0, 1):
                    selection.init()
                    pool = f.BASE + 0x276C
                    f.EXTRA_WRITE_RANGES += ((pool, pool + 24),)
                    f.u.mem_write(pool, bytes(24))
                    head = f.BASE + owner * 0xFAC + 0x3A + 20 * 2
                    for amount in amounts:
                        f.u.mem_write(0x10D0C0, f.struct.pack(
                            '<4H', 0x36 | owner << 15, 0x302, 6550, amount))
                        a.call(0xCD8C4, ())
                    index = f.struct.unpack('<H', f.u.mem_read(head, 2))[0]
                    assert index == int(bool(amounts))
                    f.u.mem_write(OUTPUT, bytes(28))
                    f.put(OUTPUT + 4, 4)
                    f.put(OUTPUT + 20, 1000)
                    f.put(OUTPUT + 24, 800)
                    f.u.mem_write(f.STACK, bytes(256))
                    f.put(f.STACK + 0x70, subtract)
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    registers = dict(V1=index, S0=0, S1=0, S2=200, S3=OUTPUT,
                                     S4=owner, S5=0, S6=100, S7=2, FP=0)
                    for register, value in registers.items():
                        f.u.reg_write(getattr(f, f'UC_MIPS_REG_{register}'), value)
                    f.snapshot_queries[0xE0F04] = zero_attack
                    f.executed.clear()
                    f.u.emu_start(ENTRY if index else 0xEE264, 0xEE404, count=3000)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xEE404
                    sign = -1 if subtract else 1
                    expected = max(0, 1000 + sign * (200 + sum(amounts)))
                    assert f.word(OUTPUT + 20) == (0 if zero_attack else expected)
                    assert f.word(OUTPUT + 24) == 800 + sign * 100
                    cases += 1
    print(f'PASS 5G10.203: {cases} native record loop and ATK/DEF output cases')


def halving():
    cases = 0
    for owner in (0, 1):
        for atk_only in (0, 1, 2):
            for both in (0, 1, 2):
                selection.init()
                f.u.mem_write(OUTPUT, bytes(28))
                f.put(OUTPUT + 20, 1001)
                f.put(OUTPUT + 24, 801)
                f.u.mem_write(f.STACK, bytes(256))
                for register, value in dict(SP=f.STACK, S1=0, S2=0, S3=OUTPUT,
                                             S4=owner, S5=0, S6=0, S7=2, FP=0).items():
                    f.u.reg_write(getattr(f, f'UC_MIPS_REG_{register}'), value)
                f.snapshot_queries[0xD9D50] = atk_only
                f.snapshot_queries[(0xE0C90, (1-owner, 6405))] = both
                f.snapshot_queries[(0xE0C90, (owner, 6405))] = 0
                f.u.emu_start(0xEE264, 0xEE404, count=3000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xEE404
                atk_divisor = 1 << (atk_only + both)
                def_divisor = 1 << both
                assert f.word(OUTPUT + 20) == (1001 + atk_divisor - 1) // atk_divisor
                assert f.word(OUTPUT + 24) == (801 + def_divisor - 1) // def_divisor
                cases += 1
    print(f'PASS 5G10.204: {cases} native stat halving and rounding cases')


if __name__ == '__main__':
    run()
    halving()
