#!/usr/bin/env python3
"""Exercise the original attack branch from effective ID to G1 queue arguments."""
import native_after_move_cases as native

f = native.f
ENTRY = 0x34528
END = 0x34660


def run():
    f.EXTRA_CODE_RANGES += ((ENTRY, END),)
    native.enable(0xDF3F0)
    cases = 0
    for owner in (0, 1):
        for slot in range(5):
            for key in (258, 511):
                for card_id in (6092, 6484, 5452, 5517):
                    for battle_flag in (0, 1, 2):
                        native.setup()
                        native.q.field(owner, slot, card_id)
                        field = f.BASE + owner * 0xFAC + 0x30 + slot * 20
                        f.put(field, (f.descriptor(key) & ~8191) | card_id)
                        f.put(0x10C5BC, slot)
                        f.put(0x10C5B8, battle_flag)
                        f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                        f.u.reg_write(f.UC_MIPS_REG_S1, owner)
                        f.calls.clear()
                        f.executed.clear()
                        f.u.emu_start(ENTRY, END, count=400)
                        assert f.u.reg_read(f.UC_MIPS_REG_PC) == END
                        assert 0xDF3F0 in f.executed
                        queued = card_id in (6484, 5452) or (card_id == 5517 and battle_flag == 0)
                        expected = (0x24200000 | owner << 31 | slot << 16 | card_id,
                                    key, int(battle_flag == 0))
                        assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                            [expected] if queued else [])
                        cases += 1
    print(f'PASS 5G10.218: {cases} original attack G1 producer cases')


def check_defender_request():
    entry, end = 0x33FF0, 0x34878
    f.EXTRA_CODE_RANGES += ((entry, end),)
    f.EXTRA_ENDPOINTS.update({0xA9E94: 0, 0x3259C: 0, 0xC0A94: 0})
    assert (f.word(0x34758), f.word(0x34870)) == (0x0C012790, 0x0C02A7A5)
    for defender in (0, 1):
        for slot in (0, 4):
            for card in (0, 6776, 6484):
                for bypass in (0, 1):
                    native.setup()
                    f.put(0x111CA0,3)
                    f.put(0x10C5A0,defender^1)
                    f.put(0x10C5A4,defender)
                    f.put(0x10C5A8, bypass)
                    f.put(0x10C5C0, slot)
                    f.put(0x10C5B8, 0)
                    key = 258 + slot
                    field = f.BASE + defender * 0xFAC + 0x30 + slot * 20
                    if card:
                        native.q.field(defender, slot, card)
                        f.put(field, (f.descriptor(key) & ~8191) | card)
                    descriptor = f.word(field)
                    f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                    f.u.reg_write(f.UC_MIPS_REG_A0, defender^1)
                    f.calls.clear()
                    f.u.emu_start(entry, end, count=1600)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) in (end-4,end), hex(f.u.reg_read(f.UC_MIPS_REG_PC))
                    assert f.word(0x10C5A4) == defender and f.word(0x10C5C0) == slot
                    assert f.word(field) == descriptor
                    assert [args[:2] for pc,args in f.calls if pc==0xA9E94] == [(0x12,1)]
                    requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
                    assert requests == ([(0x24200000 | defender << 31 | slot << 16 | card,
                                          key, 1)] if card == 6776 and not bypass else [])
    print('PASS 5G10.521: 24 frame-to-publication defender identity and bypass cases')


def check_direct_attack_setup():
    entry, end = 0xCE6A4, 0xCE728
    f.EXTRA_CODE_RANGES += ((entry, end), (0x33900, 0x33948), (0x339E4, 0x339F8))
    f.NATIVE_HELPERS.discard(0xCD700)
    assert f.word(0x10A21C + 0x1A * 4) == 0xCDA9C
    assert (f.word(0xCDA9C), f.word(0xCDAA0)) == (0x0C0339A9, 0)
    for attacker in (0, 1):
        for slot in (0, 4):
            for bypass in (0, 1, 2):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10C5A0, 0x10C5C4),)
                f.put(0x10C5BC, slot)
                f.put(0x10C5C0, 4)
                f.put(0x10C5A8, bypass)
                f.u.reg_write(f.UC_MIPS_REG_S1, attacker)
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.calls.clear()
                stop = 0x33948 if bypass else 0x339F4
                f.u.emu_start(0x33900, stop, count=100)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
                packets = [args for pc,args in f.calls if pc==0xCD700]
                if not bypass:
                    assert not packets and f.word(0x10C5C0)==4
                    continue
                assert packets == [(0x1A | attacker << 15, slot, 1, 0)]
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *packets[0]))
                f.put(0x10D8D0, 0)
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.emu_start(entry, end, count=100)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (end-4,end)
                assert tuple(f.word(addr) for addr in (0x10C5A0,0x10C5A4,0x10C5A8,0x10C5BC,0x10C5C0)) == (
                    attacker, attacker ^ 1, 1, slot, 5)
                f.put(0x111CA0,3)
                f.put(0x10C5B8,0)
                f.u.reg_write(f.UC_MIPS_REG_A0,attacker)
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.calls.clear()
                f.u.emu_start(0x33FF0,0x34878,count=1600)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x34878
                assert [args[:2] for pc,args in f.calls if pc==0xA9E94]==[(0x12,1)]
                assert (f.word(0x10C5A8),f.word(0x10C5C0))==(1,5)
    print('PASS 5G10.523: direct selection normalizes stale defender and bypass values on both sides')


def check_temporary_battle_coordinates():
    # Bound these to the native save, temporary write and restoration blocks.
    regions = ((0x869C,0x8730),(0x8840,0x8878),(0x8EC4,0x8F50))
    f.EXTRA_CODE_RANGES += regions
    for side in (0,1):
        for bypass in (0,1,2):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10C5A0,0x10C5CC),)
            before = (side,side^1,7,8,9,10,11,12,13,14,15)
            for i,value in enumerate(before):
                f.put(0x10C5A0+i*4,value)
            def run_block(region):
                start,stop=region
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.u.emu_start(start,stop,count=200)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
            run_block(regions[0])
            assert tuple(f.word(f.STACK+64+i*4) for i in range(len(before)))==before
            candidate=f.STACK+256
            f.put(candidate,bypass)
            for reg,value in ((f.UC_MIPS_REG_S2,candidate),(f.UC_MIPS_REG_S5,side^1),
                              (f.UC_MIPS_REG_S4,4),(f.UC_MIPS_REG_S3,5)):
                f.u.reg_write(reg,value)
            run_block(regions[1])
            assert tuple(f.word(addr) for addr in (0x10C5A0,0x10C5A4,0x10C5A8,0x10C5BC,0x10C5C0))==(
                side^1,side,bypass,4,5)
            run_block(regions[2])
            assert tuple(f.word(0x10C5A0+i*4) for i in range(len(before)))==before
    print('PASS 5G10.524: six temporary battle coordinate save/write/restore cases')


def check_cached_attack_selection():
    entry, success, failure = 0x33720, 0x33AA0, 0x3376C
    f.EXTRA_CODE_RANGES += ((entry,failure),)
    for side in (0,1):
        for cached_bypass in (0,1,2):
            for accepted in (0,1):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10C5A0,0x10C5C4),(0x111CA0,0x111CA4))
                f.EXTRA_ENDPOINTS[0xA9C0]=accepted
                f.put(0x10C580,cached_bypass)
                f.put(0x10C58C,3)
                f.put(0x10C5A8,0)
                f.put(0x10C5BC,4)
                f.put(0x10C5C0,1)
                f.put(0x111CA0,7)
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.u.reg_write(f.UC_MIPS_REG_S1,side)
                f.calls.clear()
                stop=success if accepted else failure
                f.u.emu_start(entry,stop,count=100)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
                assert [args[:2] for pc,args in f.calls if pc==0xA9C0]==[(side,4)]
                assert tuple(f.word(addr) for addr in (0x10C5A8,0x10C5C0,0x111CA0)) == (
                    (cached_bypass,3,5) if accepted else (0,1,7))
    print('PASS 5G10.524: 12 cached attack-selection acceptance and rejection cases')


def check_redeclaration_publication():
    f.EXTRA_CODE_RANGES += ((0x39B34,0x39B74),)
    f.EXTRA_ENDPOINTS[0xC14B4]=0
    for attacker in (0,1):
        for slot in (0,4):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10C5B8,0x10C5BC),(0x111C9C,0x111CA4))
            f.put(0x10C5A0,attacker)
            f.put(0x10C5A4,attacker^1)
            f.put(0x10C5BC,slot)
            f.put(0x10C5C0,slot^4)
            f.put(0x10C5B8,0)
            f.u.reg_write(f.UC_MIPS_REG_S5,attacker)
            f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
            f.calls.clear()
            f.u.emu_start(0x39B34,0x39B74,count=160)
            assert f.word(0x111C9C)==2 and f.word(0x111CA0)==0
            assert f.word(0x10C5B8)==1
            assert [args[:4] for pc,args in f.calls if pc==0xC14B4]==[(attacker,slot,5835,4)]
            f.put(0x111CA0,3)
            f.u.reg_write(f.UC_MIPS_REG_A0,attacker)
            f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
            f.calls.clear()
            f.u.emu_start(0x33FF0,0x34878,count=1600)
            assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x34878
            assert [args[:2] for pc,args in f.calls if pc==0xA9E94]==[(0x12,0)]
    print('PASS 5G10.525: four native repeat-selection-to-declaration cases')


if __name__ == '__main__':
    run()
    check_defender_request()
    check_direct_attack_setup()
    check_temporary_battle_coordinates()
    check_cached_attack_selection()
    check_redeclaration_publication()
