#!/usr/bin/env python3
"""Compare original departure publication, movement and G1 admission."""
from unicorn import UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3

from test_native_attack_custom_admission_mips import CONDITION, ROW
from test_native_sakuretsu_masked_movement_mips import configure_movement, f, native

CARD = 6484
CODE = 0x1B


def run(request_code, tagged, flags=2):
    configure_movement(native_route=True)
    f.EXTRA_CODE_RANGES += ((0xCF91C, 0xD0798),)
    f.EXTRA_CODE_RANGES += ((0xA9E94, 0xAA018),)
    f.EXTRA_ENDPOINTS.pop(0xA9E94)
    f.EXTRA_ENDPOINTS.update({0xFC160: 0, 0xC0B88: 0})
    native.enable(0x49E40)
    assert f.word(ROW) == CARD
    f.put(ROW + 8, 0)
    f.put(ROW + 12, CONDITION)
    cases = 0
    for side in (0, 1):
        for slot in (0, 4):
            for allow in (0, 1):
                for existing in (0, 1):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x110448, 0x110450))
                    f.u.mem_write(0x10CFA8, bytes(0xC4))
                    observer = 1 - side
                    subject_key = 136 + side
                    observer_key = 258 + observer
                    native.q.field(side, slot, CARD)
                    native.q.field(observer, 2, CARD)
                    field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                    gy = f.BASE + side * 0xFAC
                    f.put(field, (f.descriptor(subject_key) & ~0x1FFF) | CARD)
                    f.put(gy + 0x14, existing)
                    if existing:
                        f.put(gy + 0x710, (f.descriptor(333) & ~0x1FFF) | CARD)
                    entry = gy + 0x710 + existing * 4
                    f.put(0x111C60, observer)

                    assert native.call(0xC9564, (side, slot, 0x10E, flags)) == 1
                    assert f.word(0x10D0C8) & 0x7FFF == (0x31 if flags & 2 else 0x40)
                    assert f.word(0x10CFB0) == 1
                    assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([CODE])
                    payload = f.word(0x10CFD8)
                    assert payload & 511 == subject_key
                    assert (payload >> 19) & 15 == 14
                    assert f.word(field) & 0x1FFF == CARD
                    assert f.word(gy + 0x14) == existing
                    transfer = []

                    def inspect_boundary(uc, pc, size, unused):
                        if pc == 0xE07F8:
                            packet = uc.reg_read(UC_MIPS_REG_A3)
                            transfer.append((pc, uc.reg_read(UC_MIPS_REG_A0),
                                             uc.reg_read(UC_MIPS_REG_A1),
                                             uc.reg_read(UC_MIPS_REG_A2),
                                             bytes(uc.mem_read(packet, 8)),
                                             f.word(field) & 0x1FFF, f.word(gy + 0x14)))
                        else:
                            transfer.append((pc, f.word(field) & 0x1FFF,
                                             f.word(gy + 0x14), f.word(entry)))

                    hooks = [f.u.hook_add(UC_HOOK_CODE, inspect_boundary, begin=pc, end=pc)
                             for pc in (0xE07F8, 0xE0880)]
                    try:
                        native.drain()
                    finally:
                        for hook in hooks:
                            f.u.hook_del(hook)
                    assert len(transfer) == 2, transfer
                    before, after = transfer
                    assert before[:3] == (0xE07F8, side, 14), before
                    assert int.from_bytes(before[4][:4], "little") & 0x1FFF == CARD, before
                    assert before[-2:] == (0, existing), before
                    assert after == (0xE0880, 0, existing + 1, f.word(entry)), after
                    assert f.word(field) & 0x1FFF == 0
                    assert f.word(gy + 0x14) == existing + 1
                    assert f.word(entry) & 0x1FFF == CARD
                    moved = f.word(entry)
                    assert ((moved >> 13) & 1) | (((moved >> 22) & 255) << 1) == subject_key

                    request_payload = (0xA5000000 | CARD << 10 | side << 9 | subject_key) if tagged else payload

                    def condition(uc, args):
                        card, source, serial = f.struct.unpack(
                            '<3H', uc.mem_read(args[0], 6))
                        assert (card, source & 1, (source >> 6) & 63) == (CARD, observer, request_code)
                        assert (serial >> 6) & 511 == observer_key
                        assert f.word(args[0] + 20) == request_payload
                        return allow

                    f.EXTRA_ENDPOINTS[CONDITION] = condition
                    header = request_code << 25 | 1 << 21 | observer << 31 | 2 << 16 | CARD
                    assert native.call(0x49E40, (header, observer_key, request_payload)) == allow
                    assert any(pc == CONDITION for pc, _ in f.calls)
                    assert f.word(0x10CE70) == allow
                    if allow:
                        assert f.word(0x10C9E0 + 20) == request_payload
                    cases += 1
    print(f'PASS movement flags {flags:#x}, G1 code {request_code:#x}: {cases} native pre/post Graveyard placement and G1 admission scenarios')


def check_graveyard_append():
    f.EXTRA_CODE_RANGES += ((0xD4C68, 0xD4C70),)
    descriptor = 0x201420
    cases = 0
    for side in (0, 1):
        for card in (0, CARD):
            for excluded in (0, 1):
                native.setup()
                zone = f.BASE + side * 0xFAC
                key = 258 + side
                assert key & 1 == side
                value = (f.descriptor(key) & ~0x1FFF) | card
                f.put(descriptor, value)
                f.put(zone + 0x14, 1)
                f.put(zone + 0x710, f.descriptor(333))
                f.put(zone + 0x714, 0)
                f.EXTRA_ENDPOINTS[0xFC160] = excluded
                f.u.reg_write(UC_MIPS_REG_A0, descriptor)
                f.u.emu_start(0xD4C68, 0xD4C70, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xD4C70
                added = bool(card and not excluded)
                assert f.word(zone + 0x14) == 1 + added
                assert f.word(zone + 0x710) == f.descriptor(333)
                assert f.word(zone + 0x714) == (value if added else 0)
                cases += 1
    print(f'PASS Graveyard append from D4C68: {cases} original positive and rejection cases')


def check_deck_mill_append():
    configure_movement(native_route=True)
    native.enable(0xE07F8, 0xDE644)
    f.EXTRA_CODE_RANGES += ((0xD54A0, 0xD54AC),)
    f.EXTRA_ENDPOINTS[0xFC160] = 0
    cases = 0
    for side in (0, 1):
        for key in (258, 511):
            for blocked in (0, 1):
                native.setup()
                descriptor = (f.descriptor(key) & ~0x1FFF) | CARD
                f.put(0x10D8D8, descriptor)
                owner = (descriptor >> 13) & 1
                gy = f.BASE + owner * 0xFAC
                f.snapshot_queries[0xFC160] = blocked
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.reg_write(UC_MIPS_REG_A0, side)
                f.u.reg_write(UC_MIPS_REG_A1, 14)
                f.u.reg_write(UC_MIPS_REG_A2, 0)
                f.executed.clear()
                f.u.emu_start(0xD54A0, 0xD54AC, count=1000)
                assert 0xE0878 in f.executed and f.word(gy + 0x14) == 1 - blocked
                if not blocked:
                    assert f.word(gy + 0x710) == descriptor
                cases += 1
    print(f'PASS 5G10.319: {cases} deck-mill append commit and rejection cases')


def check_deck_mill_destination():
    f.EXTRA_CODE_RANGES += ((0xD4FFC, 0xD5568), (0xE8FA0, 0xE9118))
    f.EXTRA_ENDPOINTS.update({0xFC160: 0, 0xFC150: 0, 0xF7588: 0})
    native.enable(0xE0650, 0xD761C)
    cases = 0
    for side in (0, 1):
        for flags, classified, banished in ((0, 0, False), (1, 0, True),
                                             (2, 0, False), (2, 1, True),
                                             (4, 0, side == 0), (8, 0, side == 1)):
            native.setup()
            key = 258 + side
            state = f.BASE + side * 0xFAC
            item = (f.descriptor(key) & ~0x1FFF) | CARD
            f.put(state + 0x10, 1)
            f.put(state + 0x3A0, item)
            f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x56 | side << 15, 1, flags, 0))
            f.put(0x10D8D0, 2)
            f.put(0x10D8CC, 1)
            f.snapshot_queries[0xFC150] = classified
            f.snapshot_queries[0xF75D0] = 1
            native.call(0xD4FFC, ())
            assert f.word(0x10D8D0) == 2 and f.word(state + 0x10) == 1
            assert not {0xE0878, 0xE088C}.intersection(f.executed)
            f.snapshot_queries[0xF75D0] = 0
            native.call(0xD4FFC, ())
            assert f.word(0x10D8D0) == 3 and f.word(state + 0x10) == 0
            assert f.word(state + 0x14) == int(not banished)
            assert f.word(state + 0x1C) == int(banished)
            assert (0xE0878 in f.executed) == (not banished)
            assert (0xE088C in f.executed) == banished
            moved = f.word(state + (0xA80 if banished else 0x710))
            assert moved & 0x1FFF == CARD
            assert ((moved >> 13) & 1) | (((moved >> 22) & 255) << 1) == key
            cases += 1
    print(f'PASS 5G10.320: {cases} CMD56 destination commits and busy retries')



def check_battle_buffer_graveyard():
    configure_movement(native_route=True)
    native.enable(0xE0620)
    f.EXTRA_CODE_RANGES += ((0xCEF30, 0xCF23C),)
    f.ZERO_SIZES.add(20)
    f.EXTRA_ENDPOINTS.update({0xD8E90: 0, 0xFC160: 0})
    for side in (0, 1):
        for role in (0, 1):
            native.setup()
            key = 258 + side
            saved = 0x10C664 + role * 20
            other = 0x10C664 + (1 - role) * 20
            gy = f.BASE + side * 0xFAC
            f.EXTRA_WRITE_RANGES += ((0x10C664, 0x10C68C), (0x110448, 0x110450))
            f.put(0x10C5A0, side ^ role)
            f.put(0x10C5A4, 1 ^ side ^ role)
            f.put(0x10C5BC, 17)
            f.put(0x10C5C0, 18)
            f.COPY_SIZES.add(20)
            source_slot = 3
            field = gy + 0x30 + 20 * source_slot
            f.EXTRA_WRITE_RANGES += ((field, field + 20),)
            f.put(field, f.descriptor(key))
            f.u.mem_write(0x10D0C0, f.struct.pack('<4H', 0x21 | (side << 15),
                                                 source_slot, role, 0))
            f.put(0x10D8D0, 1)
            f.put(0x10D8CC, 1)
            native.call(0xCEF30, ())
            assert 0xCF194 in f.executed and not f.word(field)
            assert f.word(saved) == f.descriptor(key)
            f.put(other, f.descriptor(511 - side))
            f.put(gy + 0x14, 1)
            f.put(gy + 0x710, f.descriptor(400))
            native.call(0xCD700, (0x31 | (side << 15), 17 + role, 14, key))
            commits = []

            def capture_commit(uc, pc, size, unused):
                descriptor = uc.reg_read(UC_MIPS_REG_A0)
                commits.append((f.word(descriptor) & 8191, f.word(saved), f.word(gy + 0x14)))

            hook = f.u.hook_add(UC_HOOK_CODE, capture_commit, begin=0xE8EFC, end=0xE8EFC)
            try:
                native.drain()
            finally:
                f.u.hook_del(hook)
            assert commits == [(6092, 0, 1)], commits
            assert not f.word(saved)
            assert f.word(other) == f.descriptor(511 - side)
            assert f.word(gy + 0x14) == 2
            assert f.word(gy + 0x710) == f.descriptor(400)
            moved = f.word(gy + 0x714)
            assert moved & 8191 == f.descriptor(key) & 8191
            assert (((moved >> 22) & 255) << 1) | ((moved >> 13) & 1) == key
    print('PASS 5G10.349: 4 original field-to-buffer-to-Graveyard transfers')

def check_extension_wire_roundtrip():
    # Compare the live hand visibility payload with candidate extension tags.
    native.enable(0x49E40, 0x4DE54)
    for side in (0, 1):
        for payload in (0xA5000000 | ((side ^ 1) << 9),
                        0xA5000001 | ((side ^ 1) << 9),
                        0xE0000000 | (CARD << 10) | ((side ^ 1) << 9) | 511,
                        0xEF000000 | (CARD << 10) | ((side ^ 1) << 9) | 511,
                        0xFF020000 | ((side ^ 1) << 16) | 5,
                        0xFF000000 | ((side ^ 1) << 16) | 65535):
            for allow in (0, 1):
                native.setup()
                key = 258 + side
                native.q.field(side, 2, CARD)
                record = f.BASE + side * 0xFAC + 0x30 + 40
                f.put(record, f.descriptor(key))
                header = (0x3F << 25) | (1 << 21) | (side << 31) | (2 << 16) | CARD

                def condition(uc, args):
                    card, source, flags = f.struct.unpack('<3H', uc.mem_read(args[0], 6))
                    assert (card, (source >> 6) & 63, source & 1, flags >> 6 & 511) == (
                        CARD, 0x3F, side, key)
                    assert f.word(args[0] + 20) == payload
                    return allow

                f.EXTRA_ENDPOINTS[CONDITION] = condition
                assert native.call(0x49E40, (header, key, payload)) == allow
                assert f.word(0x10CE70) == allow
                if allow:
                    pending = bytes(f.u.mem_read(0x10C9E0, 24))
                    native.call(0x4DE54, ())
                    assert f.word(0x10CE60) == 1 and f.word(0x10CE70) == 0
                    assert bytes(f.u.mem_read(0x10CCE0, 24)) == pending
                    assert f.word(0x10CCE0 + 20) == payload
    print('PASS 5G10.511: 24 visibility and extension G1 admission and promotion cases')


def check_shared_wire_code(deferred):
    native.enable(0x49E40, 0x4DE54)
    if deferred:
        f.EXTRA_CODE_RANGES += ((0xEFEE0, 0xEFF2C),)
    for side in (0, 1):
        visibility = 0xA5000001 | ((side ^ 1) << 9)
        extension = 0xE0000000 | (CARD << 10) | ((side ^ 1) << 9) | 511
        draw_request = 0xFF020000 | ((side ^ 1) << 16) | 5
        draw_shortfall = 0xFF000000 | ((side ^ 1) << 16) | 513
        for payloads in ((visibility, extension), (extension, visibility),
                         (visibility, visibility), (draw_request, draw_shortfall),
                         (draw_shortfall, draw_request), (draw_request, draw_request)):
            native.setup()
            key = 258 + side
            native.q.field(side, 2, CARD)
            f.put(f.BASE + side * 0xFAC + 0x30 + 40, f.descriptor(key))
            header = (0x3F << 25) | (1 << 21) | (side << 31) | (2 << 16) | CARD
            observed = []

            def condition(uc, args):
                observed.append(f.word(args[0] + 20))
                return 1

            f.EXTRA_ENDPOINTS[CONDITION] = condition
            if deferred:
                f.put(0x111C7C, 1)
                f.put(0x111C60, side)
                f.put(0x10C088 + side * 4, 2)
            packets = []
            for payload in payloads:
                assert native.call(0x49E40, (header, key, payload)) == 1
                if deferred:
                    packets.extend(f.protocol_packets)
            if deferred:
                assert f.word(0x10CE70) == 0
                expected = [f.struct.pack('<HIIH', 0, header, payload, key)
                            for payload in payloads]
                assert packets == [((0x14, 0xFFFFFFFF), data) for data in expected]
                f.put(0x10C088 + side * 4, 1)
                for data in expected:
                    f.u.mem_write(0x10C6D2, data)
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    f.u.emu_start(0xEFEE0, 0xF0458, count=1000)
            assert observed == list(payloads), observed
            assert f.word(0x10CE70) == 2, (side, payloads, f.word(0x10CE70))
            pending = bytes(f.u.mem_read(0x10C9E0, 48))
            assert tuple(f.word(0x10C9E0 + 24*i + 20) for i in range(2)) == payloads
            native.call(0x4DE54, ())
            assert f.word(0x10CE60) == 2 and f.word(0x10CE70) == 0
            assert bytes(f.u.mem_read(0x10CCE0, 48)) == pending
    route = 'deferred' if deferred else 'local'
    print(f'PASS 5G10.512: 12 {route} same-owner same-code pairs survive admission and promotion')


def check_extension_deferred():
    f.EXTRA_CODE_RANGES += ((0xEFEE0, 0xEFF2C),)
    assert f.word(0x10A5D0 + 0x14 * 4) == 0xEFEE0
    for side in (0, 1):
        for payload in (0xA5000000 | ((side ^ 1) << 9),
                        0xA5000001 | ((side ^ 1) << 9),
                        0xE0000000 | (CARD << 10) | ((side ^ 1) << 9) | 511,
                        0xEF000000 | (CARD << 10) | ((side ^ 1) << 9) | 511,
                        0xFF020000 | ((side ^ 1) << 16) | 5,
                        0xFF000000 | ((side ^ 1) << 16) | 65535):
            native.setup()
            key = 258 + side
            header = (0x3F << 25) | (1 << 21) | (side << 31) | (2 << 16) | CARD
            native.q.field(side, 2, CARD)
            f.put(f.BASE + side * 0xFAC + 0x30 + 40, f.descriptor(key))
            f.EXTRA_ENDPOINTS[CONDITION] = 1
            f.put(0x111C7C, 1)
            f.put(0x111C60, side)
            f.put(0x10C088 + side * 4, 2)
            assert native.call(0x49E40, (header, key, payload)) == 1
            assert f.word(0x10CE70) == 0
            data = f.struct.pack('<HIIH', 0, header, payload, key)
            assert f.protocol_packets == [((0x14, 0xFFFFFFFF), data)]
            f.u.mem_write(0x10C6D2, data)
            f.put(0x10C088 + side * 4, 1)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.emu_start(0xEFEE0, 0xF0458, count=1000)
            assert f.word(0x10CE70) == 1
            card, source, flags = f.struct.unpack('<3H', f.u.mem_read(0x10C9E0, 6))
            assert (card, (source >> 6) & 63, source & 1, flags >> 6 & 511) == (
                CARD, 0x3F, side, key)
            assert f.word(0x10C9E0 + 20) == payload
    print('PASS 5G10.511: 12 deferred G1 visibility and extension materializations')


def check_notification_transport_boundary():
    f.EXTRA_ENDPOINTS.pop(0xA9E94, None)
    f.EXTRA_CODE_RANGES += ((0xEFCD4, 0xEFD00),)
    assert f.word(0x10A5D0 + 9 * 4) == 0xEFCD4
    for code in (0x12, 0x3F):
        for tag in (0xE0, 0xEF):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(0x111C60, 0)
            payload = (tag << 24) | (CARD << 10) | 511
            f.u.mem_write(0x10C6D2, f.struct.pack('<HI', code, payload))
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.emu_start(0xEFCD4, 0xF0458, count=1000)
            assert f.word(0x10CFB0) == 1
            assert f.u.mem_read(0x10CFB8, 1) == bytes([code])
            assert f.word(0x10CFD8) == payload
    print('PASS 5G10.448: four original command 9 notification boundary cases')


def check_token_removal_commit():
    configure_movement(native_route=True)
    f.EXTRA_ENDPOINTS.update({0xFC160:1,0xC0B88:0})
    f.EXTRA_CODE_RANGES += ((0xE9E0C,0xE9ED8),(0xD9390,0xD9404),(0xDF624,0xDF6D0))
    for side in (0,1):
        for slot in (0,4):
            for requested,flags,destination in ((11,0,16),(13,0,16),(14,0,16),(11,2,11),(13,2,13),(14,2,14),(15,2,15)):
                for replace in (False,True):
                    native.setup()
                    native.q.field(side,slot,5115)
                    f.EXTRA_WRITE_RANGES += ((0x110448,0x110450),)
                    state=f.BASE+side*0xFAC
                    field=state+0x30+20*slot
                    key=136+side
                    f.put(field,(f.descriptor(key)&~8191)|5115)
                    f.put(state+0x0C,0)
                    f.put(state+0x10,0)
                    f.put(state+0x14,0)
                    f.put(state+0x710,0)
                    f.put(state+0x1C,0)
                    f.put(state+0xA80,0)
                    assert native.call(0xC9564,(side,slot,0x100|requested,flags))==1
                    assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))==(
                        0x31|side<<15,slot,destination,key)
                    assert f.word(field)&8191==5115
                    if replace:
                        f.put(field,(f.descriptor(key+2)&~8191)|5115)
                    commit_sites=[]
                    def capture_deck_site(uc,pc,size,data):
                        commit_sites.append(pc)
                    hooks=[f.u.hook_add(UC_HOOK_CODE,capture_deck_site,begin=site,end=site)
                           for site in (0xE0858,0xE0868)]
                    try:
                        native.drain()
                    finally:
                        for hook in hooks:
                            f.u.hook_del(hook)
                    assert f.word(field)&8191==0
                    assert f.word(state+0x0C)==0
                    kept_in_deck=requested==13 and flags==2
                    assert f.word(state+0x10)==int(kept_in_deck)
                    assert commit_sites==([0xE0868] if kept_in_deck else [])
                    if kept_in_deck:
                        descriptor=f.word(state+0x3A0)
                        assert descriptor&8191==5115
                        assert ((descriptor>>22)&255)*2+((descriptor>>13)&1)==key+2*replace
                    assert f.word(state+0x14)==f.word(state+0x710)==0
                    assert f.word(state+0x1C)==f.word(state+0xA80)==0
    print('PASS 5G10.582: retained token reaches the existing ADDED_TO_DECK hook with its serial')


def check_graveyard_recycle_command():
    configure_movement(native_route=True)
    f.EXTRA_CODE_RANGES += ((0xD680C,0xD6A4C),(0xDF624,0xDF794))
    f.EXTRA_ENDPOINTS.update({0xFC1C8:0,0xFC160:0})
    for side in (0,1):
        for count,fusion in ((0,0),(2,0),(2,1)):
            native.setup()
            f.EXTRA_ENDPOINTS[0xFC1C8]=fusion
            state=f.BASE+side*0xFAC
            recent=(f.descriptor(258+side)&~8191)|6092
            earlier=(f.descriptor(300+side)&~8191)|6092
            f.put(state+0x14,count)
            f.put(state+0x10,0)
            f.put(state+0x18,0)
            f.put(state+0x710,earlier)
            f.put(state+0x714,recent)
            f.u.mem_write(0x10D0C0,f.struct.pack('<4H',0x5A|side<<15,1,0,0))
            f.put(0x10D8CC,1)
            f.put(0x10D8D0,0)
            boundaries=[]
            def capture_gy_boundary(uc,pc,size,data):
                boundaries.append((pc,f.word(state+0x14),
                                   f.word(state+0x10),f.word(state+0x18),
                                   f.word(0x10D8D8)))
            hooks=[f.u.hook_add(UC_HOOK_CODE,capture_gy_boundary,begin=site,end=site)
                   for site in (0xD69B4,0xD69BC,0xD69DC)]
            try:
                native.call(0xCD8C4,())
            finally:
                for hook in hooks:
                    f.u.hook_del(hook)
            assert boundaries==([
                (0xD69B4,2,0,0,recent),(0xD69BC,1,0,0,recent),
                (0xD69DC,1,0,0,recent),
            ] if count else [])
            assert (0xD69DC in f.executed)==bool(count)
            assert f.word(state+0x14)==max(0,count-1)
            assert f.word(state+0x10)==int(bool(count) and not fusion)
            assert f.word(state+0x18)==fusion
            if count:
                assert f.word(state+0x710)==earlier
                assert f.word(state+(0x620 if fusion else 0x3A0))==recent
                assert (0xE0840 in f.executed)==bool(fusion)
                assert (0xE0868 in f.executed)==(not fusion)
    print('PASS 5G10.590: CMD 0x5A commits Graveyard departure before destination insertion')


def check_field_clear_boundary():
    configure_movement(native_route=True)
    for side in (0, 1):
        for slot in (0, 4, 5, 10):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x110448, 0x110450),)
            field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
            descriptor = f.descriptor(258 + side)
            native.q.field(side, slot, CARD)
            f.put(field, descriptor)
            seen = []

            def sample(uc, pc, size, unused):
                seen.append((pc, uc.reg_read(UC_MIPS_REG_A0), f.word(field)))

            hooks = [f.u.hook_add(UC_HOOK_CODE, sample, begin=pc, end=pc)
                     for pc in (0xE0620, 0xE07B0)]
            try:
                native.call(0xE0650, (side, slot, 0))
            finally:
                for hook in hooks:
                    f.u.hook_del(hook)
            assert seen[0] == (0xE0620, field, descriptor), seen
            assert seen[1][0] == 0xE07B0 and seen[1][2] == 0, seen
            assert len(seen) == 2 and 0xE07A8 in f.executed
            assert bytes(f.u.mem_read(field, 20)) == bytes(20)
    print('PASS field clear: eight Monster and Spell/Trap slot boundaries, both sides')


if __name__ == '__main__':
    run(CODE, tagged=False)
    run(0x1C, tagged=True)
    run(0x1C, tagged=True, flags=0)
    check_graveyard_append()
    check_deck_mill_append()
    check_deck_mill_destination()
    check_battle_buffer_graveyard()
    check_extension_wire_roundtrip()
    check_shared_wire_code(deferred=False)
    check_shared_wire_code(deferred=True)
    check_extension_deferred()
    check_notification_transport_boundary()
    check_token_removal_commit()
    check_graveyard_recycle_command()
    check_field_clear_boundary()
