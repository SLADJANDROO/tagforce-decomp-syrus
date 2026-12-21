#!/usr/bin/env python3
"""Original position command, event code and selected native self triggers."""
from unicorn.mips_const import UC_MIPS_REG_S1, UC_MIPS_REG_S4, UC_MIPS_REG_T0, UC_MIPS_REG_T1
from test_native_attack_group0_matcher_mips import f, native


def run():
    f.EXTRA_CODE_RANGES += ((0xC256C, 0xC2A10), (0xA9E94, 0xAA018), (0xD1048, 0xD1064))
    f.EXTRA_ENDPOINTS[0xC16C8] = 0
    cases = 0
    for side in (0, 1):
        for slot, key in ((0, 258), (4, 511)):
            for card in (4101, 4126, 6248, 6092):
                for position in (0, 1):
                    for old_face, face_xor in ((0, 0), (0, 1), (1, 0), (1, 1)):
                        native.setup()
                        f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                        f.u.mem_write(0x10CFA8, bytes(0xC4))
                        native.q.field(side, slot, card, active=old_face)
                        field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                        f.put(field, (f.descriptor(key) & ~0x1FFF) | card)
                        f.u.mem_write(field + 6, f.struct.pack('<H', position))
                        f.EXTRA_WRITE_RANGES += ((field + 6, field + 10),)
                        f.u.reg_write(UC_MIPS_REG_T0, 1)
                        f.u.reg_write(UC_MIPS_REG_T1, 0)
                        assert native.call(0xC256C, (side, slot, face_xor, 0)) == 1
                        assert [args for pc, args in f.calls if pc == 0xCD700] == [
                            (0x34 | side << 15, slot, face_xor, 0)]
                        code = 9 if old_face and face_xor else 11
                        assert f.word(0x10CFB0) == 1
                        assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([code])
                        payload = f.word(0x10CFD8)
                        assert payload & 511 == key
                        assert (payload >> 9) & 1 == side
                        assert (payload >> 10) & 15 == slot
                        assert (payload >> 15) & 1 == (old_face ^ face_xor)
                        self_trigger = (old_face != face_xor) and (
                            card == 4101 if position else card in (4126, 6248))
                        if self_trigger:
                            assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == [
                                (0x16200000 | side << 31 | slot << 16 | card, key, payload)]
                        else:
                            assert not any(pc == 0x49E40 for pc, _ in f.calls)
                        assert f.struct.unpack('<2H', f.u.mem_read(field + 6, 4)) == (
                            position, old_face)
                        f.u.reg_write(UC_MIPS_REG_S1, field)
                        f.u.reg_write(UC_MIPS_REG_S4, face_xor)
                        f.u.emu_start(0xD1048, 0xD1064, count=40)
                        assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0xD1060, 0xD1064)
                        assert f.struct.unpack('<2H', f.u.mem_read(field + 6, 4)) == (
                            1 - position, old_face ^ face_xor)
                        cases += 1
    print(f'PASS 5G10.237: {cases} original position notification cases')


def check_consumer():
    f.EXTRA_CODE_RANGES += ((0xD0E88, 0xD11FC),)
    f.EXTRA_ENDPOINTS.update({0xD9730: 0, 0x48688: 0, 0xD8044: 0})
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for old in (0, 1):
                for busy in (0, 1):
                    for old_face, face_xor in ((1, 0), (1, 1), (0, 1)):
                        native.setup()
                        native.q.field(side, slot, 6092, active=old_face)
                        field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                        f.u.mem_write(field + 6, f.struct.pack('<2H', old, old_face))
                        f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x34 | side << 15, slot, face_xor, 0))
                        f.put(0x10D8D0, 2)
                        f.put(0x10D8CC, 1)
                        f.EXTRA_WRITE_RANGES += ((field + 6, field + 10),)
                        f.snapshot_queries[0xF75D0] = busy
                        native.call(0xD0E88, ())
                        assert f.struct.unpack('<2H', f.u.mem_read(field+6, 4)) == (
                            (old, old_face) if busy else (1-old, old_face ^ face_xor))
                        updates = [args for pc, args in f.calls if pc == 0xD8044]
                        assert updates == ([(side, slot, 19, old_face ^ face_xor)]
                                           if face_xor and not busy else [])
                        assert f.word(0x10D8CC)==busy
                        cases += 1
    print(f'PASS 5G10.268: {cases} native position commit and busy cases')


def check_spell_trap_boundary():
    cases = 0
    for side in (0, 1):
        for slot in (5, 10):
            for old_face in (0, 1):
                native.setup()
                native.q.field(side, slot, 6092, active=old_face)
                field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                f.put(field, (f.descriptor(258) & ~0x1FFF) | 6092)
                f.u.mem_write(field + 6, f.struct.pack('<2H', 0, old_face))
                f.u.reg_write(UC_MIPS_REG_T0, 1)
                f.u.reg_write(UC_MIPS_REG_T1, 0)
                assert native.call(0xC256C, (side, slot, 1, 0)) == 0
                assert {0xC25B8, 0xC25C4} <= f.executed
                assert not any(pc in (0xCD700, 0xA9E94, 0x49E40) for pc, _ in f.calls)
                # The consumer accepts a fabricated packet at phase 2.
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x34 | side << 15, slot, 1, 0))
                f.put(0x10D8D0, 2)
                f.put(0x10D8CC, 1)
                f.EXTRA_WRITE_RANGES += ((field + 6, field + 10),)
                native.call(0xD0E88, ())
                assert f.struct.unpack('<2H', f.u.mem_read(field + 6, 4)) == (1, 1-old_face)
                cases += 1
    print(f'PASS native CMD 0x34 producer rejects spell/trap: {cases} producer/consumer contrasts')


def check_defense_relation_cleanup():
    f.EXTRA_CODE_RANGES += ((0xD8ED4, 0xD8F5C), (0xD8AE0, 0xD8C38))
    native.enable(0xD8ED4, 0xD8AE0)
    cases = 0
    for side in (0, 1):
        for card in (5955, 6092):
            for old_position in (0, 1):
                native.setup()
                f.ZERO_SIZES.add(8)
                slot, target_slot = 4, 0
                source = f.BASE + side * 0xFAC + 0x30 + slot*20
                target = f.BASE + (side^1) * 0xFAC + 0x30 + target_slot*20
                pool = f.BASE + 0x276C
                key = side | slot<<8
                f.put(source, card)
                f.put(target, 6092)
                f.u.mem_write(source+6, f.struct.pack('<2H', old_position, 1))
                f.u.mem_write(target+10, f.struct.pack('<H', 1))
                f.u.mem_write(pool+8, f.struct.pack('<HBBHH', key, 10, 0, 0, 2))
                f.u.mem_write(pool+16, f.struct.pack('<HBBHH', key, 11, 0, 0, 3))
                f.u.mem_write(pool+24, f.struct.pack('<HBBHH', key, 1, 0, 0, 0))
                f.EXTRA_WRITE_RANGES += ((source, source+20), (target,target+20), (pool,pool+32))
                f.snapshot_queries[0xDF3F0] = card
                f.put(0x10D8D0, 2)
                f.put(0x10D8CC, 1)
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x34 | side<<15, slot, 0, 0))
                native.call(0xD0E88, ())
                removed = card==5955 and old_position==0
                assert (0xD111C in f.executed)==removed
                assert f.struct.unpack('<H', f.u.mem_read(target+10, 2)) == (3 if removed else 1,)
                assert f.u.mem_read(pool+24,8)==f.struct.pack('<HBBHH', key, 1, 0, 0, 0)
                cases += 1
    print(f'PASS native CMD 0x34 defense relation cleanup: {cases} cases')


if __name__ == '__main__':
    run()
    check_consumer()
    check_spell_trap_boundary()
    check_defense_relation_cleanup()
