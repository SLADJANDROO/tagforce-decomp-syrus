#!/usr/bin/env python3
"""Write a native bonus and cover/reveal its recipient through command dispatch."""
from unicorn import UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A3

from test_native_g1_bonus_consumer_mips import a, f, selection, POOL


def dispatch(*words):
    f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *words))
    f.put(0x10D8CC, 1)
    a.call(0xCD8C4, ())


def run():
    f.EXTRA_CODE_RANGES += ((0xD11FC, 0xD1568), (0xD1568, 0xD15FC),
                            (0xD8AB0, 0xD8C38), (0xD8D2C, 0xD8DEC),
                            (0xD9730, 0xD98D8))
    a.enable(0xD8AE0, 0xD8044)
    f.EXTRA_ENDPOINTS[0xD8ED4] = 0
    f.EXTRA_ENDPOINTS[0x48688] = 0
    assert f.word(0x10A21C + 0x35 * 4) == 0xCDC4C
    assert f.word(0xCDC4C) == 0x0C03447F
    cases = 0
    for owner in (0, 1):
        for slot in (0, 2, 4):
            selection.init()
            f.ZERO_SIZES = {8}
            f.EXTRA_WRITE_RANGES += ((POOL, POOL + 4096), (0x111C5C, 0x111C60))
            f.u.mem_write(POOL, bytes(4096))
            a.actor(owner, slot=slot, key=258, active=1)
            field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
            f.put(0x10C084, owner)
            dispatch(0x36 | owner << 15, 0x300 | slot, 6550, 900)
            assert f.u.mem_read(field + 10, 2) == b'\x01\x00'
            cover_packet = (0x35 | owner << 15, slot, 0, 0)
            f.put(0x10D8D0, 2)
            f.snapshot_queries[0xF75D0] = 1
            dispatch(*cover_packet)
            assert f.word(0x10D8D0) == 2 and 0xD9730 not in f.executed
            assert f.u.mem_read(field + 8, 4) == b'\x01\x00\x01\x00'
            boundary = []

            def observe_commit(uc, pc, size, unused):
                boundary.append((uc.reg_read(UC_MIPS_REG_A0),
                                 uc.reg_read(UC_MIPS_REG_A1),
                                 uc.reg_read(UC_MIPS_REG_A3),
                                 bytes(uc.mem_read(field + 8, 2))))

            f.snapshot_queries[0xF75D0] = 0
            hook = f.u.hook_add(UC_HOOK_CODE, observe_commit, begin=0xD14C8, end=0xD14C8)
            try:
                dispatch(*cover_packet)
            finally:
                f.u.hook_del(hook)
            assert boundary == [(owner, slot, 0, bytes(2))]
            boundary.clear()
            assert 0xD9730 in f.executed and 0xD8AE0 in f.executed
            assert f.u.mem_read(field + 8, 4) == bytes(4)
            assert f.u.mem_read(POOL + 8, 8) == bytes(8)
            assert (f.word(field) & 0x1FFF) == 6550
            f.put(0x10D8D0, 2)
            hook = f.u.hook_add(UC_HOOK_CODE, observe_commit, begin=0xD14C8, end=0xD14C8)
            try:
                dispatch(*cover_packet)
            finally:
                f.u.hook_del(hook)
            assert boundary == [(owner, slot, 1, b'\x01\x00')]
            assert 0xD9730 not in f.executed
            assert f.u.mem_read(field + 8, 4) == b'\x01\x00\x00\x00'
            a.enable(0xCD700)
            a.call(0xCD700, (0x36 | owner << 15, 0x300 | slot, 6550, 900))
            a.call(0xCD700, cover_packet)
            assert f.word(0x10D8C8) == 2
            a.drain()
            assert f.u.mem_read(field + 8, 4) == bytes(4)
            assert f.u.mem_read(POOL + 8, 8) == bytes(8)
            assert f.word(0x10D8CC) == 0
            cases += 1
    print(f'PASS 5G10.202: {cases} native bonus write, cover and reveal paths')


def check_counters_cleared_on_set_boundary():
    f.EXTRA_CODE_RANGES += ((0xD0E88, 0xD11FC), (0xD11FC, 0xD1568),
                            (0xD9730, 0xD98D8))
    f.EXTRA_ENDPOINTS.update({0xD8ED4: 0, 0x48688: 0, 0xD8044: 0})
    cases = 0
    for side in (0, 1):
        for command, face_arg, resume in ((0x34, 1, 0xD1084), (0x35, 0, 0xD1488)):
            for busy in (0, 1):
                selection.init()
                slot = 4
                a.actor(side, slot=slot, key=258+side, active=1)
                field = f.BASE + side * 0xFAC + 0x30 + slot * 20
                f.put(field + 0x0C, 9)
                f.put(0x10C084, side)
                f.put(0x10D8D0, 2)
                f.snapshot_queries[0xF75D0] = busy
                samples = []

                def sample(uc, pc, size, data):
                    face = f.struct.unpack('<H', f.u.mem_read(field + 8, 2))[0]
                    samples.append((pc, face, f.word(field + 0x0C)))

                hooks = [f.u.hook_add(UC_HOOK_CODE, sample, begin=pc, end=pc)
                         for pc in (0xD9730, resume)]
                try:
                    dispatch(command | side << 15, slot, face_arg, 0)
                finally:
                    for hook in hooks:
                        f.u.hook_del(hook)
                expected = [] if busy else [(0xD9730, 0, 9), (resume, 0, 0)]
                assert samples == expected, (hex(command), side, busy, samples)
                assert f.word(field + 0x0C) == (9 if busy else 0)
                cases += 1
    print(f'PASS native counter reset caller boundaries: {cases} cover/busy cases')


def check_cmd35_notification_gate():
    f.EXTRA_CODE_RANGES += ((0xD11FC, 0xD1568),)
    f.EXTRA_ENDPOINTS.update({0xD9730: 0, 0x48688: 0, 0xD8044: 0})
    cases = 0
    for side in (0, 1):
        for slot in (0, 4, 5, 10):
            for old_face in (0, 1):
                for busy, flags in ((0, 0), (1, 0), (0, 8), (1, 8)):
                    selection.init()
                    field = f.BASE + side * 0xFAC + 0x30 + slot * 20
                    f.put(field, 6550 | (258 << 22))
                    f.u.mem_write(field + 8, f.struct.pack('<H', old_face))
                    f.put(0x10C084, side)
                    f.put(0x10D8D0, 2)
                    f.snapshot_queries[0xF75D0] = busy
                    # Deliberately pass the existing face, opposite the toggle.
                    updates = []

                    def notify(uc, pc, size, data):
                        updates.append(tuple(uc.reg_read(reg) for reg in
                                             (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A3)))

                    hook = f.u.hook_add(UC_HOOK_CODE, notify, begin=0xD14C8, end=0xD14C8)
                    try:
                        dispatch(0x35 | side << 15, slot, old_face, flags)
                    finally:
                        f.u.hook_del(hook)
                    changed = not busy and not flags
                    face = old_face ^ changed
                    assert f.struct.unpack('<H', f.u.mem_read(field + 8, 2)) == (face,)
                    assert updates == ([(side, slot, face)]
                                       if changed and slot < 5 else [])
                    assert (0xD1454 in f.executed) == changed
                    cases += 1
    print(f'PASS native CMD 0x35 face-write and notification gate: {cases} cases')


if __name__ == '__main__':
    run()
    check_counters_cleared_on_set_boundary()
    check_cmd35_notification_gate()
