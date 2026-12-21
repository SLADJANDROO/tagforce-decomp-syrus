#!/usr/bin/env python3
"""Original Sakuretsu candidate, operand preparation and resolve callbacks."""
import native_after_move_cases as native

f = native.f
CONTEXT = 0x201400


def setup(owner):
    native.setup()
    f.u.mem_write(CONTEXT, f.struct.pack('<HHIIIII', 5799, owner | (0x12 << 6),
                                        0, 0, 0, 0, 258))


def run():
    f.EXTRA_CODE_RANGES += ((0x571A0, 0x572B4), (0xA4988, 0xA49B4),
                            (0x7835C, 0x7837C), (0x780D8, 0x78168))
    f.EXTRA_ENDPOINTS.update({0xE80AC: 1, 0xE7FD8: 0, 0xA2EAC: 0,
                              0xA3174: 0, 0x48F78: 1, 0xCA1AC: 1})
    candidate_cases = resolve_cases = 0
    for owner in (0, 1):
        opponent = 1 - owner
        for slot in range(5):
            for scenario in ('match', 'own', 'outside', 'empty', 'inactive',
                             'not_attacker', 'other_slot', 'gate', 'excluded'):
                setup(owner)
                candidate = owner if scenario == 'own' else opponent
                candidate_slot = 5 if scenario == 'outside' else slot
                native.q.field(candidate, candidate_slot,
                               0 if scenario == 'empty' else 6092,
                               active=int(scenario != 'inactive'))
                f.put(0x10C5A0, owner if scenario == 'not_attacker' else opponent)
                f.put(0x10C5BC, (slot + 1) % 5 if scenario == 'other_slot' else slot)
                f.snapshot_queries[0xE80AC] = int(scenario != 'gate')
                f.snapshot_queries[0xE7FD8] = int(scenario == 'excluded')
                assert native.call(0x571A0, (CONTEXT, candidate, candidate_slot)) == int(
                    scenario == 'match'), (owner, slot, scenario)
                candidate_cases += 1

            setup(owner)
            f.put(0x10C5A0, opponent)
            f.put(0x10C5BC, slot)
            assert native.call(0xA4988, (CONTEXT,)) == 1
            assert [args[:3] for pc, args in f.calls if pc == 0xA2EAC] == [
                (CONTEXT, opponent, slot)]
            for operand_ok, target_ok, resolve_ok in ((0, 1, 1), (1, 0, 1),
                                                        (1, 1, 0), (1, 1, 1)):
                def read_operand(uc, args):
                    assert args[:2] == (CONTEXT, 0)
                    uc.mem_write(args[2], f.struct.pack('<I', opponent | (slot << 8)))
                    return operand_ok

                f.EXTRA_ENDPOINTS[0xA3174] = read_operand
                f.snapshot_queries[0x48F78] = target_ok
                f.snapshot_queries[0xCA1AC] = resolve_ok
                assert native.call(0x780D8, (CONTEXT,)) == (operand_ok and target_ok and resolve_ok)
                assert native.call(0x7835C, (CONTEXT,)) == 0
                for endpoint, expected in ((0x48F78, operand_ok),
                                           (0xCA1AC, operand_ok and target_ok)):
                    assert [args[:3] for pc, args in f.calls if pc == endpoint] == (
                        [(CONTEXT, opponent, slot)] if expected else [])
                resolve_cases += 1
    print(f'PASS 5G10.213: {candidate_cases} candidate cases, {resolve_cases} resolve cases')


def registry_to_mask():
    f.EXTRA_CODE_RANGES += ((0x48F78, 0x48FD8), (0xCA1AC, 0xCA218))
    native.enable(0x48F78, 0xCA1AC)
    f.EXTRA_ENDPOINTS.update({0xE8290: 0, 0xCA0C0: 0})
    cases = 0
    assert f.struct.unpack('<6I', f.u.mem_read(0x103284, 24)) == (
        5799, 0x7835C, 0x571A0, 0x6A070, 0, 0xA4988)
    for owner in (0, 1):
        opponent = 1 - owner
        for slot in range(5):
            for valid, can_act, mask_kept in ((0, 1, 1), (1, 0, 1),
                                             (1, 1, 0), (1, 1, 1)):
                setup(owner)
                native.q.field(opponent, slot, 6092, active=valid)
                f.put(0x10C5A0, opponent)
                f.put(0x10C5BC, slot)
                mask = 1 << (16 * opponent + slot)

                def read_operand(uc, args):
                    uc.mem_write(args[2], f.struct.pack('<I', opponent | (slot << 8)))
                    return 1

                f.EXTRA_ENDPOINTS[0xA3174] = read_operand
                f.snapshot_queries[0xE8290] = can_act
                f.snapshot_queries[0xCA0C0] = mask if mask_kept else 0x8000
                assert native.call(0x780D8, (CONTEXT,)) == (valid and can_act and mask_kept)
                assert 0x571A0 in f.executed
                assert f.word(0x10CFA0) == 0
                assert [args for pc, args in f.calls if pc == 0xE8290] == (
                    [(CONTEXT, opponent, slot, 1)] if valid else [])
                assert [args[:2] for pc, args in f.calls if pc == 0xCA0C0] == (
                    [(CONTEXT, mask)] if valid and can_act else [])
                cases += 1
    print(f'PASS 5G10.214: {cases} original registry-to-mask cases')


def prepared_identity():
    f.EXTRA_CODE_RANGES += ((0xA2D1C, 0xA2E18), (0xA2EAC, 0xA300C),
                            (0xA3174, 0xA32E0), (0xC45C8, 0xC45F0))
    native.enable(0xA2EAC, 0xA3174, 0xCD700)
    cases = 0
    for owner in (0, 1):
        attacker = 1 - owner
        for slot in range(5):
            for key in (258, 511):
                for change in ('none', 'other_key', 'generation', 'empty'):
                    setup(owner)
                    native.q.field(attacker, slot, 6092, active=1)
                    field = f.BASE + attacker * 0xFAC + 0x30 + 20 * slot
                    f.put(field, f.descriptor(key))
                    f.put(0x10C5A0, attacker)
                    f.put(0x10C5BC, slot)
                    metadata = f.BASE + 0x1F6D + 4 * key
                    f.u.mem_write(metadata, b'\x20')
                    mask = 1 << (16 * attacker + slot)
                    f.snapshot_queries[0xE8290] = 1
                    f.snapshot_queries[0xCA0C0] = mask
                    assert native.call(0xA4988, (CONTEXT,)) == 1
                    assert bytes(f.u.mem_read(CONTEXT + 6, 2)) == b'\x01\x01'
                    operand = f.struct.unpack('<H', f.u.mem_read(CONTEXT + 8, 2))[0]
                    assert operand == attacker | (slot << 1) | (key << 5) | (1 << 14)
                    assert f.word(0x10D8C8) == 1
                    assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == (
                        0x29 | attacker << 15, slot, key, 1)
                    if change == 'other_key':
                        f.put(field, f.descriptor(511 if key == 258 else 258))
                    elif change == 'generation':
                        f.u.mem_write(metadata, b'\x40')
                    elif change == 'empty':
                        f.put(field, 0)
                    assert native.call(0x780D8, (CONTEXT,)) == int(change == 'none')
                    assert (0x48F78 in f.executed) == (change == 'none')
                    assert (0xCA1AC in f.executed) == (change == 'none')
                    cases += 1
    print(f'PASS 5G10.215: {cases} native prepared-subject identity cases')


if __name__ == '__main__':
    run()
    registry_to_mask()
    prepared_identity()
