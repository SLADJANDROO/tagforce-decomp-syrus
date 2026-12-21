#!/usr/bin/env python3
"""Native reveal wrapper and event code, separate from manual Flip Summon."""
from test_native_attack_group0_matcher_mips import f, native

SOURCE = 0x201400


def run():
    f.EXTRA_CODE_RANGES += ((0xC2038, 0xC23E0), (0xA9E94, 0xAA018),
                            (0xD11FC, 0xD1568))
    f.EXTRA_ENDPOINTS.update({0xFC1C0: 1, 0xE7E74: 0, 0xD8044: 0, 0xD9730: 0})
    cases = 0
    for side in (0, 1):
        for source_side in (0, 1):
            for slot, key in ((0, 258), (4, 511), (5, 137)):
                for old_face in (0, 1):
                    for mode in (0, 1):
                        native.setup()
                        f.kind = 22
                        f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                        f.u.mem_write(0x10CFA8, bytes(0xC4))
                        f.u.mem_write(SOURCE, f.struct.pack('<HH', 5431, source_side))
                        native.q.field(side, slot, 6092, active=old_face)
                        field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                        f.put(field, f.descriptor(key))
                        f.EXTRA_WRITE_RANGES += ((field + 8, field + 10),)
                        native.call(0xC2038, (SOURCE, side, slot, mode))
                        assert [args for pc, args in f.calls if pc == 0xE7E74] == [
                            (side, slot, side ^ source_side, 5431)]
                        command = [args for pc, args in f.calls if pc == 0xCD700]
                        assert command == [(0x35 | side << 15, slot, 1 - old_face, 0)]
                        assert f.word(0x10CFB0) == int(slot < 5)
                        self_requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
                        if slot < 5:
                            assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([9 if old_face else 12])
                            payload = f.word(0x10CFD8)
                            assert payload & 511 == key
                            assert (payload >> 9) & 1 == side
                            assert (payload >> 10) & 15 == slot
                            assert (payload >> 15) & 1 == 1 - old_face
                            assert self_requests == (
                                [(0x18200000 | side << 31 | slot << 16 | 6092, key, payload)]
                                if not old_face and mode else [])
                        else:
                            assert not self_requests
                            # Replay the exact packet captured at CD700.
                            f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *command[0]))
                            f.put(0x10D8D0, 2)
                            f.put(0x10D8CC, 1)
                            native.call(0xD11FC, ())
                            assert f.struct.unpack('<H', f.u.mem_read(field + 8, 2)) == (1 - old_face,)
                            assert 0xD1454 in f.executed and 0xD14C8 not in f.executed
                        cases += 1
    print(f'PASS 5G10.238: {cases} original reveal notification scenarios')


if __name__ == '__main__':
    run()
