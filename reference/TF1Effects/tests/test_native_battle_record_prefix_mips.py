#!/usr/bin/env python3
"""Replay CMD 0x1F through the native initialization of both battle work records."""

from unicorn import UC_HOOK_CODE

import native_after_move_cases as native

f = native.f
HEADER = 0x10C5A0
RECORDS = HEADER + 44
RECORD_SIZE = 56
PREPARED = 0x41B74


def run():
    native.enable(0xDF3F0)
    f.EXTRA_CODE_RANGES += ((0xCEE44, 0xCEE7C), (0x42BCC, 0x42BD4),
                            (0x41910, PREPARED + 4), (0xEB5A8, 0xEB638),
                            (0xEE404, 0xEE434))
    f.u.hook_add(UC_HOOK_CODE, lambda uc, *_: uc.emu_stop(),
                 begin=PREPARED, end=PREPARED)
    cases = 0
    for first in (0, 1):
        for command_side in (0, 1):
            for suppress in (0, 1):
                for present in (0, 1):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((RECORDS, RECORDS + 2 * RECORD_SIZE),
                                             (HEADER + 156, HEADER + 160),
                                             (HEADER + 176, HEADER + 180))
                    f.put(HEADER + 156, 0xDEADBEEF)
                    f.put(HEADER + 176, 0xDEADBEEF)
                    f.u.mem_write(RECORDS, b'\xA5' * (2 * RECORD_SIZE))
                    f.put(HEADER, first)
                    f.put(HEADER + 4, first ^ 1)
                    f.put(HEADER + 8, suppress)
                    f.put(HEADER + 28, 5)
                    f.put(HEADER + 32, 6)
                    f.put(0x10D0C0, 0x1F | (command_side << 15))
                    f.put(0x10D8CC, 1)
                    f.put(0x111C9C, 7)
                    descriptors = []
                    for index, slot in enumerate((5, 6)):
                        side = first ^ index
                        cid = 6092 if index == 0 or present else 0
                        raw = f.descriptor(258 + index)
                        native.q.field(side, slot, cid)
                        address = f.BASE + 0x30 + side * 0xFAC + slot * 20
                        if cid:
                            f.put(address, raw)
                        else:
                            raw = 0
                        marker = 0x1234 + index
                        f.u.mem_write(address + 6, f.struct.pack('<H', marker))
                        key = (((raw >> 22) & 255) << 1) | ((raw >> 13) & 1)
                        expected_id = 0 if index == 1 and suppress else cid
                        descriptors.append((side, slot, marker, key, expected_id))

                    f.executed.clear()
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    f.u.reg_write(f.UC_MIPS_REG_RA, f.STOP)
                    f.u.emu_start(0xCD8C4, f.STOP, count=2000)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) == PREPARED
                    assert {0xCDAEC, 0x42BCC, 0x41A84, 0xEB628, 0x41B4C} <= f.executed
                    assert 0xEB630 in f.executed
                    assert (0xEE404 in f.executed) == (not present)
                    assert (0x41B68 in f.executed) == bool(suppress)
                    assert f.word(0x111C9C) == 7 and f.word(0x10D8CC) == 1
                    assert f.word(HEADER + 156) == f.word(HEADER + 176) == 0
                    for expected in descriptors:
                        record = RECORDS + RECORD_SIZE * expected[0]
                        actual = f.struct.unpack('<14I', f.u.mem_read(record, RECORD_SIZE))
                        assert actual == (*expected, 0, 0, 0, 0, 0, 0, 0, 0, 0), (actual, expected)
                    cases += 1
    print(f'PASS CMD1F prefix: {cases} two-record snapshots through the dispatcher and original ID getter')


if __name__ == '__main__':
    run()
