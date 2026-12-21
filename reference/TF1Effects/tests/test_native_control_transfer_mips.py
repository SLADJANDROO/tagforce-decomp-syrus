#!/usr/bin/env python3
"""Original one-way control transfer, contrasted with occupied destinations."""
from test_native_attack_group0_matcher_mips import f, native

PRODUCER = 0xC2E68
CONSUMER = 0xD05EC


def run():
    f.EXTRA_CODE_RANGES += ((PRODUCER, 0xC2F54), (CONSUMER, 0xD09D8))
    f.EXTRA_ENDPOINTS.update({0xC2B74: 0, 0xC2C44: 0, 0x48688: 0, 0xD9994: 0})
    native.enable(0xD761C, 0xDE644)
    assert f.word(0x10A21C + 4 * 0x3D) == 0xCDCCC
    cases = 0
    for side in (0, 1):
        for source_slot, target_slot, populated, blocked in (
            (0, 4, True, False), (2, 2, True, False), (4, 0, True, False),
            (0, 4, False, False), (4, 0, True, True),
        ):
            native.setup()
            f.COPY_SIZES.add(20)
            other = 1 - side
            src = f.BASE + side * 0xFAC + 0x30 + 20 * source_slot
            dst = f.BASE + other * 0xFAC + 0x30 + 20 * target_slot
            key = 258 + side
            source = f.struct.pack('<5I', f.descriptor(key), 0x12340102, 1, 0, 0)
            if populated:
                f.u.mem_write(src, source)
            if blocked:
                f.u.mem_write(dst, f.struct.pack('<5I', f.descriptor(510 + other), 0, 1, 0, 0))
            before = [bytes(f.u.mem_read(addr, 20)) for addr in (src, dst)]
            a = side | source_slot << 8
            b = other | target_slot << 8
            native.call(PRODUCER, (a, b))
            assert [bytes(f.u.mem_read(addr, 20)) for addr in (src, dst)] == before
            commands = [args for pc, args in f.calls if pc == 0xCD700]
            if populated and not blocked:
                assert commands == [(0x3D | side << 15, a, b, 0)]
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *commands[0]))
                f.put(0x10D8D0, 1)
                f.EXTRA_WRITE_RANGES += ((src, src + 20), (dst, dst + 20))
                f.EXTRA_WRITE_RANGES += ((0x110448, 0x11044C),)
                from unicorn import UC_HOOK_CODE
                clear_samples = []
                def before_clear(uc, pc, size, data):
                    clear_samples.append((f.word(src), f.word(dst)))
                hook = f.u.hook_add(UC_HOOK_CODE, before_clear, begin=0xD0898, end=0xD0898)
                try:
                    native.call(CONSUMER, ())
                finally:
                    f.u.hook_del(hook)
                assert clear_samples == [(f.descriptor(key), f.descriptor(key))]
                # The destination already holds the physical card when the old
                # slot is cleared. This is a control change, without field exit.
                assert 0xD087C in f.executed and 0xD0898 in f.executed
                assert not {0xE0650, 0xE07A8}.intersection(f.executed)
                assert f.word(0x10D8D0) == 2
                assert bytes(f.u.mem_read(src, 20)) == bytes(20)
                card = f.word(dst)
                assert card & 0x1FFF == 6092
                assert ((card >> 13) & 1) | (((card >> 22) & 255) << 1) == key
            else:
                assert not commands
            cases += 1
    print(f'PASS 5G10.246: {cases} original unilateral control transfer scenarios')



def check_relation_transfer():
    f.EXTRA_CODE_RANGES += ((0xD9994, 0xD9A5C),)
    native.enable(0xD9994)
    pool=f.BASE+0x276C
    cases=0
    for side in (0,1):
        for source_slot,dest_slot in ((0,4),(4,0)):
            for kind in (10,11):
                native.setup()
                f.COPY_SIZES.add(20)
                other=side^1
                source=f.BASE+side*0xFAC+0x30+source_slot*20
                dest=f.BASE+other*0xFAC+0x30+dest_slot*20
                witness=f.BASE+0x30+10*20
                source_ref=(source_slot<<8)|side
                dest_ref=(dest_slot<<8)|other
                f.u.mem_write(source,f.struct.pack('<5I',f.descriptor(258),0,1|(1<<16),0,0))
                f.u.mem_write(witness,f.struct.pack('<5I',f.descriptor(511),0,1|(2<<16),0,0))
                # Incoming relation on the moved card; outgoing and controls on another.
                f.u.mem_write(pool+8,b''.join(f.struct.pack('<HBBHH',key,cls,0,0,nxt)
                    for key,cls,nxt in ((0xA00,kind,0),(source_ref,kind,3),
                                        (source_ref,1,4),(source_ref^1,kind,0))))
                f.EXTRA_WRITE_RANGES += ((source,source+20),(dest,dest+20),
                                         (pool,pool+40),(0x110448,0x11044C))
                f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x3D|(side<<15),source_ref,dest_ref,0))
                f.put(0x10D8D0,1)
                native.call(CONSUMER,())
                assert {0xD087C,0xD0898,0xD0910,0xD9A28} <= f.executed
                assert f.u.mem_read(source,20)==bytes(20)
                assert f.struct.unpack('<H',f.u.mem_read(dest+10,2))==(1,)
                assert f.struct.unpack('<H',f.u.mem_read(witness+10,2))==(2,)
                assert [f.struct.unpack('<H',f.u.mem_read(pool+8*node,2))[0]
                        for node in range(1,5)]==[0xA00,dest_ref,source_ref,source_ref^1]
                for node,nxt in ((1,0),(2,3),(3,4),(4,0)):
                    assert f.struct.unpack('<H',f.u.mem_read(pool+8*node+6,2))==(nxt,)
                cases+=1
    print(f'PASS native CMD 0x3D preserves incoming and rekeys outgoing relations: {cases} cases')

def run_return():
    f.EXTRA_CODE_RANGES += ((0xC0C38, 0xC0DB4),)
    f.EXTRA_ENDPOINTS.update({0xE7A44: 0, 0xE74F4: 0, 0xE2CCC: 4,
                              0xDE4A0: 0, 0xCA12C: 0})
    cases = 0
    for side in (0, 1):
        for outcome in ('return', 'blocked', 'same_side', 'no_space', 'retry_limit'):
            native.setup()
            f.COPY_SIZES.add(20)
            slot, target, key = 2, 4, 258 + side
            src = f.BASE + side * 0xFAC + 0x30 + 20 * slot
            dst = f.BASE + (1-side) * 0xFAC + 0x30 + 20 * target
            f.u.mem_write(src, f.struct.pack('<5I', f.descriptor(key), 0, 1, 0, 0))
            f.EXTRA_WRITE_RANGES += ((0x111CB0, 0x111CB4), (0x110448, 0x11044C),
                                     (src, src + 20), (dst, dst + 20))
            f.put(0x111CB0, 9 if outcome == 'retry_limit' else 0)
            f.snapshot_queries[0xE7A44] = int(outcome == 'blocked')
            f.snapshot_queries[0xE74F4] = side if outcome == 'same_side' else 1 - side
            f.snapshot_queries[0xE2CCC] = -1 if outcome == 'no_space' else target
            native.call(0xC0C38, (side, slot))
            expected = (0x3D | side << 15, side | slot << 8, (1-side) | target << 8, 0)
            assert [args for pc, args in f.calls if pc == 0xCD700] == (
                [expected] if outcome == 'return' else [])
            assert [args[:3] for pc, args in f.calls if pc == 0xCA12C] == (
                [(side, slot, int(outcome == 'no_space'))] if outcome in ('no_space', 'retry_limit') else [])
            if outcome == 'return':
                assert 0xC0D80 in f.executed
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *expected))
                f.put(0x10D8D0, 1)
                native.call(CONSUMER, ())
                assert 0xD0898 in f.executed
                assert not {0xE0650, 0xE07A8}.intersection(f.executed)
                assert f.word(0x10D8D0) == 2 and not f.word(src)
                assert f.word(dst) & 0x3FC03FFF == f.descriptor(key) & 0x3FC03FFF
            cases += 1
    print(f'PASS 5G10.318: {cases} original return and fallback cases')


def run_return_scan_fragment(start=0xBD094):
    from unicorn import UC_HOOK_CODE

    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
    f.calls.clear()
    handle = f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(),
                          begin=0xBD1A4, end=0xBD1A4)
    try:
        f.u.emu_start(start, 0xBD144, count=2000)
    finally:
        f.u.hook_del(handle)
    return f.u.reg_read(f.UC_MIPS_REG_PC)


def check_return_scan():
    f.EXTRA_CODE_RANGES += ((0xBD094, 0xBD144), (0xBD1A4, 0xBD1A8))
    for turn_side in (0, 1):
        for blocked in (0, 1):
            native.setup()
            other = turn_side ^ 1
            f.put(0x111C60, turn_side)
            f.EXTRA_WRITE_RANGES += ((0x111CB0, 0x111CB4),)
            f.put(0x111CB0, 0)
            for side, slot, key in ((turn_side, 2, 258), (other, 3, 511)):
                field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                f.u.mem_write(field, f.struct.pack('<5I', f.descriptor(key), 0, 1, 0, 0))
            f.EXTRA_ENDPOINTS.update({
                0xC0DB4: blocked,
                0xE7A44: 0,
                0xE74F4: lambda uc, args: args[0] ^ 1,
                0xE2CCC: 4,
                0xDE4A0: 0,
            })
            assert run_return_scan_fragment() == 0xBD1A4
            assert [args[:2] for pc, args in f.calls if pc == 0xC0DB4] == [(turn_side, 2)]
            expected = (0x3D | turn_side << 15, turn_side | 2 << 8, other | 4 << 8, 0)
            assert [args for pc, args in f.calls if pc == 0xCD700] == ([] if blocked else [expected])
    print('PASS 5G10.488: four control return scan order and priority cases')


def check_effective_controller():
    f.EXTRA_CODE_RANGES += ((0xE74F4, 0xE7A44),)
    f.NATIVE_HELPERS.add(0xE74F4)
    f.EXTRA_ENDPOINTS[0xE7C30] = 0
    for side in (0, 1):
        for base_side in (0, 1):
            for inversion in (0, 1):
                for suppress in (0, 1):
                    native.setup()
                    field = f.BASE + side * 0xFAC + 0x30 + 2 * 20
                    f.put(field, f.descriptor(258 + base_side))
                    f.put(field + 16, inversion)
                    f.EXTRA_ENDPOINTS[0xE1184] = suppress
                    expected = base_side if suppress else base_side ^ inversion
                    actual = native.call(0xE74F4, (side, 2, 0))
                    assert actual == expected, (side, base_side, inversion, suppress, actual, f.calls)
                    assert (0xE75BC in f.executed) == (not suppress)
    print('PASS 5G10.489: sixteen native base-side and inversion contrasts')


def check_controller_records():
    f.EXTRA_ENDPOINTS.update({0xE1184: 0, 0xFC1C0: 0})
    pool = f.BASE + 0x276C
    cases = 0
    for side in (0, 1):
        for base_side in (0, 1):
            for value in (0, 1):
                for record_id, kind, expected in (
                    (4898, 1, value),
                    (6437, 1, value ^ 1),
                    (6231, 1, base_side),
                    (6092, 1, base_side ^ 1),
                    (4898, 2, base_side ^ 1),
                ):
                    native.setup()
                    field = f.BASE + side * 0xFAC + 0x30 + 2 * 20
                    f.put(field, f.descriptor(258 + base_side))
                    f.put(field + 8, 1)
                    f.put(field + 16, 1)
                    f.u.mem_write(field + 10, f.struct.pack('<H', 1))
                    f.u.mem_write(pool + 8, f.struct.pack('<HBBHH', record_id, kind, 0, value, 0))
                    assert native.call(0xE74F4, (side, 2, 0)) == expected
                    f.EXTRA_WRITE_RANGES += ((0x111CB0, 0x111CB4),)
                    f.put(0x111CB0, 0)
                    native.call(0xC0C38, (side, 2))
                    command = (0x3D | side << 15, side | 2 << 8, expected | 4 << 8, 0)
                    assert [args for pc, args in f.calls if pc == 0xCD700] == (
                        [command] if expected != side else [])
                    cases += 1
    print(f'PASS 5G10.490: {cases} native control-record override contrasts')


def check_linked_control_precedence():
    pool = f.BASE + 0x276C
    f.EXTRA_ENDPOINTS.update({0xE1184: 0, 0xFC1C0: 0})
    for side in (0, 1):
        for head_value in (0, 1):
            for tail_kind in (1, 2):
                native.setup()
                field = f.BASE + side * 0xFAC + 0x30 + 2 * 20
                f.put(field, f.descriptor(258))
                f.put(field + 8, 1)
                f.u.mem_write(field + 10, f.struct.pack('<H', 1))
                f.u.mem_write(pool + 8, f.struct.pack('<HBBHH', 4898, 1, 0, head_value, 2))
                f.u.mem_write(pool + 16, f.struct.pack('<HBBHH', 4898, tail_kind, 0, head_value ^ 1, 0))
                expected = head_value ^ int(tail_kind == 1)
                assert native.call(0xE74F4, (side, 2, 0)) == expected
                f.EXTRA_WRITE_RANGES += ((0x111CB0, 0x111CB4),)
                f.put(0x111CB0, 0)
                native.call(0xC0C38, (side, 2))
                packet = (0x3D | side << 15, side | 2 << 8, expected | 4 << 8, 0)
                assert [args for pc, args in f.calls if pc == 0xCD700] == (
                    [packet] if expected != side else [])
    print('PASS 5G10.491: eight linked override precedence and return cases')


def check_allocated_control_order():
    f.EXTRA_CODE_RANGES += ((0xD8AB0, 0xD8AE0), (0xD8D2C, 0xD8DEC))
    pool = f.BASE + 0x276C
    for side in (0, 1):
        for first_value in (0, 1):
            native.setup()
            field = f.BASE + side * 0xFAC + 0x30 + 2 * 20
            f.put(field, f.descriptor(258))
            f.EXTRA_WRITE_RANGES += ((field, field + 20), (pool, pool + 32))
            f.u.mem_write(pool, bytes(32))
            for index, value in enumerate((first_value, first_value ^ 1), start=1):
                f.u.reg_write(f.UC_MIPS_REG_T0, value)
                assert native.call(0xD8D2C, (side, 2, 1, 4898)) == index
                assert native.call(0xE74F4, (side, 2, 0)) == value
            assert f.u.mem_read(field + 10, 2) == b'\x01\x00'
            assert f.u.mem_read(pool + 14, 2) == b'\x02\x00'
    print('PASS 5G10.492: four native allocations append the later control override')


def check_control_unlink():
    native.enable(0xD8AE0)
    f.EXTRA_CODE_RANGES += ((0xD8AE0, 0xD8C38),)
    pool = f.BASE + 0x276C
    for side in (0, 1):
        for removed in (1, 2):
            native.setup()
            field = f.BASE + side * 0xFAC + 0x30 + 2 * 20
            f.put(field, f.descriptor(258))
            f.put(field + 8, 1)
            f.EXTRA_WRITE_RANGES += ((field, field + 20), (pool, pool + 32),
                                     (0x111CB0, 0x111CB4))
            f.put(0x111CB0, 0)
            f.u.mem_write(pool, bytes(32))
            f.ZERO_SIZES.add(8)
            for value in (0, 1):
                f.u.reg_write(f.UC_MIPS_REG_T0, value)
                assert native.call(0xD8D2C, (side, 2, 1, 4898)) == value + 1
            assert native.call(0xE74F4, (side, 2, 0)) == 1
            native.call(0xD8AE0, (removed,))
            assert f.u.mem_read(pool + 8 * removed, 8) == bytes(8)
            survivor = 3 - removed
            assert f.u.mem_read(field + 10, 2) == f.struct.pack('<H', survivor)
            assert f.u.mem_read(pool + 8 * survivor + 6, 2) == bytes(2)
            expected = survivor - 1
            assert native.call(0xE74F4, (side, 2, 0)) == expected
            native.call(0xC0C38, (side, 2))
            packet = (0x3D | side << 15, side | 2 << 8, expected | 4 << 8, 0)
            assert [args for pc, args in f.calls if pc == 0xCD700] == (
                [packet] if expected != side else [])
    print('PASS 5G10.493: original unlink restores the surviving control record')


def check_control_countdown():
    f.EXTRA_CODE_RANGES += ((0xD9404, 0xD95C8), (0xD5974, 0xD5A50), (0xD5B54, 0xD5C98), (0xCD8C4, 0xCDF90),
                            (0x2F334, 0x2F5A4),
                            (0x481E0, 0x4827C))
    native.enable(0xCD700, 0xC0DB4)
    f.EXTRA_CODE_RANGES += ((0xBD014, 0xBD094),)
    f.EXTRA_ENDPOINTS.update({0xEA504: 0, 0xC0528: 0, 0xC0628: 0})
    f.EXTRA_CODE_RANGES += ((0xC0DB4, 0xC14B4),)
    f.EXTRA_ENDPOINTS.update(dict.fromkeys((0xDA4FC, 0xE0C90, 0xDA638, 0xEB5A8), 0))
    native.PACKETS.clear()
    f.EXTRA_ENDPOINTS[0xF7468] = native.observe_packet
    pool = f.BASE + 0x276C
    assert f.word(0x10A21C + 3 * 4) == 0xCD92C
    assert f.word(0xCD92C) == 0x0C0356D5
    assert f.word(0x10AC80 + 5 * 4) == 0x2F334
    f.EXTRA_ENDPOINTS.update({0xDADC0: 0, 0xC14B4: 0, 0x48574: 0})

    def dispatch(side):
        assert f.word(0x111C60) == side and f.word(0x111C90) == 0
        f.put(0x111C8C, 5)
        assert native.call(0x481E0, ()) == 0 and 0x2F334 in f.executed
        assert native.PACKETS[-1] == f.struct.pack('<4H', 3 | (side << 15), 0, 0, 0)
        assert f.word(0x111C90) == 1 and f.word(0x111C8C) == 5
        assert f.word(0x10D8C8) == 1
        native.call(0xCE07C, ())
        assert 0xD5C7C in f.executed and f.word(0x10D8CC) == 0
        native.drain()
        assert native.call(0x481E0, ()) == 0
        assert 0x2F3A0 not in f.executed and 0x2F568 in f.executed
        assert native.PACKETS[-1] == f.struct.pack('<4H', 4 | (side << 15), 0, 0, 0)
        assert f.word(0x111C90) == 3 and f.word(0x10D8C8) == 1

    def turn_commit(side):
        native.call(0xCE07C, ())
        assert 0xD59C8 in f.executed
        native.call(0xCE07C, ())
        assert f.word(0x111C60) == (side ^ 1)
        assert f.word(0x111C8C) == f.word(0x111C90) == 0

    for side in (0, 1):
        for later_value in (0, 1):
            native.setup()
            native.PACKETS.clear()
            f.put(0x10D8CC, 0)
            f.put(0x10C088, 0)
            f.COPY_SIZES.add(8)
            field = f.BASE + side * 0xFAC + 0x30 + 2 * 20
            f.put(field, f.descriptor(258))
            f.put(field + 8, 1)
            f.COPY_SIZES.add(20)
            f.EXTRA_WRITE_RANGES += ((f.BASE, f.BASE + 2 * 0xFAC),
                                     (pool, pool + 512 * 8), (0x110444, 0x110448),
                                     (0x111C8C, 0x111C94), (0x111C60, 0x111C70),
                                     (0x111CB0, 0x111CB4), (0x110448, 0x11044C))
            f.u.mem_write(pool, bytes(512 * 8))
            f.ZERO_SIZES.add(8)
            f.u.reg_write(f.UC_MIPS_REG_T0, later_value ^ 1)
            assert native.call(0xD8D2C, (side, 2, 0x31, 4898)) == 1
            f.u.reg_write(f.UC_MIPS_REG_T0, later_value)
            assert native.call(0xD8D2C, (side, 2, 0x11, 4898)) == 2
            f.put(0x111C60, side)
            f.put(0x111C64, 0)
            f.put(0x111C68, 0)
            f.put(0x111C78, 0)
            f.put(0x111C90, 0)
            outgoing=f.BASE+side*0xFAC+0x11C
            incoming=f.BASE+(side^1)*0xFAC+0x11C
            f.put(outgoing,later_value<<24)
            f.put(incoming,(later_value^1)<<24)
            from unicorn import UC_HOOK_MEM_WRITE
            status_writes=[]
            def trace_status(uc, access, addr, size, value, data):
                if addr in (outgoing,incoming):
                    status_writes.append((uc.reg_read(f.UC_MIPS_REG_PC),addr,size,value))
            trace=f.u.hook_add(UC_HOOK_MEM_WRITE,trace_status)
            dispatch(side)
            f.u.hook_del(trace)
            assert sorted(status_writes)==sorted((0xD5BC0,addr,4,0) for addr in (outgoing,incoming))
            assert not (f.word(outgoing)|f.word(incoming))&(1<<24)
            assert f.u.mem_read(pool + 10, 1) == b'\x21'
            assert f.u.mem_read(pool + 18, 1) == b'\x01'
            assert native.call(0xE74F4, (side, 2, 0)) == later_value
            turn_commit(side)
            assert not (f.word(outgoing)|f.word(incoming))&(1<<24)
            dispatch(side ^ 1)
            assert f.u.mem_read(pool + 16, 8) == bytes(8)
            assert native.call(0xE74F4, (side, 2, 0)) == later_value ^ 1
            target_side = later_value ^ 1
            f.put(0x111CB0, 0)
            end = run_return_scan_fragment(0xBD014)
            turn_side = side ^ 1
            assert [args[:2] for pc, args in f.calls if pc == 0xC0528] == [
                (turn_side, 0), (side, 0)]
            assert end == (0xBD144 if target_side == side else 0xBD1A4)
            assert [args[:2] for pc, args in f.calls if pc == 0xDA4FC] == [(side, 2)]
            queued = f.word(0x10D8C8)
            if target_side == side:
                assert queued == 1 and f.word(field) == f.descriptor(258)
                continue
            assert queued == 2
            assert native.PACKETS[-1] == f.struct.pack(
                '<4H', 0x3D | side << 15, side | 2 << 8, target_side | 4 << 8, 0)
            # The second pump call starts the return after completing CMD 04.
            destination = f.BASE + target_side * 0xFAC + 0x30 + 4 * 20
            original = bytes(f.u.mem_read(field, 20))
            turn_commit(side ^ 1)
            assert 0xD0680 in f.executed and f.word(0x10D8D0) == 1
            assert f.word(0x10D8CC) == 1 and 0xD0898 not in f.executed
            assert f.u.mem_read(field, 20) == original
            assert f.u.mem_read(destination, 20) == bytes(20)
            native.call(0xCE07C, ())
            assert 0xD0898 in f.executed and f.word(0x10D8D0) == 2
            assert bytes(f.u.mem_read(field, 20)) == bytes(20)
            assert f.word(destination) & 0x3FC03FFF == f.descriptor(258) & 0x3FC03FFF
            committed = bytes(f.u.mem_read(destination, 20))
            native.call(0xCE07C, ())
            assert 0xD0898 not in f.executed and f.word(0x10D8D0) == 2
            assert f.u.mem_read(destination, 20) == committed
    print('PASS 5G10.531: CMD 0x03 clears the skip flag before turn commit on both sides')
    print('PASS 5G10.505: both per-side passes precede the expired control return')


def check_pre_scan_command():
    f.EXTRA_CODE_RANGES += ((0xC0528, 0xC0598), (0xEA4DC, 0xEA504), (0xD6D74, 0xD6E50), (0xEA5B0, 0xEA688), (0xD7C70, 0xD7E64))
    f.NATIVE_HELPERS.discard(0xCD700)
    native.enable(0xC0528, 0xEA4DC, 0xD7FD0, 0xD7C70)
    assert f.word(0x10A21C + 0x52 * 4) == 0xCDE1C
    assert f.word(0xCDE1C) == 0x0C035B5D
    for side in (0, 1):
        for current in (0, 1):
            for requested in (0, 1):
                for explicit in (0, 1):
                    native.setup()
                    status = f.BASE + side * 0xFAC + 0x11C
                    f.put(status, 0x10000 | current << 1)
                    f.EXTRA_ENDPOINTS[0xEA504] = requested
                    native.call(0xC0528, (side, explicit))
                    desired = explicit or requested
                    packet = (0x52 | side << 15, desired, 0, 0)
                    assert [args for pc, args in f.calls if pc == 0xCD700] == (
                        [packet] if desired != current else [])
                    assert (0xC0544 in f.executed) == (not explicit)
                    if desired == current:
                        assert f.word(status) == 0x10000 | current << 1
                        continue
                    f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *packet))
                    f.put(0x10D8D0, 0)
                    f.put(0x10D8CC, 1)
                    native.call(0xCD8C4, ())
                    committed = 0x10000 | (6 if desired else 0)
                    assert f.word(status) == committed and f.word(0x10D8D0) == 1
                    f.snapshot_queries[0xF75D0] = 1
                    native.call(0xCD8C4, ())
                    assert f.word(0x10D8CC) == 1 and f.word(status) == committed
                    f.snapshot_queries[0xF75D0] = 0
                    native.call(0xCD8C4, ())
                    assert f.word(0x10D8CC) == 0 and f.word(status) == committed
                    hand = f.BASE + side * 0xFAC + 0x120
                    f.put(f.BASE + side * 0xFAC + 12, 1)
                    f.put(hand, f.descriptor(258))
                    assert native.call(0xEA5B0, (side,)) == int(not desired)
                    assert (0xEA5D4 in f.executed) == bool(desired)
                    assert f.word(hand) == f.descriptor(258)
                    for viewer in (side, side ^ 1):
                        f.put(0x10C084, viewer)
                        assert native.call(0xD7C70, (side, 11, 0)) == int(
                            viewer == side or desired)
                        assert (0xD7DC0 in f.executed) == (viewer != side)
    print('PASS 5G10.509: CMD 0x52 controls opposing Hand visibility and gates shuffle')


def check_deck_graveyard_exchange():
    f.EXTRA_CODE_RANGES += ((0xD6A40, 0xD6AEC), (0xE9810, 0xE98CC), (0xDE650, 0xDE680))
    assert f.word(0x10A21C + 0x5B * 4) == 0xCDEAC
    assert (f.word(0xCDEAC), f.word(0xCDEB0)) == (0x0C035A90, 0)
    for initiator in (0, 1):
        for counts in ((1, 2), (2, 1), (1, 1)):
            native.setup()
            before = []
            for side in (0, 1):
                state = f.BASE + side * 0xFAC
                deck_count, gy_count = counts if not side else counts[::-1]
                deck = [f.descriptor(100+side*10+i) if i<deck_count else 0 for i in range(2)]
                gy = [f.descriptor(200+side*10+i) if i<gy_count else 0 for i in range(2)]
                f.put(state + 16, deck_count)
                f.put(state + 20, gy_count)
                for i in range(2):
                    f.put(state + 0x3A0+i*4,deck[i])
                    f.put(state + 0x710+i*4,gy[i])
                before.append((deck_count,gy_count,deck,gy))
            f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x5B | initiator<<15,0,0,0))
            f.put(0x10D8D0,0)
            f.put(0x10D8CC,1)
            native.call(0xCD8C4,())
            assert f.word(0x10D8D0)==1
            assert 0xE98A4 in f.executed
            for side,(deck_count,gy_count,deck,gy) in enumerate(before):
                state=f.BASE+side*0xFAC
                assert (f.word(state+16),f.word(state+20))==(gy_count,deck_count)
                assert [f.word(state+0x3A0+i*4) for i in range(2)]==gy
                assert [f.word(state+0x710+i*4) for i in range(2)]==deck
    print('PASS 5G10.516: CMD 0x5B exchanges both Deck/Graveyard arrays before phase 1')


if __name__ == '__main__':
    run()
    run_return()
    check_relation_transfer()
    check_return_scan()
    check_effective_controller()
    check_controller_records()
    check_linked_control_precedence()
    check_allocated_control_order()
    check_control_unlink()
    check_control_countdown()
    check_pre_scan_command()
    check_deck_graveyard_exchange()
