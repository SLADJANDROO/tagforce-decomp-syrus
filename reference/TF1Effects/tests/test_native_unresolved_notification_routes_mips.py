#!/usr/bin/env python3
"""Resolve two dynamic publishers and contrast summon-attempt eligibility."""
from unicorn.mips_const import (UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2, UC_MIPS_REG_S3,
                               UC_MIPS_REG_S4, UC_MIPS_REG_S5, UC_MIPS_REG_S6, UC_MIPS_REG_S7)
from test_native_attack_group0_matcher_mips import f, native

RECORD = 0x201400


def reset():
    native.setup()
    f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
    f.u.mem_write(0x10CFA8, bytes(0xC4))
    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)


def execute(start, stop):
    f.u.emu_start(start, stop, count=1000)
    assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop, stop - 4)


def check_notification(code, payload):
    assert f.word(0x10CFB0) == 1
    assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([code])
    assert f.word(0x10CFD8) == payload
    assert f.word(0x10CE70) == 0


def run():
    f.EXTRA_CODE_RANGES += ((0xC3210, 0xC3224), (0xC36D0, 0xC36DC),
                            (0x20844, 0x208B8), (0x211E4, 0x211F0),
                            (0xA9E94, 0xAA018), (0xAA0C0, 0xAA62C))
    f.EXTRA_ENDPOINTS[0xFC168] = 0
    for side in (0, 1):
        for discard in (0, 1):
            reset()
            payload = 258 + side
            f.put(f.STACK + 60, payload)
            f.u.reg_write(UC_MIPS_REG_S4, discard)
            execute(0xC3210, 0xC3224)
            code = 0x1D if discard else 0x1E
            assert f.u.reg_read(UC_MIPS_REG_S7) == code
            execute(0xC36D0, 0xC36DC)
            check_notification(code, payload)
            assert native.call(0xAA0C0, (side, 4948)) == discard

    for mode, flags, expected in ((1, 0x20, 6), (1, 0, 9), (2, 0, 7), (0, 0, 8)):
        reset()
        f.u.mem_write(0x10D0BB, bytes([mode]))
        f.u.mem_write(RECORD, bytes([flags]))
        f.u.reg_write(UC_MIPS_REG_S1, RECORD)
        f.put(f.STACK + 60, 511)
        execute(0x20844, 0x208B8)
        assert f.u.reg_read(UC_MIPS_REG_S4) == expected
        execute(0x211E4, 0x211F0)
        check_notification(expected, 511)

    for code in (0x1F, 0x20, 0x21):
        reset()
        native.call(0xA9E94, (code, 258))
        check_notification(code, 258)
        assert native.call(0xAA0C0, (0, 6092)) == 1
        assert f.word(0x10CE70) == 0
    print('PASS 5G10.243: 4 discard/movement, 4 summon-result and 3 attempt-filter cases')


def check_discard_packet_provenance():
    f.EXTRA_CODE_RANGES += ((0xC327C, 0xC33E8),)
    cases = 0
    for side in (0, 1):
        for key in (258, 511):
            for destination, flags, expected in ((14, 0, 0x3F), (15, 0, 0x33),
                                                 (14, 0x1000, 0x46), (15, 0x1000, 0x46)):
                observed = []
                for discard in (0, 1):
                    reset()
                    f.put(RECORD, f.descriptor(key))
                    f.put(f.STACK + 60, 0)
                    for reg, value in ((UC_MIPS_REG_S0, RECORD), (UC_MIPS_REG_S1, side),
                                       (UC_MIPS_REG_S2, flags), (UC_MIPS_REG_S4, discard),
                                       (UC_MIPS_REG_S5, destination), (UC_MIPS_REG_S6, side)):
                        f.u.reg_write(reg, value)
                    execute(0xC3210, 0xC3224)
                    f.calls.clear()
                    execute(0xC327C, 0xC33E8)
                    packets = [args for pc, args in f.calls if pc == 0xCD700]
                    assert len(packets) == 1 and packets[0][0]&0x7FFF==expected, packets
                    payload = f.word(f.STACK+60)
                    assert payload&511==key and (payload>>9)&1==side
                    assert (payload>>12)&15==destination
                    observed.append((packets[0],payload))
                    execute(0xC36D0, 0xC36DC)
                    check_notification(0x1D if discard else 0x1E,payload)
                assert observed[0]==observed[1], observed
                cases += 1
    print(f'PASS 5G10.277: {cases} identical FIFO packet contrasts for discard and movement')


def check_summon_result_identity(mode, flags, code, classify=0, variant=0):
    f.EXTRA_CODE_RANGES += ((0x206B4, 0x20844),)
    f.EXTRA_ENDPOINTS.update({0xFC168: classify, 0xFC1D8: variant})
    for side in (0, 1):
        for slot, key in ((0, 258), (4, 511)):
            reset()
            field = f.BASE + side * 0xFAC + 0x30 + slot * 20
            f.put(field, f.descriptor(key))
            f.u.mem_write(RECORD, bytes([side | slot << 1 | flags]) + bytes(15))
            f.u.mem_write(0x10D0BB, bytes([mode]))
            f.put(f.STACK + 60, 0)
            f.u.reg_write(UC_MIPS_REG_S1, RECORD)
            f.u.reg_write(f.UC_MIPS_REG_A0, side | slot << 1)
            execute(0x206B4, 0x20844)
            execute(0x20844, 0x208B8)
            payload = f.word(f.STACK + 60)
            assert payload & 0xBFFF == key | side << 9 | slot << 10
            execute(0x211E4, 0x211F0)
            check_notification(code, payload)
    print(f'PASS four physical summon-result publication cases for code {code:#04x}')


def check_special_result_origin_loss():
    native.enable(0x1D54C)
    f.EXTRA_CODE_RANGES += ((0x206B4, 0x208B8), (0x211E4, 0x211F0), (0xA9E94, 0xAA018))
    for side in (0, 1):
        for key in (258, 511):
            payloads = {}
            for source_id in (0, 4837, 5496, 5738, 6644, 6802):
                reset()
                slot = 2
                field = f.BASE + side * 0xFAC + 0x30 + slot * 20
                f.put(field, f.descriptor(key))
                f.u.mem_write(RECORD, f.struct.pack('<IHH8x', side | slot << 1, 5, source_id))
                f.u.mem_write(0x10D0BB, b'\x03')
                f.put(0x10D0A8, 5)
                f.put(f.STACK + 60, 0)
                f.u.reg_write(UC_MIPS_REG_S1, RECORD)
                f.u.reg_write(f.UC_MIPS_REG_A0, side | slot << 1)
                execute(0x206B4, 0x20844)
                execute(0x20844, 0x208B8)
                payload = f.word(f.STACK + 60)
                assert (payload >> 16) & 1 == int(source_id not in (0, 4837))
                execute(0x211E4, 0x211F0)
                check_notification(8, payload)
                payloads[source_id] = payload
            assert payloads[0] == payloads[4837]
            assert len(set(payloads.values())) == 2
    print('PASS 5G10.460: 24 Special-result origin projection cases and payload collisions')


def check_mode_two_command_variant():
    f.EXTRA_CODE_RANGES += ((0x1EB40, 0x1EBBC), (0x2088C, 0x208BC))
    f.NATIVE_HELPERS.discard(0xCD700)
    f.EXTRA_ENDPOINTS[0xCD700] = 1
    for side in (0, 1):
        for first, second, variant in ((0, 0, 1), (1, 0, 1), (1, 1, 2)):
            reset()
            card, slot = 6310, 4
            f.put(RECORD, (card << 8) | (slot << 1) | side)
            f.u.reg_write(UC_MIPS_REG_S0, RECORD)
            f.u.reg_write(UC_MIPS_REG_S5, card)

            def classifier(result):
                def query(uc, args):
                    assert args[0] == card
                    return result
                return query

            f.EXTRA_ENDPOINTS[0xFC168] = classifier(first)
            f.EXTRA_ENDPOINTS[0xFC1D8] = classifier(second)
            f.calls.clear()
            execute(0x1EB40, 0x1EBBC)
            assert [args for pc, args in f.calls if pc == 0xCD700] == [
                (0x2C | side << 15, card, slot, variant)]
            f.u.reg_write(f.UC_MIPS_REG_A0, card)
            f.calls.clear()
            execute(0x2088C, 0x208B8)
            assert f.u.reg_read(UC_MIPS_REG_S4) == (8 if variant == 2 else 7)
            assert sum(pc == 0xFC1D8 for pc, _ in f.calls) == first
    print('PASS 5G10.454: six native mode-2 command and result classifier contrasts')


def check_mode_two_consumer():
    native.enable(0xCC240)
    f.EXTRA_CODE_RANGES += ((0xCC240, 0xCC428),)
    f.EXTRA_ENDPOINTS[0xF7588] = 0
    for side in (0, 1):
        for variant in (1, 2):
            for busy in (0, 1):
                reset()
                f.EXTRA_WRITE_RANGES += ((0x10D8CC, 0x10D8D4),)
                slot = 4
                f.u.mem_write(0x10D0C0, f.struct.pack(
                    '<4H', 0x2C | side << 15, 6310, slot, variant))
                f.put(0x10D8CC, 0x2C)
                f.put(0x10D8D0, 1)
                f.EXTRA_ENDPOINTS[0xF75D0] = busy
                f.calls.clear()
                native.call(0xCC240, ())
                queued = [args for pc, args in f.calls if pc == 0xF7588]
                if busy:
                    assert not queued and f.word(0x10D8D0) == 1
                    continue
                expected = (0x34, side | slot << 1, 0, 0) if variant == 2 else (
                    0x33, side, slot, 0)
                assert queued == [expected], queued
                assert f.word(0x10D8D0) == 2
                f.calls.clear()
                native.call(0xCC240, ())
                assert [args[0] for pc, args in f.calls if pc == 0xF75D0] == [expected[0]]
                assert f.word(0x10D8CC) == 0
    print('PASS 5G10.455: eight native mode-2 consumer contrasts with busy and release')


def check_mode_two_shared_collector():
    from unicorn import UC_HOOK_CODE

    native.enable(0xB97F4)
    f.EXTRA_CODE_RANGES += ((0x1ED2C, 0x1ED74), (0x1F300, 0x1F324),
                            (0xB97F4, 0xB9924))
    for side in (0, 1):
        for special in (0, 1):
            for busy in (0, 1):
                reset()
                slot = 4
                f.put(RECORD, (6310 << 8) | (slot << 1) | side)
                f.u.reg_write(UC_MIPS_REG_S0, RECORD)
                f.u.reg_write(UC_MIPS_REG_S5, 6310)
                f.EXTRA_ENDPOINTS.update({
                    0x66700: busy, 0xC0B88: 0, 0xFC168: special,
                    0xFC1D8: special, 0x49E40: 1,
                    0xE0A38: lambda uc, args: int(args[1] == slot and args[2] == 4172),
                })
                f.NATIVE_HELPERS.difference_update((0x66700, 0xC0B88, 0x49E40, 0xE0A38))
                f.calls.clear()
                execute(0x1EB40, 0x1EBBC)
                assert [args for pc, args in f.calls if pc == 0xCD700] == [
                    (0x2C | side << 15, 6310, slot, 1 + special)]
                f.calls.clear()
                stop = f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(),
                                    begin=0x1F300, end=0x1F300)
                f.u.emu_start(0x1ED2C, 0x1ED74, count=1000)
                f.u.hook_del(stop)
                expected_pcs = (0x1F300,) if busy else (0x1ED70, 0x1ED74)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in expected_pcs
                relevant = [(pc, args[:3] if pc == 0x49E40 else args) for pc, args in f.calls
                            if pc in (0xC0B88, 0xFC168, 0xFC1D8, 0x49E40)]
                assert relevant == ([] if busy else [
                    (0xC0B88, (side, slot, 21, 1)),
                    (0x49E40, (((1-side) << 31) | (slot << 16) | 0x20104C, 0, 0)),
                ]), relevant
    print('PASS 5G10.456: shared native collector and busy gate for both mode-2 variants')


def check_normal_collector_action_identity():
    native.enable(0xB97F4)
    f.EXTRA_CODE_RANGES += ((0x1E440, 0x1E464), (0xB97F4, 0xB9924))
    f.NATIVE_HELPERS.difference_update((0x49E40, 0xE0A38))
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for live_key in (258, 511):
            reset()
            slot = 4
            action = side | (slot << 1) | 0x20 | (6092 << 8) | (258 << 23)
            f.put(native.ACTION, action)
            f.u.reg_write(UC_MIPS_REG_S0, native.ACTION)
            f.put(f.BASE + side * 0xFAC + 0x30 + slot * 20, f.descriptor(live_key))
            f.EXTRA_ENDPOINTS[0xE0A38] = lambda uc, args: int(args[1:3] == (slot, 4172))
            f.calls.clear()
            execute(0x1E440, 0x1E464)
            expected = ((1 - side) << 31) | (slot << 16) | 0x20104C
            assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == [(expected, 0, 0)]
            assert f.word(native.ACTION) == action
    print('PASS 5G10.486: original Normal collector is independent of the action serial match')


def check_special_final_stage_overlap():
    native.enable(0x1F324)
    from unicorn import UC_HOOK_CODE

    f.EXTRA_CODE_RANGES += ((0x1F324, 0x1F380), (0x200A0, 0x200D0),
                            (0x20680, 0x206B4))
    f.NATIVE_HELPERS.discard(0x49E40)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for admitted in (0, 1):
        reset()
        f.EXTRA_WRITE_RANGES += ((0x10D0BC, 0x10D0BD),)
        f.u.mem_write(0x10D0BB, b'\x03\x09')
        f.put(f.STACK + 12, f.STOP)
        f.put(f.STACK + 8, 0)
        f.calls.clear()
        execute(0x200A0 if admitted else 0x200A8, f.STOP)
        assert f.u.mem_read(0x10D0BC, 1) == b'\x0a'
        assert sum(pc == 0x49E40 for pc, args in f.calls) == admitted
        f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
        stop = f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(),
                            begin=0x206B0, end=0x206B0)
        f.u.emu_start(0x20680, f.STOP, count=100)
        f.u.hook_del(stop)
        assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x206B0
        assert f.u.reg_read(f.UC_MIPS_REG_V0) == 1
    native.enable(0x200D0)
    f.EXTRA_CODE_RANGES += ((0x200D0, 0x20104), (0x20494, 0x20530))
    f.EXTRA_ENDPOINTS[0xC05F8] = 0
    for source_id in (6310, 6510):
        reset()
        f.u.mem_write(0x10D0BB, b'\x04\x0a')
        f.put(0x10D0A4, source_id << 8)
        stop = f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(),
                            begin=0x206B0, end=0x206B0)
        f.calls.clear()
        f.executed.clear()
        f.u.emu_start(0x20698, f.STOP, count=400)
        f.u.hook_del(stop)
        assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x206B0
        assert (0x20494 in f.executed)
        assert f.u.reg_read(f.UC_MIPS_REG_V0) == 1
        assert sum(pc == 0xC05F8 for pc, args in f.calls) == int(source_id == 6510)
    print('PASS 5G10.452: mode 4 reaches the same result with and without follow-up')
    print('PASS 5G10.450: Special result route reached with and without the earlier request')


def check_forced_request():
    f.EXTRA_ENDPOINTS[0xC0B88] = 0
    f.EXTRA_CODE_RANGES += ((0x8BAD4, 0x8BB28), (0x4A418, 0x4A42C))
    for side in (0, 1):
        for slot, key in ((5, 258), (9, 511)):
            reset()
            field = f.BASE + side * 0xFAC + 0x30 + slot * 20
            f.put(field, f.descriptor(key))
            for register, value in ((UC_MIPS_REG_S0, 5799), (UC_MIPS_REG_S1, slot),
                                    (UC_MIPS_REG_S2, side), (UC_MIPS_REG_S3, field + 1),
                                    (UC_MIPS_REG_S4, field + 2)):
                f.u.reg_write(register, value)
            execute(0x8BAD4, 0x8BB28)
            assert f.word(0x10CE70) == 1 and f.word(0x10CE60) == 0
            card, source, flags = f.struct.unpack('<3H', f.u.mem_read(0x10C9E0, 6))
            assert (card, source, flags >> 6) == (5799, side | slot << 1 | 0x22 << 6, key)
            assert f.word(0x10C9E0 + 20) == 0
    print('PASS 5G10.312: 4 native forced request and pending-copy cases')


def check_proxy_request():
    f.EXTRA_CODE_RANGES += ((0x31880, 0x318F4), (0x6E4B0, 0x6E5AC))
    native.enable(0x49E40, 0x48D74)
    f.EXTRA_ENDPOINTS.update({0xC17DC: 0, 0xC0B88: 0})
    cases = 0
    for side in (0, 1):
        for key in (258, 511):
            for deck_size in (1, 2):
                reset()
                f.put(f.BASE + side * 0xFAC + 0x10, deck_size)
                expected = int(deck_size >= 2)
                assert native.call(0x31880, (side, 0x1567, key)) == expected
                assert f.word(0x10CE70) == expected
                assert [args for pc, args in f.calls if pc == 0xC17DC] == (
                    [(side, 11, 6660, key)] if expected else [])
                if expected:
                    card, source, flags = f.struct.unpack('<3H', f.u.mem_read(0x10C9E0, 6))
                    assert (card, source, flags >> 6) == (0x1567, 0x28DC | side, key)
                    assert f.word(0x10C9E0 + 20) == 0
                cases += 1
    print(f'PASS 5G10.313: {cases} original proxy request and feasibility cases')


def check_proxy_resolve():
    f.EXTRA_CODE_RANGES += ((0x79EA0, 0x7A264),)
    f.EXTRA_ENDPOINTS[0xBEBFC] = 0
    cases = 0
    for side in (0, 1):
        for key in (258, 511):
            for hand_size in (0, 2):
                reset()
                state = f.BASE + side * 0xFAC
                f.put(state + 0x10, 2)
                f.put(state + 0x0C, hand_size)
                assert native.call(0x31880, (side, 0x1567, key)) == 1
                pending = bytes(f.u.mem_read(0x10C9E0, 24))
                assert native.call(0x4DE54, ()) == 1
                assert f.word(0x10CE70) == 0 and f.word(0x10CE60) == 1
                assert bytes(f.u.mem_read(0x10CCE0, 24)) == pending
                f.put(0x10CF78, 0)
                f.put(0x10CF80, 1)
                f.put(0x10CF84, 6)
                assert native.call(0x4E0A0, ()) == 1
                assert {0x4D200, 0x49744, 0x48DD0, 0x79EA0}.issubset(f.executed)
                assert f.word(0x10CF84) == 7 and f.word(0x10CF88) == 0
                commands = [args[:2] for pc, args in f.calls if pc == 0xBEBFC]
                assert commands == ([(side, 2)] if hand_size == 0 else [])
                assert bytes(f.u.mem_read(0x10CCE0, 24)) == pending
                cases += 1
    print(f'PASS 5G10.315: {cases} proxy admission, promotion and resolver cases')


def check_mode_two_scheduler_handoff(low_keys=False):
    from unicorn import UC_HOOK_CODE

    native.enable(0x1E9EC, 0x49E40)
    f.EXTRA_CODE_RANGES += ((0x4827C, 0x483C4), (0x1E9EC, 0x1EA24),
                            (0x1F2FC, 0x1F324), (0xA9E94, 0xAA018), (0x2183C, 0x219D8))
    for side in (0, 1):
        for code in (7, 8):
            reset()
            f.EXTRA_WRITE_RANGES += ((0x111C84, 0x111C88), (0x10D0BA, 0x10D0BD))
            f.EXTRA_ENDPOINTS.update({pc: 0 for pc in (
                0x45BFC, 0x48AEC, 0x2D808, 0x48D14, 0x47D40, 0x481E0,
                0xE0A38, 0xE0B38, 0xC0B88, 0xEEE90, 0xB91F4, 0xE7E74, 0xEF8DC,
            )})
            f.EXTRA_ENDPOINTS.update({0xFC168: int(code == 8), 0xFC1D8: int(code == 8)})
            f.put(f.BASE + side * 0xFAC + 0x30 + 2 * 20, f.descriptor(258))
            native.call(0x2183C, (side, 2))
            action = f.word(native.ACTION)
            assert (action & 1, (action >> 1) & 15, (action >> 8) & 8191, action >> 23) == (
                side, 2, 6092, 258)
            assert f.u.mem_read(0x10D0BB, 1)[0] & 7 == 2
            f.u.mem_write(0x10D0BA, b'\x40')
            f.u.mem_write(0x10D0BC, b'\x0a')
            assert native.call(0x4827C, ()) == 0
            assert 0x211E8 in f.executed
            assert 0x48340 not in f.executed
            assert f.u.mem_read(0x10CFB8, 1) == bytes([code])
            assert f.word(0x10CFD8) & 0x3FFF == 258 | (side << 9) | (2 << 10)
            assert f.word(native.ACTION) == action
            f.EXTRA_ENDPOINTS[0xBCCF4] = 0
            # Two physical copies subscribe to the same result.
            payload = 0xA5000000 | (6092 << 10) | (side << 9) | 258
            observers = ((side, 0, 510), (1 - side, 4, 511))
            if low_keys:
                observers = ((side, 0, 0), (side, 4, 1))
                f.u.mem_write(0x110458, bytes(512 * 4))
                f.put(0x110458, 6092)
                f.put(0x11045C, 6092)
            for player, slot, key in observers:
                header = (code << 25) | 0x00200000 | (player << 31) | (slot << 16) | 6092
                wire_key = (key | 0x200) if low_keys else key
                admissions = []

                def capture_admission(uc, pc, size, data):
                    context = uc.reg_read(f.UC_MIPS_REG_A0)
                    admissions.append((f.word(context + 4) >> 6 & 511, f.word(context + 20)))

                handle = f.u.hook_add(UC_HOOK_CODE, capture_admission, begin=0x654B0, end=0x654B0)
                try:
                    assert native.call(0x49E40, (header, wire_key, payload)) == 1
                finally:
                    f.u.hook_del(handle)
                assert admissions == [(key, payload)]
                assert 0xDEDA4 not in f.executed
            assert f.word(0x10CE70) == len(observers)
            pending = bytes(f.u.mem_read(0x10C9E0, 24 * len(observers)))
            f.EXTRA_ENDPOINTS[0xBCCF4] = 1
            assert native.call(0x4827C, ()) == 0
            assert 0x4E108 not in f.executed and f.word(0x10CE70) == len(observers)
            assert bytes(f.u.mem_read(0x10C9E0, len(pending))) == pending
            f.EXTRA_ENDPOINTS[0xBCCF4] = 0
            assert native.call(0x4827C, ()) == 0
            assert 0x4E108 in f.executed
            assert f.word(0x10CE70) == 0
            rows = bytes(f.u.mem_read(0x10CCE0, len(pending)))
            assert rows == pending
            for index, (player, slot, key) in enumerate(observers):
                row = rows[index * 24:(index + 1) * 24]
                observer_id, source, serial = f.struct.unpack_from('<3H', row)
                assert (observer_id, source & 1, (source >> 1) & 31) == (6092, player, slot)
                assert (source >> 6) & 63 == code
                assert (serial >> 6) & 511 == key
                assert f.struct.unpack_from('<I', row, 20)[0] == payload
    if low_keys:
        print('PASS 5G10.473: encoded keys 0 and 1 survive Flip/Special admission and promotion')
    else:
        print('PASS 5G10.459: mode-2 results retain and promote both physical observers in order')


if __name__ == '__main__':
    check_special_result_origin_loss()
    f.NATIVE_HELPERS.discard(0x1D54C)
    run()
    check_discard_packet_provenance()
    check_summon_result_identity(1, 0, 9)
    check_summon_result_identity(0, 0, 8)
    check_summon_result_identity(4, 0, 8)
    check_summon_result_identity(2, 0, 7, classify=1)
    check_summon_result_identity(2, 0, 8, classify=1, variant=1)
    check_forced_request()
    check_proxy_request()
    check_proxy_resolve()
    check_special_final_stage_overlap()
    check_mode_two_command_variant()
    check_mode_two_consumer()
    check_mode_two_shared_collector()
    check_normal_collector_action_identity()
    check_mode_two_scheduler_handoff()
    check_mode_two_scheduler_handoff(low_keys=True)
