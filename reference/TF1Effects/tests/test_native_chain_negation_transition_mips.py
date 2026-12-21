#!/usr/bin/env python3
"""Original negation transition and separate field-destruction dispatch."""
from test_native_attack_group0_matcher_mips import f, native

CURRENT = 0x10CCE0
PREVIOUS = CURRENT + 24


def run():
    f.EXTRA_CODE_RANGES += ((0x79DC8, 0x79EA0),)
    f.EXTRA_ENDPOINTS.update({0xC4790: 0, 0xCA2A8: 0})
    cases = 0
    for side in (0, 1):
        for slot in (0, 4, 10, 11, 14):
            for key in (258, 511):
                native.setup()
                current = f.struct.pack('<HH20x', 6484, 1 - side)
                previous = f.struct.pack('<3H18x', 6092, side | slot << 1, key << 6)
                f.u.mem_write(CURRENT, current + previous)
                assert native.call(0x79DC8, (CURRENT, PREVIOUS)) == 0
                assert bytes(f.u.mem_read(CURRENT, 24)) == current
                updated = bytearray(previous)
                updated[4] |= 0x0E
                assert bytes(f.u.mem_read(PREVIOUS, 24)) == updated
                assert [args[:3] for pc, args in f.calls if pc == 0xC4790] == [
                    (side, slot, key)]
                assert [args[:3] for pc, args in f.calls if pc == 0xCA2A8] == (
                    [(CURRENT, side, slot)] if slot < 11 else [])
                assert f.word(0x10CFB0) == 0
                cases += 1

    native.setup()
    assert native.call(0x79DC8, (CURRENT, 0)) == 0
    assert not f.calls
    print(f'PASS 5G10.245: {cases} original chain negation cases and null negative')


def run_ordinal_response():
    f.EXTRA_CODE_RANGES += ((0x98890, 0x988B4), (0x9C394, 0x9C574),
                            (0x60E58, 0x60F04))
    f.EXTRA_ENDPOINTS.update({0xDEA14: 0x1000, 0xCABF8: 0})
    for ordinal in range(15):
        for side in (0, 1):
            native.setup()
            depth = ordinal + 2
            entries = [f.struct.pack('<3H18x', 6092, side | 4, (258 + i) << 6)
                       for i in range(depth - 1)]
            entries.append(f.struct.pack('<3H14xI', 6001, (side ^ 1) | 6,
                                         511 << 6, ordinal))
            f.u.mem_write(CURRENT, b''.join(entries))
            top = CURRENT + 24 * (depth - 1)
            assert native.call(0x60E58, (top,)) == 1
            assert f.word(top + 20) == ordinal
            assert [args[0] for pc, args in f.calls if pc == 0xDEA14] == [511]
            assert native.call(0x98890, (top, top - 24)) == 0
            target = bytearray(entries[0])
            target[4] |= 0x0E
            assert bytes(f.u.mem_read(CURRENT, 24)) == target
            assert bytes(f.u.mem_read(CURRENT + 24, 24 * ordinal)) == b''.join(entries[1:-1])
            assert f.word(top + 20) == 0xFFFFFFFF
            assert [args[:3] for pc, args in f.calls if pc == 0xC4790] == [(side, 2, 258)]
    print('PASS 5G10.357: 30 native prepare/resolve cases for ordinals 0–14')


def run_live_response_preparation():
    native.enable(0xDEA14)
    f.EXTRA_CODE_RANGES += ((0xCA0C0, 0xCA0CC), (0xCA170, 0xCA1AC))
    f.EXTRA_ENDPOINTS.update({0xCA7A4: 0, 0xC9D80: 0})
    for owner in (0, 1):
        for slot in (0, 4):
            for key in (258 + owner, 510 + owner):
                for included in (False, True):
                    mask = 1 << (16 * (owner ^ 1) + 2)
                    f.EXTRA_ENDPOINTS[0xC9D80] = mask if included else 1 << (16 * (owner ^ 1) + 3)
                    native.setup()
                    native.q.field(owner, slot, 6001)
                    field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
                    f.put(field, (f.descriptor(key) & ~8191) | 6001)
                    victim_side = owner ^ 1
                    victim_key = 360 + victim_side
                    native.q.field(victim_side, 2, 6092)
                    victim_field = f.BASE + victim_side * 0xFAC + 0x30 + 40
                    f.put(victim_field, f.descriptor(victim_key))
                    victim = f.struct.pack('<3H18x', 6092, victim_side | (2 << 1), victim_key << 6)
                    neighbor = f.struct.pack('<3H18x', 6092, victim_side | (3 << 1), (victim_key + 4) << 6)
                    response = CURRENT + 48
                    entry = f.struct.pack('<3H14xI', 6001, owner | (slot << 1) | (1 << 12),
                                          key << 6, 1)
                    f.u.mem_write(CURRENT, victim + neighbor + entry)
                    assert native.call(0x60E58, (response,)) == 1
                    assert 0xDEA14 in f.executed
                    assert [args[:2] for pc, args in f.calls if pc == 0xCA7A4] == [(owner, slot)]
                    assert bytes(f.u.mem_read(response, 24)) == entry
                    assert native.call(0x98890, (response, response - 24)) == 0
                    assert [args[:3] for pc, args in f.calls if pc == 0xC4790] == [
                        (victim_side, 2, victim_key)]
                    assert [args for pc, args in f.calls if pc == 0xC9D80] == [
                        (response, mask, 14, 2)]
                    assert f.word(CURRENT + 4) == (victim_key << 6) | 14
                    assert bytes(f.u.mem_read(CURRENT + 24, 24)) == neighbor
    print('PASS 5G10.359: 16 live-field negation cases with native slot-mask filter')


if __name__ == '__main__':
    run()
    run_ordinal_response()
    run_live_response_preparation()
