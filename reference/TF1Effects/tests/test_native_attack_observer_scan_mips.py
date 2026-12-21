#!/usr/bin/env python3
"""Original attack observer scan and separate 0x12 publication arguments."""
from test_native_attack_g1_producer_mips import f, native

ENTRY = 0x34760
END = 0x348D8


def run(native_publication=False):
    f.EXTRA_CODE_RANGES += ((ENTRY, END),)
    f.EXTRA_ENDPOINTS[0xA9E94] = 0
    if native_publication:
        f.EXTRA_CODE_RANGES += ((0xA9E94, 0xAA018),)
        native.enable(0xA9E94)
    cases = 0
    for owner in (0, 1):
        for card_id in (6449, 5439, 5113, 6092):
            for active, flags in ((1, 0), (0, 0), (1, 2), (1, 32), (2, 34)):
                for battle_flag in (0, 1, 2):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((0x111CA0, 0x111CA4),)
                    f.put(0x111CA0, 51)
                    if native_publication:
                        f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                        f.u.mem_write(0x10CFA8, bytes(0xC4))
                        f.put(0x111C60, 1 - owner)
                        f.put(0x111C7C, 0)
                    f.put(0x10CE68, 1)
                    f.put(0x10C5B8, battle_flag)
                    for slot, key in ((5, 258), (9, 511)):
                        native.q.field(owner, slot, card_id, active, flags)
                        field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
                        f.put(field, (f.descriptor(key) & ~8191) | card_id)
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    f.u.reg_write(f.UC_MIPS_REG_S0, owner)
                    f.calls.clear()
                    f.u.emu_start(ENTRY, END, count=1000)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) == END
                    payload = int(battle_flag == 0)
                    accepted = card_id != 6092 and active & ~int(bool(flags & 34))
                    expected = [
                        (0x24200000 | owner << 31 | slot << 16 | card_id, key, payload)
                        for slot, key in ((5, 258), (9, 511))
                    ]
                    assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                        expected if accepted else [])
                    if native_publication:
                        assert f.word(0x10CFB0) == 1
                        assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x12'
                        assert f.word(0x10CFD8) == payload
                        assert f.word(0x10D060) == 1 - owner
                    else:
                        assert [args[:2] for pc, args in f.calls if pc == 0xA9E94] == [(0x12, payload)]
                    assert f.word(0x10CE68) == 0 and f.word(0x111CA0) == 52
                    cases += 1
    milestone = 220 if native_publication else 219
    print(f'PASS 5G10.{milestone}: {cases} attack scan and independent publication cases')


if __name__ == '__main__':
    run()
    run(native_publication=True)
