#!/usr/bin/env python3
"""Replay CMD 0x3C and verify the channel-0 and channel-1 counter commits."""
from native_after_move_cases import f, setup, call, enable, q


def run():
    f.EXTRA_CODE_RANGES += ((0xD1914, 0xD1BB8),)
    f.EXTRA_ENDPOINTS.update({0xDF3F0: 6092, 0xFC1F8: 5, 0x48688: 0})
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for channel, count, delta, card, expected in (
                (0, 2, 1, 6092, 3),
                (0, 4, 9, 6092, 5),
                (0, 3, -9, 6092, 0),
                (0, 5, 1, 6092, 5),
                (0, 2, 1, 0, 2),
                (1, 4, 9, 6092, 13),
                (1, 2, -3, 6092, 0),
            ):
                setup()
                counter = f.BASE + side * 0xFAC + 0x3C + 20 * slot
                f.put(counter, count)
                f.put(0x10C084, side)
                f.put(0x10D8D0, 0)
                f.put(0x10D8CC, 1)
                f.snapshot_queries[0xDF3F0] = card
                f.u.mem_write(0x10D0C0, f.struct.pack(
                    '<4H', 0x3C | side << 15, slot, delta & 0xFFFF, channel))
                call(0xCD8C4, ())
                assert f.word(counter) == expected
                assert f.word(0x10D8D0) == 1
                assert (0xD19FC in f.executed) == (channel == 0 and bool(card))
                assert (0xD1A74 in f.executed) == (channel == 1)
                f.snapshot_queries[0xF75D0] = 1
                call(0xCD8C4, ())
                assert f.word(counter) == expected and f.word(0x10D8CC) == 1
                f.snapshot_queries[0xF75D0] = 0
                call(0xCD8C4, ())
                assert f.word(counter) == expected and f.word(0x10D8CC) == 0
                cases += 1
    print(f'PASS native CMD 0x3C counter commit: {cases} cases')


def check_record_channels():
    f.EXTRA_CODE_RANGES += ((0xD1914, 0xD1BB8), (0xD8AB0, 0xD8C38),
                            (0xD8D2C, 0xD8DEC), (0xD8F5C, 0xD8FE4),
                            (0xDAC5C, 0xDACB4), (0xDAD48, 0xDAD84))
    f.EXTRA_ENDPOINTS[0xDF3F0] = 6092
    enable(0xD8AE0)
    pool = f.BASE + 0x276C
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for channel in (2, 513, 6800):
                setup()
                f.ZERO_SIZES.add(8)
                f.u.mem_write(pool, bytes(32))
                head = f.BASE + side * 0xFAC + 0x3A + 20 * slot

                def apply(delta):
                    f.put(0x10D8D0, 0)
                    f.put(0x10D8CC, 1)
                    f.u.mem_write(0x10D0C0, f.struct.pack(
                        '<4H', 0x3C | side << 15, slot, delta & 0xFFFF, channel))
                    call(0xCD8C4, ())
                    assert f.word(0x10D8D0) == 1

                apply(2)
                assert {0xD1A94, 0xD8D2C, 0xD8AB0} <= f.executed
                assert f.word(head) & 0xFFFF == 1
                assert bytes(f.u.mem_read(pool + 8, 8)) == f.struct.pack('<HBBHH', channel, 3, 0, 0, 2)
                assert bytes(f.u.mem_read(pool + 16, 8)) == f.struct.pack('<HBBHH', channel, 3, 0, 0, 0)
                assert call(0xDAD48, (side, slot, channel, 3)) == 2
                apply(-8)
                assert {0xD1ABC, 0xD1B10, 0xD8AE0} <= f.executed
                assert f.word(head) & 0xFFFF == 0
                assert bytes(f.u.mem_read(pool + 8, 16)) == bytes(16)
                apply(-1)
                assert 0xD1B10 not in f.executed

                # Remover matches the channel in a record of any type below 6.
                # A non-type-3 record in front is removed first.
                q.record(1, channel, 1, following=2)
                q.record(2, channel, 3)
                f.u.mem_write(head, f.struct.pack('<H', 1))
                apply(-1)
                assert f.word(head) & 0xFFFF == 2
                assert bytes(f.u.mem_read(pool + 8, 8)) == bytes(8)
                assert call(0xDAD48, (side, slot, channel, 3)) == 1
                cases += 1
    print(f'PASS native CMD 0x3C record channels: {cases} add/remove and mixed-tag contrasts')


def check_generic_counter_request():
    f.EXTRA_CODE_RANGES += ((0xC5280, 0xC52F8),)
    f.EXTRA_ENDPOINTS.update({0xDAD10: 0, 0xCD700: 0})
    for side in (0, 1):
        for channel in (1, 513):
            for delta in (-2, 3):
                setup()
                f.calls.clear()
                for reg, value in zip(
                    (f.UC_MIPS_REG_A0, f.UC_MIPS_REG_A1, f.UC_MIPS_REG_A2, f.UC_MIPS_REG_A3),
                    (side, 4, delta, channel),
                ):
                    f.u.reg_write(reg, value)
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.emu_start(0xC5280, 0xC52E4, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xC52E4
                assert [args for pc, args in f.calls if pc == 0xCD700] == [
                    (0x3C | (side << 15), 4, delta & 0xFFFF, channel)]
    del f.EXTRA_ENDPOINTS[0xCD700]
    del f.EXTRA_ENDPOINTS[0xDAD10]
    print('PASS eight native CMD 0x3C request packets with signed delta and full channel')


def check_native_channel_6800_scan():
    f.EXTRA_CODE_RANGES += ((0xF5FD8, 0xF6064), (0xC5280, 0xC5410))
    f.EXTRA_ENDPOINTS.update({0xDAD10: 0, 0xCD700: 0})
    for selected in (None, (0, 4), (1, 0)):
        setup()
        f.calls.clear()
        f.EXTRA_ENDPOINTS[0x48F78] = lambda uc, args: int(args[1:3] == selected)
        call(0xF5FD8, (0,))
        expected = [] if selected is None else [
            (0x3C | (selected[0] << 15), selected[1], 2, 6800)]
        assert [args for pc, args in f.calls if pc == 0xCD700] == expected
    for endpoint in (0x48F78, 0xDAD10, 0xCD700):
        del f.EXTRA_ENDPOINTS[endpoint]
    print('PASS native channel 6800 scan emits +2 on each eligible monster')


if __name__ == '__main__':
    check_generic_counter_request()
    check_native_channel_6800_scan()
    run()
    check_record_channels()
