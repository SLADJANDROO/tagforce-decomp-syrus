#!/usr/bin/env python3
"""Read the record created by original command 0x36 through the native stat dispatch."""
import native_g1_selection_cases as selection

a, f = selection.a, selection.f

ENTRY = 0xECD54
CONTINUATION = 0xEE264


def run():
    f.EXTRA_CODE_RANGES += ((0xD1568, 0xD15FC), (0xD8AB0, 0xD8AE0),
                            (0xD8D2C, 0xD8DEC), (ENTRY, 0xED264))
    assert f.word(0x10A578 + 3 * 4) == 0xECDC4
    cases = 0
    for owner in (0, 1):
        for slot in (0, 4):
            for card_id, record_type in ((6550, 3), (0x6400, 3), (6550, 14)):
                for amount in (0, 300, 1500, 65535):
                    selection.init()
                    pool = f.BASE + 0x276C
                    f.EXTRA_WRITE_RANGES += ((pool, pool + 16),)
                    f.u.mem_write(pool, bytes(16))
                    head = f.BASE + owner * 0xFAC + 0x3A + 20 * slot
                    f.u.mem_write(0x10D0C0, f.struct.pack(
                        '<4H', 0x36 | owner << 15, (record_type << 8) | slot, card_id, amount))
                    a.call(0xCD8C4, ())
                    record = f.struct.unpack('<H', f.u.mem_read(head, 2))[0]
                    assert record == 1
                    f.u.reg_write(f.UC_MIPS_REG_V1, record)
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    f.u.reg_write(f.UC_MIPS_REG_S1, 2000)
                    f.u.reg_write(f.UC_MIPS_REG_S5, 1500)
                    f.executed.clear()
                    f.u.emu_start(ENTRY, CONTINUATION, count=500)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) == CONTINUATION
                    applies = card_id == 6550 and record_type == 3
                    assert (0xED258 in f.executed) == applies
                    assert f.u.reg_read(f.UC_MIPS_REG_S1) == 2000 + (amount if applies else 0)
                    assert f.u.reg_read(f.UC_MIPS_REG_S5) == 1500
                    cases += 1
    print(f'PASS 5G10.199: {cases} native writer-to-ATK accumulator cases')


def cleanup_selection():
    f.EXTRA_CODE_RANGES += ((0xD9730, 0xD98D8),)
    f.EXTRA_ENDPOINTS.update({0xD8AE0: 0, 0xD8ED4: 0})
    pool = f.BASE + 0x276C
    cases = 0
    for owner in (0, 1):
        for slot in (0, 4):
            for active_card in (0, 6550):
                selection.init()
                a.q.field(owner, slot, active_card)
                head = f.BASE + owner * 0xFAC + 0x3A + 20 * slot
                f.u.mem_write(head, f.struct.pack('<H', 1))
                types = (1, 2, 3, 4, 6, 7, 8, 9, 10)
                for index, record_type in enumerate(types, 1):
                    next_record = index + 1 if index < len(types) else 0
                    f.u.mem_write(pool + index * 8, f.struct.pack(
                        '<HBBHH', 6550, record_type, 0, 900, next_record))
                a.call(0xD9730, (owner, slot))
                expected = [2, 3, 6, 8] if active_card else []
                assert [args[0] for pc, args in f.calls if pc == 0xD8AE0] == expected
                cases += 1
    print(f'PASS 5G10.200: {cases} native face-down cleanup selection cases')


def check_cmd47_writer():
    f.EXTRA_CODE_RANGES += ((0xCCC68, 0xCCDC8), (0xD8AB0, 0xD8AE0), (0xD8D2C, 0xD8DEC))
    a.enable(0xD8D2C)
    f.EXTRA_ENDPOINTS.update({0xD8F5C: 0, 0xDF2C8: 0})
    pool = f.BASE + 0x276C
    assert f.word(0x10A21C + 4 * 0x47) == 0xCDD6C
    for side in (0, 1):
        for candidate in (0, 300, 900):
            selection.init()
            slot = 4
            a.q.field(side, slot, 6550)
            head = f.BASE + side * 0xFAC + 0x3A + slot * 20
            f.u.mem_write(pool, bytes(16))
            f.EXTRA_WRITE_RANGES += ((pool, pool + 16), (0x10D8CC, 0x10D8D4))
            f.snapshot_queries[0xDF2C8] = candidate
            f.u.mem_write(0x10D0C0, f.struct.pack("<4H", side << 15 | 0x47, slot, 500, 0))
            f.put(0x10D8CC, 1)
            f.put(0x10D8D0, 0)
            a.call(0xCD8C4, ())
            amount = candidate if 0 < candidate < 500 else 500
            assert f.struct.unpack("<H", f.u.mem_read(head, 2))[0] == 1
            assert f.struct.unpack("<HBBHH", f.u.mem_read(pool + 8, 8)) == (4400, 3, 0, amount, 0)
            assert [args for pc, args in f.calls if pc == 0xF7588] == [(0x26, side, slot, amount)]
            f.u.reg_write(f.UC_MIPS_REG_V1, 1)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(f.UC_MIPS_REG_S1, 2000)
            f.u.reg_write(f.UC_MIPS_REG_S5, 1500)
            f.u.emu_start(ENTRY, CONTINUATION, count=500)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == CONTINUATION
            assert f.u.reg_read(f.UC_MIPS_REG_S1) == 2000
            assert f.u.reg_read(f.UC_MIPS_REG_S5) == 1500
            assert f.word(0x10D8D0) == 1
            f.snapshot_queries[0xF75D0] = 0
            a.call(0xCD8C4, ())
            assert not f.word(0x10D8CC) and 0xCCD60 not in f.executed
    print("PASS CMD47: six original type-3 record writes, cap and UI release")


def check_cmd47_reader():
    a.enable(0xDF2C8)
    f.EXTRA_CODE_RANGES += ((0xDF294, 0xDF2F8), (0xDB2D4, 0xDB380))
    pool = f.BASE + 0x276C
    for side in (0, 1):
        for entries, expected in (
            ((), 0),
            (((4400, 3, 5), (4400, 7, 3)), 3),
            (((4400, 3, 3), (4400, 3, 5)), 3),
            (((6550, 3, 99), (4400, 3, 0)), 0),
            (((4400, 3, 0xFFFF),), 0xFFFF),
        ):
            selection.init()
            slot = 4
            head = f.BASE + side * 0xFAC + 0x3A + slot * 20
            f.u.mem_write(head, f.struct.pack("<H", bool(entries)))
            for index, (key, kind, value) in enumerate(entries, 1):
                f.u.mem_write(pool + index * 8, f.struct.pack(
                    "<HBBHH", key, kind, 0, value, index + 1 if index < len(entries) else 0))
            assert a.call(0xDF2C8, (side, slot)) == expected
            assert (0xDB340 in f.executed) == bool(entries)
    print("PASS CMD47 reader: ten native linked-list minimum and sentinel contrasts")


def check_cmd47_end_phase():
    from unicorn import UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_S1, UC_MIPS_REG_S2, UC_MIPS_REG_S5

    f.EXTRA_CODE_RANGES += ((0x3DDF0, 0x3DE6C), (0xCA0CC, 0xCA170))
    removal_requests = []

    def capture_removal(uc, args):
        context, mask, zone, flags = args
        removal_requests.append((bytes(uc.mem_read(context, 24)), mask, zone, flags))
        return 0

    f.EXTRA_ENDPOINTS.update({0xCD700: 0, 0xC9D80: capture_removal})
    pool = f.BASE + 0x276C
    for side in (0, 1):
        for value in (0, 1, 2, 5):
            for pending in (0, 1):
                selection.init()
                slot = 4
                head = f.BASE + side * 0xFAC + 0x3A + slot * 20
                f.u.mem_write(head, f.struct.pack("<H", 1))
                f.u.mem_write(pool + 8, f.struct.pack("<HBBHH", 4400, 3, 0, value, 0))
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.reg_write(UC_MIPS_REG_S1, pending)
                f.u.reg_write(UC_MIPS_REG_S2, slot)
                f.u.reg_write(UC_MIPS_REG_S5, side)
                f.calls.clear()
                f.executed.clear()
                removal_requests.clear()

                def stop_at_tail(uc, pc, size, data):
                    if pc in (0x3DE64, 0x3DE6C):
                        uc.emu_stop()

                hook = f.u.hook_add(UC_HOOK_CODE, stop_at_tail, begin=0x3DE64, end=0x3DE6C)
                try:
                    f.u.emu_start(0x3DDF0, 0x3DE6C, count=500)
                finally:
                    f.u.hook_del(hook)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == (
                    0x3DE64 if value == 1 and not pending else 0x3DE6C)
                assert [args for pc, args in f.calls if pc == 0xCD700] == (
                    [(side << 15 | 0x47, slot, value - 1, 0)] if value else [])
                context = bytes((0, 0, side ^ 1)) + bytes(21)
                assert removal_requests == ([(context, 1 << (side * 16 + slot), 14, 2)]
                                            if value == 1 and not pending else [])
    print("PASS CMD47 End Phase: sixteen decrement and expiry-mask cases")


if __name__ == '__main__':
    run()
    cleanup_selection()
    check_cmd47_writer()
    check_cmd47_reader()
    check_cmd47_end_phase()
