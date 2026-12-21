#!/usr/bin/env python3
"""Native face-down cleanup unlinks a type-3 record from the slot chain."""
from test_native_g1_bonus_reader_mips import a, f, selection

POOL = f.BASE + 0x276C


def run():
    f.EXTRA_CODE_RANGES += ((0xD9730, 0xD98D8), (0xD8AE0, 0xD8C38))
    a.enable(0xD8AE0)
    f.EXTRA_ENDPOINTS[0xD8ED4] = 0
    cases = 0
    for owner in (0, 1):
        for slot in (0, 4):
            for removed in (1, 2, 3):
                selection.init()
                f.ZERO_SIZES = {8}
                f.EXTRA_WRITE_RANGES += ((POOL, POOL + 4096),)
                f.u.mem_write(POOL, bytes(4096))
                a.q.field(owner, slot, 6550)
                head = f.BASE + owner * 0xFAC + 0x3A + 20 * slot
                f.u.mem_write(head, f.struct.pack('<H', 1))
                for index in (1, 2, 3):
                    record_type = 3 if index == removed else 1
                    link = index + 1 if index < 3 else 0
                    f.u.mem_write(POOL + 8 * index, f.struct.pack(
                        '<HBBHH', 6550, record_type, 0, index * 300, link))
                a.call(0xD9730, (owner, slot))
                assert 0xD8AE0 in f.executed
                assert bytes(f.u.mem_read(POOL + 8 * removed, 8)) == bytes(8)
                remaining = [i for i in (1, 2, 3) if i != removed]
                assert f.struct.unpack('<H', f.u.mem_read(head, 2))[0] == remaining[0]
                for index, link in zip(remaining, remaining[1:] + [0]):
                    assert bytes(f.u.mem_read(POOL + 8 * index, 8)) == f.struct.pack(
                        '<HBBHH', 6550, 1, 0, index * 300, link)
                cases += 1
    print(f'PASS 5G10.201: {cases} native unlink cases')


def check_face_down_counter_reset():
    f.EXTRA_CODE_RANGES += ((0xD9730, 0xD98D8), (0xD8AE0, 0xD8C38))
    a.enable(0xD8AE0)
    f.EXTRA_ENDPOINTS[0xD8ED4] = 0
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for occupied in (False, True):
                selection.init()
                f.ZERO_SIZES = {8}
                f.EXTRA_WRITE_RANGES += ((POOL, POOL + 4096),)
                f.u.mem_write(POOL, bytes(32))
                field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                adjacent = f.BASE + side * 0xFAC + 0x30 + 20 * (slot ^ 4)
                a.q.field(side, slot, 6092 if occupied else 0)
                a.q.field(side, slot ^ 4, 6092)
                f.put(field + 0x0C, 9)
                f.put(adjacent + 0x0C, 4)
                if occupied:
                    f.u.mem_write(field + 0x0A, f.struct.pack('<H', 1))
                    a.q.record(1, 513, 3, following=2)
                    a.q.record(2, 513, 1)
                a.call(0xD9730, (side, slot))
                assert (0xD989C in f.executed) == occupied
                assert f.word(field + 0x0C) == (0 if occupied else 9)
                assert f.word(adjacent + 0x0C) == 4
                if occupied:
                    assert bytes(f.u.mem_read(POOL + 8, 8)) == bytes(8)
                    assert f.struct.unpack('<H', f.u.mem_read(field + 0x0A, 2))[0] == 2
                    assert f.struct.unpack('<H', f.u.mem_read(field, 2))[0] & 8191 == 6092
                cases += 1
    print(f'PASS native face-down counter reset: {cases} slot and record cases')


def check_outgoing_relation_cleanup():
    f.EXTRA_CODE_RANGES += ((0xD8ED4, 0xD8F5C),)
    a.enable(0xD8ED4, 0xD8AE0)
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for target_side in (0, 1):
                for target_slot in (5, 10, 11):
                    selection.init()
                    f.ZERO_SIZES = {8}
                    f.EXTRA_WRITE_RANGES += ((POOL, POOL + 4096),)
                    f.u.mem_write(POOL, bytes(48))
                    a.q.field(side, slot, 6092)
                    source_key = (slot << 8) | side
                    target_head = f.BASE + target_side * 0xFAC + 0x3A + target_slot * 20
                    f.u.mem_write(target_head, f.struct.pack('<H', 1))
                    a.q.record(1, source_key, 10, following=2)
                    a.q.record(2, source_key, 11, following=3)
                    a.q.record(3, source_key ^ 1, 10, following=4)
                    a.q.record(4, source_key, 1)
                    a.call(0xD9730, (side, slot))
                    assert {0xD9864, 0xD8F28, 0xD8AE0} <= f.executed
                    assert f.struct.unpack('<H', f.u.mem_read(target_head, 2)) == (3,)
                    assert bytes(f.u.mem_read(POOL + 8, 16)) == bytes(16)
                    assert f.struct.unpack('<H', f.u.mem_read(POOL + 24, 2)) == (source_key ^ 1,)
                    assert f.struct.unpack('<H', f.u.mem_read(POOL + 32, 2)) == (source_key,)
                    cases += 1
    print(f'PASS native face-down outgoing relation cleanup: {cases} target chains')


def check_relation_record_rewrite():
    from unicorn.mips_const import UC_MIPS_REG_T0

    f.EXTRA_CODE_RANGES += ((0xD15FC, 0xD1660), (0xD98D8, 0xD9994), (0xC17DC, 0xC187C))
    f.EXTRA_ENDPOINTS.update({0xDAE78: 0, 0xCD700: 0})
    for side in (0, 1):
        for old_type, new_type in ((3, 0), (3, 2), (3, 7), (7, 2), (7, 7)):
            selection.init()
            index, slot, card = 3, 4, 6550
            record = POOL + index * 8
            f.EXTRA_WRITE_RANGES += ((record, record + 8), (0x10D8CC, 0x10D8D0))
            a.q.field(side, slot, card)
            original = side | slot << 8 if old_type >= 6 else 5284
            f.u.mem_write(record, f.struct.pack("<HBBHH", original, 0xA0 | old_type, 0xCD, 7, 9))
            value = 0x1234 if new_type else 0
            if new_type:
                f.u.reg_write(UC_MIPS_REG_T0, value)
                a.call(0xC1848, (side, slot, index, new_type))
            else:
                a.call(0xC17DC, (side, slot))
                assert not any(pc == 0xCD700 for pc, _ in f.calls)
                f.snapshot_queries[0xDAE78] = index
                a.call(0xC17DC, (side, slot))
            packets = [args for pc, args in f.calls if pc == 0xCD700]
            assert packets == [(side << 15 | 0x38, index << 8 | slot, new_type, value)]
            f.u.mem_write(0x10D0C0, f.struct.pack("<4H", *packets[0]))
            f.put(0x10D8CC, 1)
            a.call(0xCD8C4, ())
            assert {0xCDC7C, 0xD1630, 0xD9988, 0xD9990} <= f.executed
            expected_id = 0 if not new_type else card if old_type >= 6 > new_type else original
            expected_type = 1 if not new_type else 0xA0 | new_type
            assert bytes(f.u.mem_read(record, 8)) == f.struct.pack(
                "<HBBHH", expected_id, expected_type, 0xCD, value, 9)
            assert not f.word(0x10D8CC)
    print("PASS CMD38: ten relation record rewrites, including coordinate-to-ID and logical clear")


if __name__ == '__main__':
    run()
    check_face_down_counter_reset()
    check_outgoing_relation_cleanup()
    check_relation_record_rewrite()
