#!/usr/bin/env python3
"""Replay Arena's native G1 resolve through the ordinary LP payment commit."""
import native_after_move_cases as native

f = native.f
CONTEXT = 0x10C9E0
STRIDE = 0xFAC
QUEUE_COUNT = 0x10D8C8
QUEUE_PACKET = 0x10D0C8
COMMAND_STAGE = 0x10D8D0


def main():
    # Gain and loss use different tail-call arguments at the shared consumer.
    assert tuple(f.word(addr) for addr in (0xCD500, 0xCD504, 0xCD508, 0xCD50C)) == (
        0x080333BD, 0x24040001, 0x080333BD, 0x00002021)
    assert (f.word(0xCD3E8), f.word(0xCD414)) == (0xAC620000, 0xAC620000)
    native.enable(0xCD700)
    f.EXTRA_CODE_RANGES += ((0x5C820, 0x5C8D8), (0xBD2E8, 0xBD338), (0xCCEF4, 0xCD510))
    f.EXTRA_ENDPOINTS.update(dict.fromkeys((0x48640, 0x48688, 0x48508, 0x48574, 0xFC168, 0xD8D2C), 0))
    f.EXTRA_ENDPOINTS.update({0x5B564: 100, 0x5C4D8: 1})
    assert f.word(0x1056CC + 16) == 0x5C820
    assert f.word(0x10A21C + 4 * 0x25) == 0xCDB4C
    cases = 0
    for side in (0, 1):
        for other in (0, 1):
            for amount, balance, resolved in ((100, 100, 1), (100, 101, 0),
                                               (0, 101, 1), (100, 101, 1)):
                native.setup()
                recipient = side ^ other
                lp = f.BASE + recipient * STRIDE
                f.put(lp, balance)
                f.u.mem_write(CONTEXT, f.struct.pack('<HBB', 5182, side, other << 6))
                f.snapshot_queries[0x5B564] = amount
                f.snapshot_queries[0x5C4D8] = resolved
                assert native.call(0x5C820, (CONTEXT, 0)) == (
                    0xFFFFFFFF if balance <= amount else resolved
                )
                assert f.word(lp) == balance
                if balance <= amount or not resolved or not amount:
                    assert f.word(QUEUE_COUNT) == 0
                else:
                    assert f.word(QUEUE_COUNT) == 1
                    assert f.struct.unpack('<4H', f.u.mem_read(QUEUE_PACKET, 8)) == (
                        0x25 | recipient << 15, amount, 2, 0
                    )
                    for _ in range(24):
                        if f.word(COMMAND_STAGE) == 4:
                            break
                        native.call(0xCE07C, ())
                        assert f.word(lp) == balance
                    assert f.word(COMMAND_STAGE) == 4
                    f.snapshot_queries[0xF75D0] = 1
                    native.call(0xCE07C, ())
                    assert f.word(lp) == balance and f.word(COMMAND_STAGE) == 4
                    f.snapshot_queries[0xF75D0] = 0
                    native.call(0xCE07C, ())
                    assert 0xCD3E8 in f.executed
                    assert f.word(lp) == balance - amount
                    native.drain()
                    assert f.word(lp) == balance - amount
                assert f.word(f.BASE + (recipient ^ 1) * STRIDE) == 8000
                cases += 1
    print(f'PASS Arena LP mode-2 producer, FIFO and commit: {cases} contrasts')


if __name__ == '__main__':
    main()
