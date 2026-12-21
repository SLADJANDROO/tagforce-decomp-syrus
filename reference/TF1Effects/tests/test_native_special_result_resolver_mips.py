#!/usr/bin/env python3
"""Replay the three-slot raw 0x08 publisher in the native effect resolver."""
from test_native_attack_group0_matcher_mips import f, native


def run_special_result_key_contrast():
    f.EXTRA_CODE_RANGES += ((0x83430, 0x83498), (0x83788, 0x83960),
                            (0x83984, 0x839A0), (0xA9E94, 0xAA018))
    f.EXTRA_ENDPOINTS.update({0xC08C4: 0, 0xC0A10: 0, 0xC05F8: 0})
    context = 0x201400
    for side in (0, 1):
        for slots in ((0, 2, 4), (4, 2, 0)):
            for matching in (False, True):
                native.setup()
                assert f.word(0x101934) == 4962 and f.word(0x101938) == 0x83430
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x10CF88, 0x10CF8C))
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                f.u.mem_write(context, f.struct.pack('<HBB4x3H2xH',
                    4962, side, 0, *slots, 258 + side if matching else 256 + side))
                fields = []
                for i, slot in enumerate(slots):
                    field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                    key = 258 + side + i * 2
                    f.put(field, f.descriptor(key))
                    f.put(field + 8, 0)
                    fields.append((field, key, slot))
                f.put(0x10CF88, 120)
                f.put(0x10CFA8, 1)
                f.put(0x10CF90, 0)
                native.call(0x83430, (context,))
                expected = fields[1:] if matching else fields
                assert f.word(0x10CFB0) == len(expected)
                assert f.u.mem_read(0x10CFB8, len(expected)) == b'\x08' * len(expected)
                for i, (_, key, slot) in enumerate(expected):
                    assert f.word(0x10CFD8 + 4 * i) & 0x3FFF == key | side << 9 | slot << 10
                for field, key, _ in fields:
                    assert f.word(field) == f.descriptor(key)
    print('PASS 5G10.725: eight raw 0x08 resolver replays, current-field identity and order')


if __name__ == "__main__":
    run_special_result_key_contrast()
