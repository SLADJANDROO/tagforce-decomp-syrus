#!/usr/bin/env python3
"""Native field confirmation and scheduler promotion for Spell/Trap sources."""
from test_native_attack_group0_matcher_mips import f, native

SCENARIOS = (
    (4844, 2, None, True, True),
    (4844, 1, None, True, False),
    (5799, 0, 1, True, True),
    (5799, 0, 0, True, False),
    (5799, 0, 1, False, False),
)


def run(selector=False, resolve=False, replace_source=False, pending_prefix=False, paired=False, alternate=False):
    f.EXTRA_CODE_RANGES += ((0x314B8, 0x315AC), (0x2FA20, 0x2FB98), (0x2FCB8, 0x2FDD4),
                            (0xC2454, 0xC24E4), (0x49ECC, 0x4A418),
                            (0xA9E94, 0xAA018), (0x68F54, 0x68FB8),
                            (0x6A070, 0x6A0BC), (0x571A0, 0x572B4))
    native.enable(0xD761C, 0x6A070)
    f.EXTRA_ENDPOINTS.update({0xE80AC: 1, 0xE7FD8: 0, 0xC0B88: 0, 0xBCCF4: 0})
    if selector:
        f.EXTRA_CODE_RANGES += ((0x4AE24, 0x4B028), (0x4A920, 0x4AC4C),
                                (0xA4934, 0xA4958), (0xA4988, 0xA49B4))
        f.EXTRA_ENDPOINTS.update({0x4A42C: 0, 0x66ED0: 0, 0xA2D00: 0,
                                  0xA2EAC: 0, 0xF7658: 0, 0xF7698: 0, 0x4594C: 0})
    if resolve:
        f.EXTRA_CODE_RANGES += ((0x4BDC8, 0x4D088),)
        f.EXTRA_ENDPOINTS.update({0xA32E0: 0, 0xFC188: 0, 0x79EA0: 0, 0x7835C: 0})
    cases = 0
    for owner in (0, 1):
        for card, deck_count, payload, opposing, accepted in SCENARIOS:
            native.setup()
            slot = 5
            key = 258 + owner
            field = f.BASE + owner * 0xFAC + 0x30 + 20 * slot
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x111CB8, 0x111CE8),
                                     (field + 8, field + 10))
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(f.BASE + owner * 0xFAC + 0x10, deck_count)
            native.q.field(owner, slot, card, active=0)
            f.put(field, (f.descriptor(key) & ~8191) | card)
            f.put(0x111CD8, owner)
            if payload is not None:
                attacker = 1 - owner if opposing else owner
                native.q.field(attacker, 2, 6092)
                f.put(0x10C5A0, attacker)
                f.put(0x10C5BC, 2)
                native.call(0xA9E94, (0x12, payload))

            native.call(0x314B8, (owner, slot, 0, 3))
            if pending_prefix:
                pending = 0x10C9E0
                prefix = f.struct.pack('<3H14xI', card, owner | ((slot + 1) << 1),
                                       (key + 4) << 6, 0x1357)
                f.u.mem_write(pending, prefix)
                f.put(0x10CE70, 1)
            if paired:
                chain = 0x10CCE0
                source_entry = f.struct.pack('<3H14xI', card,
                                             (1 - owner) | (6 << 1), (key + 4) << 6, 0x1357)
                f.u.mem_write(chain, source_entry)
                f.put(0x10CE60, 1)
                f.put(0x10CE64, 1)
                if alternate:
                    f.put(0x111CD4, 2)
                    f.put(0x111CE8, slot)
                    native.call(0x2FCB8, (1, 1, chain))
                else:
                    native.call(0x2FA20, (chain,))
                assert f.word(0x10CE60) == 1 + int(accepted)
                assert f.word(0x10CE64) == 1 and f.word(0x10CE70) == 0
                assert bytes(f.u.mem_read(chain, 24)) == source_entry
                assert (0x49DC8 in f.executed) == accepted
                if accepted:
                    added = bytes(f.u.mem_read(chain + 24, 24))
                    cid, source, serial = f.struct.unpack_from('<3H', added)
                    assert (cid, source & 63, serial >> 6) == (card, owner | (slot << 1), key)
                    assert (source >> 6) & 63 == (0 if payload is None else 0x12)
                    assert f.struct.unpack_from('<I', added, 20)[0] == (payload or 0)
                cases += 1
                continue
            if alternate:
                f.put(0x111CD4, 2)
                f.put(0x111CE8, slot)
                native.call(0x2FCB8, (1, 0, 0))
            else:
                native.call(0x2FA20, (0,))
            if pending_prefix:
                assert f.word(0x111CC8) == 0
                assert f.word(0x10CE70) == 1 + int(accepted)
                assert f.word(0x10CE60) == 0
                assert bytes(f.u.mem_read(pending, 24)) == prefix
                assert (0x49DDC in f.executed) == accepted
                if accepted:
                    added = bytes(f.u.mem_read(pending + 24, 24))
                    cid, source, serial = f.struct.unpack_from('<3H', added)
                    assert (cid, source & 63, serial >> 6) == (card, owner | (slot << 1), key)
                    assert (source >> 6) & 63 == (0 if payload is None else 0x12)
                    assert f.struct.unpack_from('<I', added, 20)[0] == (payload or 0)
                cases += 1
                continue
            assert f.word(0x111CC8) == 0
            assert f.word(0x10CE70) == int(accepted)
            assert f.word(0x10CE60) == 0
            f.put(0x10CF78, 0)
            f.put(0x10CF80, 0)
            f.put(0x10D064, 0)
            if accepted:
                entry = bytes(f.u.mem_read(0x10C9E0, 24))
                cid, source, serial = f.struct.unpack_from('<3H', entry)
                assert (cid, source & 1, (source >> 1) & 31, (serial >> 6) & 511) == (
                    card, owner, slot, key)
                assert (source >> 6) & 63 == (0 if payload is None else 0x12)
                f.snapshot_queries[0xBCCF4] = 1
                assert native.call(0x4E0A0, ()) == 1
                assert f.word(0x10CE70) == 1 and f.word(0x10CE60) == 0
            f.snapshot_queries[0xBCCF4] = 0
            assert native.call(0x4E0A0, ()) == int(accepted)
            assert f.word(0x10CE70) == 0
            assert f.word(0x10CE60) == f.word(0x10CF78) == int(accepted)
            if accepted:
                assert bytes(f.u.mem_read(0x10CCE0, 24)) == entry
            if accepted and selector:
                f.u.mem_write(field + 8, b'\x01\x00')
                f.put(0x111C60, owner)
                f.put(0x111CB4, 0)
                f.u.mem_write(0x10C9D1, b'\x00')
                stages = []
                visited = set()
                marks = []
                previous_entry = entry
                for _ in range(24):
                    if not f.word(0x10CF78):
                        break
                    stages.append(f.word(0x10CF7C))
                    if replace_source and stages[-1] == 6:
                        f.put(field, (f.descriptor(key + 4) & ~8191) | card)
                    assert native.call(0x4E0A0, ()) == 1
                    visited.update(f.executed)
                    current_entry = bytes(f.u.mem_read(0x10CCE0, 24))
                    if (previous_entry[3] ^ current_entry[3]) & 0x80:
                        stores = sorted({0x4B0D8, 0x4B180}.intersection(f.executed))
                        marks.append((stages[-1], current_entry[3] >> 7, stores))
                    previous_entry = current_entry
                    if f.word(0x10CF78):
                        assert not f.word(0x10CF80)
                    assert not f.dispatches
                assert stages == [0, 1, 2, 4, 6, 11, 12, 13, 14, 15]
                assert (0xA4934 if card == 4844 else 0xA4988) in visited
                assert marks == [(2, 1, [0x4B0D8])], marks
                assert f.word(0x10CE68) == 1
                assert not f.word(0x10CF78)
                assert f.word(0x10CF80) == 1 and f.word(0x10CF84) == 0
                assert f.word(0x10CE60) == 1
                retained = bytes(f.u.mem_read(0x10CCE0, 24))
                assert f.struct.unpack_from('<2H', retained) == (cid, source | 0x8000)
                assert (f.struct.unpack_from('<H', retained, 4)[0] >> 6) & 511 == key
                assert retained[20:24] == entry[20:24]
                if replace_source:
                    assert f.word(field) == (f.descriptor(key + 4) & ~8191) | card
                if resolve:
                    f.snapshot_queries[0x4A42C] = 1
                    expected_callback = 0x79EA0 if card == 4844 else 0x7835C
                    callbacks = []
                    for _ in range(12):
                        if f.word(0x10CF84) == 7:
                            break
                        assert native.call(0x4E0A0, ()) == 1
                        callbacks.extend(args[:2] for pc, args in f.calls if pc == expected_callback)
                    assert f.word(0x10CF84) == 7 and f.word(0x10CF88) == 0
                    assert callbacks == [(0x10CCE0, 0)]
            cases += 1
    milestone = '5G10.248' if selector else '5G10.247'
    if resolve:
        milestone = '5G10.250'
    if replace_source:
        milestone = '5G10.331'
    if pending_prefix:
        milestone = '5G10.332'
    if paired:
        milestone = '5G10.334'
    if alternate:
        milestone = '5G10.335 paired' if paired else '5G10.335 unpaired'
    print(f'PASS {milestone}: {cases} Spell/Trap scheduler cases')


def run_prepare_result():
    row, callback = 0x201100, 0x201500
    f.EXTRA_ENDPOINTS.update({0x48D74: row, callback: 0, 0x4A42C: 0})
    cases = 0
    for depth, cursor in ((1, 0), (2, 0), (2, 1), (3, 1), (3, 2)):
        for first_side in (0, 1):
            for marked in (False, True):
                for result in (-1, 0, 1, None):
                    native.setup()
                    chain_base = 0x10CCE0
                    chain = bytearray()
                    for index in range(depth):
                        source = (first_side ^ (index & 1)) | (5 + index) << 1
                        if index == cursor and marked:
                            source |= 0x8000
                        chain.extend(f.struct.pack('<3H14xI', 6484, source,
                                                   (258 + index) << 6, index + 1))
                    f.u.mem_write(chain_base, bytes(chain))
                    current = chain_base + 24 * cursor
                    previous = current - 24 if cursor else 0
                    f.put(row + 16, callback)
                    f.snapshot_queries[callback] = result if result is not None else 1
                    f.put(0x111C7C, int(result is None))
                    f.put(0x10C084, 1 ^ first_side ^ (cursor & 1))
                    f.put(0x10CE60, depth)
                    f.put(0x10CE64, cursor)
                    f.put(0x10CF78, 1)
                    assert f.word(0x109D50 + 3 * 4) == 0x4B13C
                    f.put(0x10CF7C, 3)
                    f.put(0x10CF9C, 0x12345678)
                    f.put(0x10C9D0, 0x0400)
                    assert native.call(0x4E0A0, ()) == 1

                    chain[24 * cursor + 3] = 0x80 * (result > 0 if result else marked)
                    assert bytes(f.u.mem_read(chain_base, len(chain))) == chain
                    assert f.word(0x10CF7C) == {-1: 6, 0: 3, 1: 4, None: 3}[result], (depth, cursor, first_side, marked, result, f.word(0x10CF7C))
                    assert f.word(0x10CF9C) == 0x12345678
                    assert f.word(0x10CE60) == depth and f.word(0x10CE64) == cursor
                    assert f.word(0x10CF78) == 1 and f.word(0x10CF80) == 0
                    assert f.word(0x10C9D0) == (0x2400 if result else 0x0400)
                    assert (0x4B180 in f.executed) == bool(result)
                    expected_calls = [] if result is None else [(current, previous)]
                    assert [args[:2] for pc, args in f.calls if pc == callback] == expected_calls
                    if not result:
                        f.put(0x111C7C, 0)
                        f.snapshot_queries[callback] = 1
                        assert native.call(0x4E0A0, ()) == 1
                        assert f.word(0x10CF7C) == 4
                        chain[24 * cursor + 3] |= 0x80
                        assert bytes(f.u.mem_read(chain_base, len(chain))) == chain
                        assert [args[:2] for pc, args in f.calls if pc == callback] == [
                            (current, previous)]
                    cases += 1
    print(f'PASS 5G10.292: {cases} scheduler and selector cases at depths 1–3')


def run_selection_commit(response_window=False):
    f.EXTRA_CODE_RANGES += ((0x4E140, 0x4E290),)
    # Use the shared fixture's bounded copy model for the imported memcpy.
    f.EXTRA_ENDPOINTS.pop(0xF7650, None)
    cases = 0
    for depth in (1, 2, 3):
        for cursor in range(depth):
            for source_mark, prepared in ((False, False), (False, True),
                                          (True, False), (True, True)):
                native.setup()
                chain_base = 0x10CCE0
                entries = []
                for index in range(depth):
                    source = (index & 1) | ((5 + index) << 1)
                    flags = 0
                    if index == cursor:
                        source |= 0x8000 * source_mark
                        flags = int(prepared)
                    entries.append(f.struct.pack('<3H14xI', 6484, source,
                                                 ((258 + index) << 6) | flags, index + 1))
                f.u.mem_write(chain_base, b''.join(entries))
                f.put(0x10CE60, depth)
                f.put(0x10CE64, cursor)
                f.put(0x10CF78, 1)
                f.put(0x10CF7C, 6)
                f.put(0x10CF80, 0)
                if response_window:
                    f.u.mem_write(0x10D0BD, b'\x03')
                    assert native.call(0x4E140, ()) == 1
                    assert {0x4E230, 0x4E234, 0x4E238}.issubset(f.executed)
                    assert not {0x4E204, 0x4E260}.intersection(f.executed)
                    assert bytes(f.u.mem_read(0x10D0BD, 1)) == b'\x03'
                else:
                    assert native.call(0x4E0A0, ()) == 1
                    assert {0x4E0B8, 0x4E0BC, 0x4E0C0}.issubset(f.executed)
                    assert not {0x4E0D4, 0x4E108}.intersection(f.executed)
                kept = source_mark and prepared
                expected = entries if kept else entries[:cursor] + entries[cursor + 1:]
                assert f.word(0x10CE60) == len(expected)
                assert f.word(0x10CE64) == cursor + int(kept)
                assert f.word(0x10CF78) == bool(expected)
                assert f.word(0x10CF80) == 0
                assert bytes(f.u.mem_read(chain_base, len(expected) * 24)) == b''.join(expected)
                assert not f.dispatches
                if expected:
                    if cursor + int(kept) < len(expected):
                        assert f.word(0x10CF7C) == 1
                    else:
                        assert f.word(0x10CF7C) in (7, 8, 11)
                copies = [args[:3] for pc, args in f.calls if pc == 0xF7650]
                assert copies == ([] if kept else [
                    (chain_base + 24 * index, chain_base + 24 * (index + 1), 24)
                    for index in range(cursor, depth - 1)
                ])
                cases += 1
    print(f'PASS 5G10.301: {cases} selector commit cases at depths 1–3 response_window={response_window}')


def hand_origin_group2():
    native.enable(0x48D74)
    f.EXTRA_CODE_RANGES += ((0x2FB98, 0x2FC7C), (0x67AC0, 0x67B34), (0x4A800, 0x4AC60))
    f.EXTRA_ENDPOINTS.update({0xBA284: 0, 0xFC150: 1})
    for owner in (0, 1):
        for linked in (False, True):
            for card in (4054, 4064):
                native.setup()
                side = f.BASE + owner * 0xFAC
                key = 258 + owner
                f.put(side + 0x0C, 2)
                f.put(side + 0x14, 2)
                hand = (f.descriptor(key) & ~8191) | card
                grave = (f.descriptor(511 - owner) & ~8191) | card
                f.put(side + 0x124, hand)
                f.put(side + 0x714, grave)
                f.put(0x10CFB0, 0)
                f.put(0x111C60, owner)
                f.EXTRA_WRITE_RANGES += ((0x111CB8, 0x111CEC),)
                chain = 0x10CCE0
                prefix = f.struct.pack('<3H18x', 4844, (1 - owner) | (5 << 1), 300 << 6)
                if linked:
                    f.put(0x10CE60, 1)
                    f.u.mem_write(chain, prefix)
                native.call(0x314B8, (owner, 11, 1, 3))
                assert f.word(0x111CB8) == card and f.word(0x111CBC) == key
                f.put(0x10D058, 31)
                native.call(0x4A800, (chain if linked else 0, owner))
                assert 0x4ABF8 in f.executed
                assert (0x2FC24 if linked else 0x2FC5C) in f.executed
                admitted = card == 4054
                assert f.word(0x10CE60) == int(linked) + int(admitted and linked)
                assert f.word(0x10CE70) == int(admitted and not linked), (owner, linked, card, f.word(0x10CE70), 0x67AC0 in f.executed)
                if linked:
                    assert bytes(f.u.mem_read(chain, 24)) == prefix
                assert f.word(side + 0x124) == hand and f.word(side + 0x714) == grave
                if admitted:
                    address = chain + 24 if linked else 0x10C9E0
                    cid, source, serial = f.struct.unpack('<3H', f.u.mem_read(address, 6))
                    assert (cid, source & 63, (source >> 12) & 3, serial >> 6) == (
                        card, owner | (14 << 1), 2, key)
    print('PASS 5G10.336: 8 original group-2 Hand-to-request cases')


def stage11_special_responses():
    native.enable(0x4A524, 0x65AE0, 0x654B0, 0x49520, 0x48D74, 0xE0F04)
    f.EXTRA_CODE_RANGES += ((0x71BF4, 0x71C18),)
    assert f.struct.unpack('<6I', f.u.mem_read(0x10686C, 24)) == (
        6001, 0x98890, 0, 0x71BF4, 0x60E58, 0)
    chain = 0x10CCE0
    card = 6001
    for owner in (0, 1):
        for guarded in (False, True):
            for allowed in (False, True):
                native.setup()
                f.put(0x10CE60, 1)
                f.put(0x10CE64, 1)
                f.put(0x10CF7C, 11)
                f.put(0x111C60, owner)
                prefix = f.struct.pack('<3H18x', 6092, owner | (14 << 1) | (0x19 << 6) | (2 << 12), 258 << 6)
                f.u.mem_write(chain, prefix)
                f.EXTRA_ENDPOINTS.update({0xFC150: 1,
                                          0xDF584: 0, 0x4A800: 0})
                f.snapshot_queries[0xDF3F0] = 0
                for side, slot, key in ((owner, 2, 258), (1 - owner, 3, 511)):
                    native.q.field(side, slot, card, active=1, flags=2 if guarded else 0)
                    field = f.BASE + side * 0xFAC + 0x30 + slot * 20
                    f.put(field, f.descriptor(key) | card)
                if not allowed:
                    native.q.field(owner, 4, 5106, active=1)
                f.put(0x10C5A0, owner)
                f.put(0x10C5A4, 1 - owner)
                f.put(0x10C5BC, 17)
                f.put(0x10C5C0, 18)
                f.put(0x10C664, f.descriptor(260) | card)
                f.put(0x10C678, f.descriptor(503) | card)
                f.snapshot_queries[0xDF584] = card
                native.call(0x4AC60, ())
                assert {0x65AE0, 0x654B0, 0x49520, 0x71BF4, 0xE0F04}.issubset(f.executed)
                entries = [(owner, 17, 260), (1 - owner, 18, 503)]
                if not guarded:
                    entries[0:0] = [(owner, 2, 258)]
                    entries[2:2] = [(1 - owner, 3, 511)]
                if not allowed:
                    entries = []
                assert bytes(f.u.mem_read(chain, 24)) == prefix
                assert f.word(0x10CE60) == 1 + len(entries), (owner, guarded, allowed, f.calls)
                assert f.word(0x10CE64) == 1 and f.word(0x10CE70) == 0
                for ordinal, (side, slot, key) in enumerate(entries):
                    record = f.u.mem_read(chain + 24 * (ordinal + 1), 24)
                    cid, source, serial = f.struct.unpack_from('<3H', record)
                    assert (cid, source & 63, (source >> 12) & 3, serial >> 6) == (
                        card, side | (slot << 1), 1, key)
                    assert f.struct.unpack_from('<I', record, 20)[0] == ordinal
    print('PASS 5G10.355: 8 selector response matrices with original admission')


def saved_battle_descriptor_lookup():
    attacker_snapshot, defender_snapshot = 0x10C664, 0x10C678
    native.enable(0xD761C, 0xE0620)
    f.ZERO_SIZES.add(20)
    f.EXTRA_ENDPOINTS[0xD8E90] = 0
    for attacker in (0, 1):
        native.setup()
        f.put(0x10C5A0, attacker)
        f.put(0x10C5BC, 17)
        f.EXTRA_WRITE_RANGES += ((attacker_snapshot, defender_snapshot + 20),)
        first = f.struct.pack('<5I', f.descriptor(258) | 6001, 2, 3, 4, 5)
        second = f.struct.pack('<5I', f.descriptor(511) | 6001, 6, 7, 8, 9)
        f.u.mem_write(attacker_snapshot, first)
        f.u.mem_write(defender_snapshot, second)
        for side, slot, index, expected in (
            (attacker, 17, 0, attacker_snapshot),
            (1 - attacker, 17, 0, defender_snapshot),
            (attacker, 18, 0, defender_snapshot),
            (attacker, 14, 0, f.BASE + attacker * 0xFAC + 0x710),
            (attacker, 4, 0, f.BASE + attacker * 0xFAC + 0x30 + 80),
        ):
            assert native.call(0xD761C, (side, slot, index)) == expected
        native.call(0xE0620, (attacker_snapshot,))
        assert bytes(f.u.mem_read(attacker_snapshot, 20)) == bytes(20)
        assert bytes(f.u.mem_read(defender_snapshot, 20)) == second
    print('PASS 5G10.339: 10 original descriptor lookups and 2 independent clears')


def saved_battle_descriptor_commit():
    assert f.word(0x10A21C + 0x21 * 4) == 0xCDB0C
    f.EXTRA_CODE_RANGES += ((0xCEF30, 0xCF23C),)
    f.EXTRA_ENDPOINTS.update({0xD8C38: 0, 0xF7588: 0})
    for owner in (0, 1):
        for role in (0, 1):
            for phase in (0, 1, 2):
                native.setup()
                f.COPY_SIZES.add(20)
                f.ZERO_SIZES.add(20)
                slot = 3
                field = f.BASE + owner * 0xFAC + 0x30 + 20 * slot
                saved = 0x10C664 + 20 * role
                old = bytes([0xA5]) * 20
                other = 0x10C664 + 20 * (1 - role)
                entry = f.struct.pack('<5I', f.descriptor(258 + owner) | 6001,
                                      2, 3, 4, 5)
                f.u.mem_write(field, entry)
                f.u.mem_write(saved, old)
                f.u.mem_write(other, old)
                f.put(0x10C5A0, owner)
                f.put(0x10C600 + 56 * (owner ^ role), 1)
                f.u.mem_write(0x10D0C0, f.struct.pack('<3H', (owner << 15) | 0x21, slot, role))
                f.put(0x10D8D0, phase)
                f.put(0x10D8CC, 1)
                f.put(0x110448, (1 << (16 * owner + slot)) | 1)
                f.EXTRA_WRITE_RANGES += ((field, field + 20), (saved, saved + 20),
                                         (0x10D8CC, 0x10D8D4), (0x110448, 0x11044C))
                native.call(0xCEF30, ())
                assert (0xCF194 in f.executed) == (phase == 1)
                if phase == 1:
                    expected = bytearray(entry)
                    expected[2] |= 0x20
                    assert bytes(f.u.mem_read(saved, 20)) == expected
                    assert bytes(f.u.mem_read(field, 20)) == bytes(20)
                    assert f.word(0x110448) == 1
                    assert f.word(0x10D8CC) == 0
                else:
                    assert bytes(f.u.mem_read(saved, 20)) == old
                    assert bytes(f.u.mem_read(field, 20)) == entry
                    assert f.word(0x10D8CC) == 1
                assert bytes(f.u.mem_read(other, 20)) == old
    print('PASS 5G10.340: 12 original descriptor-copy stage/side/role cases')


def battle_descriptor_command_producer():
    f.EXTRA_CODE_RANGES += ((0xD4388, 0xD4534),)
    f.EXTRA_ENDPOINTS[0xF7588] = 0
    for owner in (0, 1):
        for matched in (False, True):
            for occupied in (False, True):
                native.setup()
                slot, serial = 3, 258 + owner
                if occupied:
                    native.q.field(owner, slot, 6001)
                f.u.mem_write(0x10D0C0, f.struct.pack('<3H', owner << 15, slot, serial))
                f.put(0x10D8D0, 0)
                f.put(0x10D8CC, 1)
                f.EXTRA_ENDPOINTS[0xDEA14] = (1 << 16) | ((slot if matched else 4) << 8) | owner
                native.call(0xD4388, ())
                published = [args for pc, args in f.calls if pc == 0xF7588]
                assert published == ([(0x21, owner, slot, int(matched))] if matched or occupied else [])
                assert f.word(0x10D8D0) == int(matched or occupied)
                assert f.word(0x10D8CC) == int(matched or occupied)
    print('PASS 5G10.341: 8 original descriptor-command producer cases')


def check_graveyard_descriptor_command():
    f.EXTRA_CODE_RANGES += ((0xD4388, 0xD4534),)
    f.EXTRA_ENDPOINTS[0xF7588] = 0
    assert f.word(0x10A21C + 4 * 0x43) == 0xCDD2C
    for side in (0, 1):
        for card in (5489, 6001):
            native.setup()
            serial, descriptor = 258 + side, 0x201400
            metadata = f.BASE + 0x1F6C + serial * 4
            f.u.mem_write(metadata, f.struct.pack("<H", card))
            f.u.mem_write(descriptor, b"\x12\x34\xa7\x89")
            f.EXTRA_WRITE_RANGES += ((descriptor, descriptor + 4), (0x10D8CC, 0x10D8D4))
            f.EXTRA_ENDPOINTS.update({0xDEA14: (1 << 16) | (14 << 8) | side,
                                      0xDF158: descriptor})
            f.u.mem_write(0x10D0C0, f.struct.pack("<4H", side << 15 | 0x43, 14, serial, 0))
            f.put(0x10D8CC, 1)
            f.put(0x10D8D0, 0)
            native.call(0xCD8C4, ())
            assert [args for pc, args in f.calls if pc == 0xF7588] == [(0x21, side, 14, 1)]
            assert (0xD44D0 in f.executed) == (card == 5489)
            assert bytes(f.u.mem_read(descriptor, 4)) == (
                b"\x12\x34\xa5\x89" if card == 5489 else b"\x12\x34\xa7\x89")
            f.snapshot_queries[0xF75D0] = 1
            native.call(0xCD8C4, ())
            assert f.word(0x10D8CC) == 1 and 0xD44D0 not in f.executed
            f.snapshot_queries[0xF75D0] = 0
            native.call(0xCD8C4, ())
            assert f.word(0x10D8CC) == 0
    print("PASS CMD43 Graveyard: four publication and card-specific metadata contrasts")


def saved_battle_descriptor_removal():
    native.enable(0xE0650, 0xE0620, 0xD761C)
    f.ZERO_SIZES.add(20)
    f.EXTRA_ENDPOINTS[0xD8E90] = 0
    base = 0x10C664
    for attacker in (0, 1):
        for role in (0, 1):
            for index in (0, 1):
                native.setup()
                side, position = attacker ^ role, 17 + role
                f.put(0x10C5A0, attacker)
                f.put(0x10C5BC, 17)
                f.put(0x10C5A4, 1 - attacker)
                f.put(0x10C5C0, 18)
                for r in (0, 1):
                    f.u.mem_write(base + 20*r, bytes([0xA5 + r]) * 20)
                f.EXTRA_WRITE_RANGES += ((base, base + 40),)
                f.put(0x110448, 0x080004)
                native.call(0xE0650, (side, position, index))
                assert 0xE0764 in f.executed and 0xE0774 not in f.executed
                assert [(args[0]) for pc, args in f.calls if pc == 0xD8E90] == [base + 20*role]
                assert bytes(f.u.mem_read(base + 20*role, 20)) == bytes(20)
                assert bytes(f.u.mem_read(base + 20*(1-role), 20)) == bytes([0xA5 + 1-role]) * 20
                assert f.word(0x110448) == 0x080004
    print('PASS 5G10.342: 8 native virtual-role removal cases')


def check_card_presentation_command():
    f.EXTRA_CODE_RANGES += ((0xD4148, 0xD4388),)
    f.EXTRA_ENDPOINTS.update({0xF7588: 0, 0xFC150: 1})
    for side in (0, 1):
        for scan_both in (0, 1):
            for blocked in (False, True):
                for monster in (0, 1):
                    native.setup()
                    slot, card = (3 if monster else 8), 6092
                    f.EXTRA_ENDPOINTS[0xFC150] = monster
                    records = []
                    for owner in (0, 1):
                        field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
                        native.q.field(owner, slot, card, active=1, flags=32 if blocked else 0)
                        key = 258 + owner
                        f.put(field, f.descriptor(key))
                        records.append((field, bytes(f.u.mem_read(field, 20))))
                    f.u.mem_write(0x10D0C0, f.struct.pack("<4H", side << 15 | 0x30, card, scan_both, 0))
                    f.put(0x10D8CC, 1)
                    f.put(0x10D8D0, 0)
                    for stage in range(3):
                        native.call(0xCD8C4, ())
                        messages = [args for pc, args in f.calls if pc == 0xF7588]
                        if stage == 0:
                            assert messages == [(0x43, side, card, 0)]
                        elif stage == 1:
                            owners = (0, 1) if scan_both else (side,)
                            assert messages == ([(0x20, side | 0x20, card, 0)] if blocked else
                                                [(0x20, owner | slot << 1, card, 258 + owner)
                                                 for owner in owners])
                        else:
                            assert not messages and f.word(0x10D8CC) == 0
                        assert all(bytes(f.u.mem_read(addr, 20)) == original for addr, original in records)
    print("PASS CMD30: sixteen UI presentations with scope, same-ID copies, masked slots and no field writes")


if __name__ == '__main__':
    run()
    run(selector=True)
    run(selector=True, resolve=True)
    run(selector=True, replace_source=True)
    run(pending_prefix=True)
    run(paired=True)
    run(paired=True, alternate=True)
    run(pending_prefix=True, alternate=True)
    run_prepare_result()
    run_selection_commit()
    run_selection_commit(response_window=True)
    hand_origin_group2()
    stage11_special_responses()
    saved_battle_descriptor_lookup()
    saved_battle_descriptor_commit()
    battle_descriptor_command_producer()
    check_graveyard_descriptor_command()
    saved_battle_descriptor_removal()
    check_card_presentation_command()
