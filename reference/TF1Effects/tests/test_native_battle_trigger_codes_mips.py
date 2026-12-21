#!/usr/bin/env python3
"""Contrast original publications for the three adjacent battle codes."""
from unicorn.mips_const import UC_MIPS_REG_S6
from test_native_attack_group0_matcher_mips import f, native


def execute(start, stop):
    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
    f.u.emu_start(start, stop, count=2000)
    assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop, stop - 4), (hex(start), hex(f.u.reg_read(f.UC_MIPS_REG_PC)))


def run():
    f.EXTRA_CODE_RANGES += ((0x34860, 0x3497C), (0x357FC, 0x35808),
                            (0xA9E94, 0xAA018))
    cases = 0
    for actor in (0, 1):
        for actor_slot, target_slot in ((0, 0), (0, 4), (4, 0), (4, 4)):
            for state in (0, 1, 2):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x111CA0, 0x111CA4))
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                for address, value in ((0x10C5A0, actor), (0x10C5A4, 1 - actor),
                                       (0x10C5BC, actor_slot), (0x10C5C0, target_slot),
                                       (0x10C5B8, state), (0x10CE68, 1)):
                    f.put(address, value)
                # Preserve all three publications in the original append buffer.
                f.put(0x10CFA8, 1)
                execute(0x34860, 0x348D8)
                f.put(0x10CE68, 1)
                f.u.reg_write(f.UC_MIPS_REG_V0, 0x110000)
                execute(0x348B4, 0x348D8)
                f.u.reg_write(f.UC_MIPS_REG_V0, 0x110000)
                execute(0x34928, 0x3497C)
                expected = actor | actor_slot << 8 | (1 - actor) << 16 | target_slot << 24
                assert f.u.reg_read(UC_MIPS_REG_S6) == expected
                execute(0x357FC, 0x35808)
                assert f.word(0x10CFB0) == 3
                assert bytes(f.u.mem_read(0x10CFB8, 3)) == bytes((0x12, 0x13, 0x14))
                assert [f.word(0x10CFD8 + 4*i) for i in range(3)] == [
                    int(state == 0), 0, expected]
                cases += 1
    print(f'PASS 5G10.230: {cases} original battle publication contrasts')


def check_battle_step_gate():
    f.EXTRA_CODE_RANGES += ((0x3489C, 0x348D8),)
    for wait in (0, 1):
        for pending in (0, 1):
            native.setup()
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.put(0x10CE68, pending)
            f.EXTRA_ENDPOINTS[0x3259C]=wait
            execute(0x3489C, 0x348D8)
            published=pending and not wait
            assert f.word(0x10CFB0)==published
            assert f.word(0x10CE68)==(0 if published else pending)
            if published:
                assert bytes(f.u.mem_read(0x10CFB8,1))==b'\x13'
                assert f.word(0x10CFD8)==0
    print('PASS 5G10.285: 4 original Battle Step gate and publication cases')


def check_reveal_request():
    assert f.word(0x10AB60) == 0x36A80
    f.EXTRA_CODE_RANGES += ((0x36A80, 0x370D8),)
    f.EXTRA_ENDPOINTS.update({0xBA2F4: 0, 0xBBDDC: 0, 0x49E40: 0, 0xFC1C0: 0})
    cases = 0
    for side in (0, 1):
        for slot, key in ((0, 258), (4, 511)):
            for card in (6000, 6092):
                for target_flag in (0, 1):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((0x111CA0, 0x111CA4),)
                    f.put(0x111CA0, 0)
                    f.put(0x10C5A4, side)
                    f.put(0x10C5A8, 0)
                    f.put(0x10C5C0, slot)
                    f.put(0x10C5C4, target_flag)
                    subject = 0x10C5CC + side * 56
                    f.put(subject + 12, key)
                    f.put(subject + 16, card)
                    assert native.call(0x36A80, (1 - side,)) == 0
                    requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
                    assert requests == ([(0x2A200000 | side << 31 | slot << 16 | card,
                                          key, 0)] if card == 6000 and target_flag else [])
                    assert f.word(0x111CA0) == 1
                    cases += 1
    for side in (0, 1):
        for gate in (0, 1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111CA0, 0x111CA4),)
            f.put(0x111CA0, 1)
            f.put(0x10C5A4, 1 - side)
            f.put(0x10C5A8, 0)
            f.put(0x10C5BC, 4)
            f.put(0x10C5C0, 2)
            subject = 0x10C5CC + side * 56
            other = 0x10C5CC + (1 - side) * 56
            f.put(subject + 12, 511)
            f.put(subject + 16, 6246)
            f.put(subject + 44, 0)
            f.put(other + 12, 258)
            f.put(other + 16, 6246)
            f.put(other + 44, gate)
            native.call(0x36A80, (side,))
            requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
            first = [(0x2A200000 | side << 31 | 4 << 16 | 6246, 511, 0)] if not gate else []
            second = [(0x2A200000 | (1 - side) << 31 | 2 << 16 | 6246, 258, 0)]
            assert requests == first + second, (side, gate, requests, first, second)
            assert 0x36F6C in f.executed
            cases += 1
    print(f'PASS 5G10.310: {cases} original battle reveal request cases')


if __name__ == '__main__':
    run()
    check_battle_step_gate()
    check_reveal_request()
