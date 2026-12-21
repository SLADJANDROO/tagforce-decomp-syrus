#!/usr/bin/env python3
"""Replay three native code-zero field scans and their follow-up calls."""
from test_native_event_zero_battle_mips import QUEUE, f, native, put_slot

TURN = 0x111C60
STRIDE = 0xFAC
RECORD = 0x12345678


def run_cases(entry, card, slot, monster):
    cases = 0
    payload_scan = entry != 0xB92A4
    for turn in (0, 1):
        for side in (0, 1):
            for mode in ('present', 'inactive', 'unmarked', 'wrong_id', 'two_copies'):
                native.setup()
                f.put(TURN, turn)
                f.snapshot_queries[0xFC150] = monster
                for player in ((0, 1) if mode == 'two_copies' else (side,)):
                    physical_id = card if mode != 'wrong_id' else card - 1
                    address = f.BASE + player * STRIDE + slot * 20 + 0x30
                    put_slot(player, slot, physical_id, 321 + player,
                             active=int(mode != 'inactive'),
                             flags=0 if mode == 'unmarked' else 16)
                    f.put(address + 12, 0 if mode == 'unmarked' else RECORD + player)
                    f.snapshot_queries[(0xDF3F0, (player, slot))] = physical_id
                found = mode in ('present', 'two_copies')
                owner = turn if mode == 'two_copies' else side
                assert native.call(entry, () if entry == 0xBC748 else (card,)) == int(found)
                requests = [args[:3] for pc, args in f.calls if pc == QUEUE]
                assert requests == ([
                    (0x200000 | (owner << 31) | (slot << 16) | card,
                     321 + owner, RECORD + owner if payload_scan else 0)
                ] if found else [])
                follow_up = [args for pc, args in f.calls if pc in (0xCD700, 0xC0B88)]
                if not found:
                    assert not follow_up
                elif payload_scan:
                    assert follow_up == [(0x3A | (owner << 15), slot, 0, 0)]
                else:
                    assert follow_up == [(owner, slot, 4, 0)]
                cases += 1
    return cases


def check_record_commit():
    dispatcher = 0xCD8C4
    f.EXTRA_CODE_RANGES += ((dispatcher, 0xCDF90), (0xD183C, 0xD1930))
    assert f.word(0x10A21C + 4 * 0x3A) == 0xCDC9C
    cases = 0
    for side in (0, 1):
        for slot in (0, 9):
            for mode, value in ((0, 0), (0, 0x81234567), (1, 0x10), (1, 0)):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x111CAC, 0x111CB0),)
                record = f.BASE + side * STRIDE + slot * 20 + 0x3C
                f.put(record, RECORD)
                f.put(record + 4, 0x76543210)
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x3A | (side << 15),
                              slot | (mode << 8), value & 0xFFFF, value >> 16))
                native.call(dispatcher, ())
                assert f.word(record) == (value + RECORD if mode else value)
                assert f.word(record + 4) == 0x76543210
                assert [args for pc, args in f.calls if pc == 0xF7588] == [(0x24, 0, 0, 0)]
                cases += 1
    return cases


def main():
    f.EXTRA_CODE_RANGES += ((0xB8FC4, 0xB9158), (0xB92A4, 0xB941C),
                            (0xBC748, 0xBC8A4), (0xC4E64, 0xC4E8C))
    f.EXTRA_ENDPOINTS.update({QUEUE: 1, 0xCD700: 0, 0xC0B88: 0, 0xFC150: 0})
    count = run_cases(0xB8FC4, 5850, 8, 0)
    count += run_cases(0xB92A4, 5164, 5, 0)
    count += run_cases(0xB92A4, 6737, 4, 1)
    count += run_cases(0xBC748, 6322, 4, 1)
    count += check_record_commit()
    print(f'PASS code-zero pending field scans and record commit: {count} MIPS contrasts')


if __name__ == '__main__':
    main()
