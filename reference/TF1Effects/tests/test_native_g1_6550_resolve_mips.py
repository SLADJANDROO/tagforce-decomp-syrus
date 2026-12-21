#!/usr/bin/env python3
"""Twenty checks of the original 6550 callback through native request enqueue."""
import native_g1_command29_cases as command

s, a, f = command.s, command.a, command.f
CONTEXT = s.CTX
PHASE = 0x10CF88
TOTAL = 0x10CF8C


def setup(owner, phase, count=0):
    s.init()
    a.actor(owner, key=511)
    f.put(PHASE, phase)
    f.put(TOTAL, 77)
    f.u.mem_write(CONTEXT, f.struct.pack('<HBBHBB', 6550, owner | (2 << 1), 0x12,
                                        511 << 6, count, count) + b'\0' * 16)


def run():
    f.EXTRA_CODE_RANGES += ((0xF15D0, 0xF17B0), (0xA3118, 0xA3174),
                            (0xC40F4, 0xC4140), (0xC14B4, 0xC14E4))
    f.EXTRA_ENDPOINTS.update({0xC08C4: 0, 0xC0A10: 0, 0xC14B4: 0})
    a.enable(0xC40F4, 0xC14B4, 0xCD700, 0xA3118, 0xD761C)
    assert f.word(0x10A21C + 0x33 * 4) == 0xCDC2C
    assert f.word(0xCDC2C) == 0x0C034DC4
    checks = 0
    for owner in (0, 1):
        for phase in (0, 129):
            setup(owner, phase)
            assert a.call(0x49744, (CONTEXT, 0)) == 0
            assert 0xF15D0 in f.executed and f.word(TOTAL) == 77
            assert f.word(0x10D8C8) == 0
            checks += 1
        setup(owner, 128, 1)
        f.snapshot_queries[0xD8914] = 0
        assert a.call(0x49744, (CONTEXT, 0)) == 0
        assert f.word(TOTAL) == 77 and f.word(0x10D8C8) == 0
        checks += 1
        setup(owner, 128)
        f.snapshot_queries[0xD8914] = 1
        assert a.call(0x49744, (CONTEXT, 0)) == 127
        assert f.word(TOTAL) == 0 and f.word(0x10D8C8) == 0
        checks += 1
        for target_owner, zone, key in ((owner, 14, 258), (1-owner, 14, 511),
                                        (1-owner, 11, 258)):
            setup(owner, 128, 1)
            f.snapshot_queries[0xD8914] = 1
            f.snapshot_queries[0xDEA14] = target_owner | (zone << 8)
            f.u.mem_write(CONTEXT+8, f.struct.pack('<H', target_owner | (14 << 1) | (key << 5)))
            f.put(f.BASE + target_owner * 0xFAC + 0x710, f.descriptor(key))
            assert a.call(0x49744, (CONTEXT, 0)) == 127
            assert f.word(TOTAL) == int(zone == 14)
            assert f.word(0x10D8C8) == int(zone == 14)
            if zone == 14:
                assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == (
                    0x33 | ((key & 1) << 15), 14, owner ^ (key & 1), key), bytes(f.u.mem_read(0x10D0C8, 8)).hex()
            checks += 1
        for identity, active, expected in ((511, 1, True), (258, 1, False),
                                            (511, 0, False)):
            setup(owner, 127)
            a.actor(owner, key=identity, active=active)
            f.put(TOTAL, 3)
            assert a.call(0x49744, (CONTEXT, 0)) == 0
            assert f.word(0x10D8C8) == int(expected)
            if expected:
                packet = f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8))
                assert packet == (0x36 | (owner << 15), 0x302, 6550, 900)
            checks += 1
    assert checks == 20
    print('PASS 5G10.196: 20 native 6550 resolution checkpoints')


def consumer_prefix():
    f.EXTRA_CODE_RANGES += ((0xD3710, 0xD3904), (0xD3D50, 0xD3D80))
    a.enable(0xDEFA0, 0xE91C0, 0xD761C, 0xDE650, 0xDE644)
    for owner in (0, 1):
        base, values = command.init(owner, 14, 2)
        key = command.key(values[0])
        f.snapshot_queries[0xDEA14] = owner | (14 << 8) | (1 << 16)
        f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x33 | (owner << 15), 14, 0, key))
        f.put(0x10D8CC, 1)
        a.call(0xCD8C4, ())
        assert 0xD3710 in f.executed and f.word(0x10D8D0) == 1
        assert [f.word(base + 0x710 + 4*i) for i in range(2)] == values[::-1]
        f.snapshot_queries[0xF75D0] = 1
        a.call(0xCD8C4, ())
        assert f.word(0x10D8D0) == 1
        f.snapshot_queries[0xF75D0] = 0
        a.call(0xCD8C4, ())
        assert f.word(0x10D8D0) == 2 and f.word(base + 0x14) == 2
        assert [args for pc, args in f.calls if pc == 0xF7588] == [(0x1F, owner, 0x10E, key)]
    print('PASS command 0x33: original dispatch, GY reorder and phase-1 wait for both owners')


if __name__ == '__main__':
    run()
    consumer_prefix()
