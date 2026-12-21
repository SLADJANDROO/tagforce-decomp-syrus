#!/usr/bin/env python3
"""Replay card-specific native G1 request construction on the EU PRX."""
from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_V1,
                               UC_MIPS_REG_V0, UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2,
                               UC_MIPS_REG_S3, UC_MIPS_REG_S4, UC_MIPS_REG_S5, UC_MIPS_REG_S6,
                               UC_MIPS_REG_S7)
from test_native_attack_group0_matcher_mips import f, native


def run():
    f.EXTRA_CODE_RANGES += ((0x1ED90, 0x1EE28), (0x3F030, 0x3F0A8))
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for slot in (0, 4):
            for admitted in (False, True):
                for code, card, start, stop in (
                    (7, 6326, 0x1ED90, 0x1EE28),
                    (2, 6782, 0x3F030, 0x3F0A8),
                ):
                    native.setup()
                    f.calls.clear()
                    state = f.BASE + side * 0xFAC
                    key = 258 + side + 2 * slot
                    f.put(state + 0x30 + 20 * slot, (f.descriptor(key) & ~8191) | card)
                    action = 0x201400
                    f.put(action, side)
                    f.EXTRA_ENDPOINTS[0xE0A38] = int(admitted)
                    for reg, value in (
                        (UC_MIPS_REG_S0, action if code == 7 else 20 * slot),
                        (UC_MIPS_REG_S1, slot if code == 7 else state),
                        (UC_MIPS_REG_S3, slot),
                        (UC_MIPS_REG_S4, side),
                        (f.UC_MIPS_REG_A0, 0 if admitted else 0x20),
                        (f.UC_MIPS_REG_V1, 1),
                        (f.UC_MIPS_REG_SP, f.STACK),
                    ):
                        f.u.reg_write(reg, value)
                    f.u.emu_start(start, stop, count=1000)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop - 4, stop)
                    requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
                    request = (side << 31) | (code << 25) | (1 << 21) | (slot << 16) | card
                    assert requests == ([(request, key, 0)] if admitted else []), (code, requests)
    print("PASS 16 card-specific Flip/Standby G1 request contrasts")


def check_end_phase_hand_requests():
    f.EXTRA_CODE_RANGES += ((0x3B554, 0x3B604), (0x3B7D0, 0x3B928))
    f.EXTRA_ENDPOINTS.update({0x49E40: 1, 0xC16C8: 0})
    for turn in (0, 1):
        for found in (None, turn, turn ^ 1):
            for entry, card, prefix, forwards_key, forwards_payload in (
                (0x3B554, 5560, 0x0A4E0000, True, False),
                (0x3B7D0, 5560, 0x0A500000, False, True),
                (0x3B87C, 5817, 0x0A4F0000, True, True),
            ):
                native.setup()
                lookup = 258 if entry == 0x3B554 else 258 << 3
                f.EXTRA_ENDPOINTS[0xDB098] = lambda uc, args: lookup if args[:3] == (found, 11, card) else -1
                native.call(entry, (turn, card))
                relevant = [(pc, args) for pc, args in f.calls if pc in (0x49E40, 0xC16C8)]
                if found is None:
                    assert not relevant
                    continue
                request = (0x49E40, (prefix | (found << 31) | card,
                                       258 if forwards_key else 0,
                                       lookup if forwards_payload else 0))
                removal = (0xC16C8, (found, 11, card, 0))
                actual = [(pc, args[:3] if pc==0x49E40 else args) for pc,args in relevant]
                assert actual == ([request, removal] if entry==0x3B554 else [removal, request]), actual
    print("PASS 18 End Phase Hand request contrasts and native command order")


def check_damage_record_request():
    f.EXTRA_CODE_RANGES += ((0xBDC64, 0xBDCB8), (0xDAF0C, 0xDAF9C))
    native.enable(0xDAF0C)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for admitted in (False, True):
            native.setup()
            f.calls.clear()
            record, payload = 0x201400, (side << 16) | 250
            slot=2
            f.u.mem_write(record, f.struct.pack('<4I',0,side,slot,0))
            field=f.BASE+side*0xFAC+0x30+20*slot
            f.u.mem_write(field+10, f.struct.pack('<H',1))
            native.q.record(1,5393 if admitted else 5394,tag=2,value=0)
            f.put(f.STACK + 44, payload)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(UC_MIPS_REG_S4, record)
            f.u.emu_start(0xBDC64, 0xBDCB8, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0xBDCB4, 0xBDCB8)
            requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
            assert requests == ([(0x1E501511 | side << 31, 0, payload)] if admitted else [])
    print("PASS four battle-damage attached-record request contrasts")


def check_chain_followup_requests():
    f.EXTRA_CODE_RANGES += ((0x4D930, 0x4DA18), (0x4DA30, 0x4DB24))
    f.NATIVE_HELPERS.discard(0xEA298)
    f.EXTRA_ENDPOINTS.update({0x49E40: 1, 0xEA330: 1})
    for side in (0, 1):
        for admitted in (False, True):
            for start, stop, card in ((0x4D930,0x4DA18,6410), (0x4DA30,0x4DB24,6696)):
                native.setup()
                f.calls.clear()
                context, payload, key = 0x201400, 0x201420, 259
                f.u.mem_write(context, bytes(24))
                f.u.mem_write(context+2, bytes([side]))
                f.put(payload, 4888)
                state=f.BASE+side*0xFAC
                f.put(state+0x124,(f.descriptor(key)&~8191)|6410)
                f.put(0x110444,0)
                f.EXTRA_ENDPOINTS[0xEA298] = int(admitted)
                for reg,value in ((UC_MIPS_REG_S5,context),(UC_MIPS_REG_S1,payload),
                                  (f.UC_MIPS_REG_SP,f.STACK),(f.UC_MIPS_REG_V0,2),
                                  (f.UC_MIPS_REG_A0,side)):
                    f.u.reg_write(reg,value)
                f.u.emu_start(start,stop,count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
                requests=[args[:3] for pc,args in f.calls if pc==0x49E40]
                assert requests==([((side<<31)|0x00500000|card,key,4888 if card==6410 else 0)]
                                  if admitted else [])
                assert [args[:2] for pc,args in f.calls if pc==0xEA298]==[(side,card)]
                assert [args[:2] for pc,args in f.calls if pc==0xEA330]==([(side,6410)]*2 if admitted else [])
    print("PASS eight chain follow-up request and physical-source contrasts")


def check_counter_threshold_request():
    f.EXTRA_CODE_RANGES += ((0xC5020, 0xC514C),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for present, before, amount in ((True,3,1), (True,2,3), (True,4,1),
                                        (True,2,1), (False,3,1)):
            native.setup()
            f.calls.clear()
            slot, card, key = 2, 5854, 258 + side
            f.put(f.BASE + side*0xFAC + 0x30 + 20*slot, (f.descriptor(key)&~8191)|card)
            f.EXTRA_ENDPOINTS[0xE0A38] = lambda uc,args: int(present and args[2]==5854)
            f.EXTRA_ENDPOINTS[0xCD700] = int(amount!=1)
            for reg,value in ((UC_MIPS_REG_S0,side*0xFAC),(UC_MIPS_REG_S1,20*slot),
                              (UC_MIPS_REG_S2,before),(UC_MIPS_REG_S3,amount),
                              (UC_MIPS_REG_S4,slot),(UC_MIPS_REG_S5,side),(f.UC_MIPS_REG_SP,f.STACK),
                              (f.UC_MIPS_REG_V0,0x3B | side<<15)):
                f.u.reg_write(reg,value)
            f.u.emu_start(0xC5020,0xC517C,count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xC517C
            expected=(side<<31)|0x00200000|(slot<<16)|card
            assert [args for pc,args in f.calls if pc==0xCD700]==[(0x3B | side<<15,slot,amount,0)]
            requests=[args[:3] for pc,args in f.calls if pc==0x49E40]
            assert requests==([(expected,key,0)] if present and before<4<=before+amount else [])
    print("PASS ten counter threshold G1 contrasts")


def check_battle_defender_requests():
    f.EXTRA_CODE_RANGES += ((0x34E74,0x34F1C),(0x35D40,0x35DF0))
    f.EXTRA_ENDPOINTS[0x49E40]=1
    for side in (0,1):
        for start,stop,card,payload in ((0x34E74,0x34F1C,6185,37),(0x35D40,0x35DF0,4762,0)):
            for matching in (False,True):
                native.setup()
                f.calls.clear()
                slot,key,record=2,258+side,0x201400
                f.put(0x10C5A4,side)
                f.put(0x10C5C0,slot)
                f.put(f.BASE+side*0xFAC+0x30+20*slot,(f.descriptor(key)&~8191)|card)
                f.put(record+8,0)
                for reg,value in ((UC_MIPS_REG_S0,record),(UC_MIPS_REG_S1,card if matching else 6092),
                                  (UC_MIPS_REG_S3,side),(UC_MIPS_REG_S4,side^1),(UC_MIPS_REG_S6,payload),
                                  (f.UC_MIPS_REG_V1,card if matching else 6092),(f.UC_MIPS_REG_SP,f.STACK)):
                    f.u.reg_write(reg,value)
                f.u.emu_start(start,stop,count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
                expected=(side<<31)|0x00200000|(slot<<16)|card
                assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                    [(expected,key,payload)] if matching else [])
    print("PASS eight raw-zero defender requests and mismatch contrasts")


def check_tribute_record_requests():
    f.EXTRA_CODE_RANGES += ((0x1E204,0x1E2D0),)
    f.EXTRA_ENDPOINTS[0x49E40]=1
    f.NATIVE_HELPERS.discard(0xDEA14)
    for side in (0,1):
        for turn in (0,1):
            for card in (5363,6092):
                native.setup()
                f.calls.clear()
                action,record,key,slot=0x201400,0x201420,258+side,3
                f.put(action,turn)
                f.put(record+8,key<<16)
                f.EXTRA_ENDPOINTS[0xDEA14]=(slot<<8)|side
                for reg,value in ((UC_MIPS_REG_S0,action),(UC_MIPS_REG_S1,record),
                                  (f.UC_MIPS_REG_V1,card),(f.UC_MIPS_REG_SP,f.STACK)):
                    f.u.reg_write(reg,value)
                f.u.emu_start(0x1E204,0x1E2D0,count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0x1E2CC,0x1E2D0), hex(f.u.reg_read(f.UC_MIPS_REG_PC))
                expected=(side<<31)|((turn^side)<<24)|0x00400000|(slot<<16)|card
                assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                    [(expected,key,0)] if card==5363 else [])
    print("PASS eight tribute-record raw-zero requests and mismatch contrasts")


def check_summon_result_observers():
    f.EXTRA_CODE_RANGES += ((0x21020,0x211E4),)
    f.EXTRA_ENDPOINTS[0x49E40]=1
    for subject_side in (0,1):
        for code, card in ((6,4999),(6,6565),(7,4999),(8,6565),(9,4999)):
            for present in (False,True):
                native.setup()
                f.calls.clear()
                observer_side=subject_side^1
                actor, actor_key=0x201400,400+subject_side
                f.put(actor,subject_side | 2<<1)
                payload=actor_key | subject_side<<9 | 2<<10
                f.put(f.STACK+60,payload)
                for side in (0,1):
                    for slot,key in ((1,258+side),(3,510+side)):
                        field=f.BASE+side*0xFAC+0x30+20*slot
                        f.put(field,(f.descriptor(key)&~8191)|card)
                f.EXTRA_ENDPOINTS[0xE0A38]=lambda uc,args: int(
                    present and args[0]==observer_side and args[1] in (1,3) and args[2]==card)
                for reg,value in ((UC_MIPS_REG_S1,actor),(UC_MIPS_REG_S4,code),
                                  (f.UC_MIPS_REG_V0,8),(f.UC_MIPS_REG_SP,f.STACK)):
                    f.u.reg_write(reg,value)
                f.u.emu_start(0x21020,0x211E4,count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x211E4
                base=(observer_side<<31)|(code<<25)|0x00200000|card
                assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                    [(base|slot<<16,key,payload) for slot,key in ((1,258+observer_side),(3,510+observer_side))]
                    if present and code!=8 else []), (code,card,subject_side,present,f.calls)
    print("PASS 20 summon-result observer contrasts, same-ID copies and separate subject payload")


def check_draw_graveyard_requests():
    f.EXTRA_CODE_RANGES += ((0xBEAEC, 0xBEB84),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for blocked in (False, True):
            native.setup()
            f.calls.clear()
            state = f.BASE + side * 0xFAC
            keys = (258 + side, 300 + side, 400 + side, 510 + side)
            f.put(state + 0x14, len(keys))
            for i, key in enumerate(keys):
                card = 6092 if i == 1 else 6753
                flags = 1 << 21 if i == 2 else 0
                f.put(state + 0x710 + 4*i, (f.descriptor(key) & ~8191) | card | flags)
            f.EXTRA_ENDPOINTS[0x63F88] = lambda uc, args: int(blocked and args[0] == keys[3])
            for reg, value in ((UC_MIPS_REG_S1, state), (UC_MIPS_REG_S7, side << 31),
                               (f.UC_MIPS_REG_SP, f.STACK)):
                f.u.reg_write(reg, value)
            f.u.emu_start(0xBEAEC, 0xBEB84, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xBEB84
            assert [args[0] for pc, args in f.calls if pc == 0x63F88] == [keys[0], keys[3]]
            expected = 0x004E1A61 | side << 31
            assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                [(expected, key, 0) for key in (keys[:1] if blocked else keys[::3])])
    print("PASS four draw resolver Graveyard scans with serial and duplicate guards")


def check_battle_destruction_sources():
    f.EXTRA_CODE_RANGES += ((0x38754, 0x3879C), (0xC5510, 0xC55DC))
    native.enable(0xC5510)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for active in (False, True):
            native.setup()
            f.calls.clear()
            slot, subject_key, observer_key = 3, 400 + side, 258 + side
            actor = 0x201400
            f.u.mem_write(actor, f.struct.pack('<5I', side, slot, 1, observer_key, 6353))
            field = f.BASE + side*0xFAC + 0x30 + 20*slot
            f.put(field, (f.descriptor(observer_key + 2)&~8191)|6353)
            payload = subject_key | (side^1)<<9 | 0x8000
            f.put(f.STACK + 120,payload)
            for reg,value in ((UC_MIPS_REG_S1,int(active)),(UC_MIPS_REG_S3,actor),(f.UC_MIPS_REG_SP,f.STACK)):
                f.u.reg_write(reg,value)
            f.u.emu_start(0x38754,0x3879C,count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0x38798,0x3879C)
            assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                [(0x2C2018D1|side<<31|slot<<16,observer_key,payload)] if active else [])
            f.u.mem_write(actor,f.struct.pack('<HH',(slot<<8)|side,10 if active else 9))
            f.put(actor+20,payload)
            native.call(0xC5510,(actor,actor+20))
            assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                [(0x2C4E18D1|side<<31,observer_key+2,payload)] if active else [])
    print("PASS eight battle-destruction snapshot and live observer contrasts")


def check_graveyard_recovery_observers():
    f.EXTRA_CODE_RANGES += ((0xC3D5C, 0xC3E14),)
    f.EXTRA_ENDPOINTS.update({0x49E40: 1, 0xA9E94: 0})
    for side in (0, 1):
        for recovery_allowed in (False, True):
            for observer_present in (False, True):
                native.setup()
                f.calls.clear()
                keys = (258 + side, 510 + side)
                state = f.BASE + side*0xFAC
                payload = 400 + side | side << 9
                f.put(f.STACK + 44, payload)
                for slot, key in zip((1, 3), keys):
                    f.put(state+0x30+20*slot, (f.descriptor(key)&~8191)|6736)
                f.EXTRA_ENDPOINTS[0xFC348] = int(recovery_allowed)
                f.EXTRA_ENDPOINTS[0xE0A38] = lambda uc, args: int(
                    observer_present and args[0]==side and args[1] in (1, 3) and args[2]==6736)
                for reg, value in ((UC_MIPS_REG_S0, side*0xFAC), (UC_MIPS_REG_S4, 6092),
                                   (UC_MIPS_REG_S5, side), (f.UC_MIPS_REG_SP, f.STACK)):
                    f.u.reg_write(reg,value)
                f.u.emu_start(0xC3D5C,0xC3E14,count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xC3E14
                base = 0x34201A50 | side<<31
                expected = [(base|slot<<16,key,payload) for slot,key in zip((1,3),keys)]
                assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                    expected if recovery_allowed and observer_present else [])
                assert [args[:2] for pc,args in f.calls if pc==0xA9E94]==[(0x1A,payload)]
    print("PASS eight Graveyard recovery observer contrasts, independent of raw publication")


def check_hand_movement_request_codes():
    f.EXTRA_CODE_RANGES += ((0xC35C8,0xC3630),)
    f.EXTRA_ENDPOINTS[0x49E40]=1
    for side in (0,1):
        for code in (0x1D,0x1E):
            for eligible in (False,True):
                native.setup()
                f.calls.clear()
                record, key, card = 0x201400, 258+side, 6092
                f.put(record,f.descriptor(key))
                payload=key | side<<9 | 15<<12
                f.put(f.STACK+60,payload)
                for reg,value in ((UC_MIPS_REG_S0,record),(UC_MIPS_REG_S2,int(eligible)),
                                  (UC_MIPS_REG_S7,code),(f.UC_MIPS_REG_SP,f.STACK)):
                    f.u.reg_write(reg,value)
                f.u.emu_start(0xC35C8,0xC3630,count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xC3630
                expected=side<<31 | code<<25 | 0x004E0000 | card
                assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                    [(expected,key,payload)] if eligible else [])
    print("PASS eight G1 discard and non-discard movement code contrasts")


def check_terminal_movement_request():
    f.EXTRA_CODE_RANGES += ((0xBFA98, 0xBFC98), (0xC0104, 0xC0160))
    f.EXTRA_ENDPOINTS.update({0x49E40: 1, 0xA9E94: 0})
    for side in (0, 1):
        for destination in (14, 15):
            for card in (6092, 4485):
                native.setup()
                f.calls.clear()
                record, key = 0x201400, 258 + side
                f.put(record, (f.descriptor(key) & ~0x1FFF) | card)
                payload = key | (side << 9) | (destination << 12)
                f.put(f.STACK + 60, payload)
                for reg, value in (
                    (UC_MIPS_REG_S0, side), (UC_MIPS_REG_S1, card),
                    (UC_MIPS_REG_S2, record), (UC_MIPS_REG_S4, int(destination == 15)),
                    (UC_MIPS_REG_S7, 0),
                    (f.UC_MIPS_REG_SP, f.STACK),
                ):
                    f.u.reg_write(reg, value)
                branch_join = 0xBFC94 if card == 4485 else 0xBFC98
                f.u.emu_start(0xBFA98, branch_join, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == branch_join
                request_enabled = card == 4485 and destination == 14
                assert f.u.reg_read(UC_MIPS_REG_S7) == int(request_enabled)
                f.u.emu_start(0xC0104, 0xC0160, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xC0160
                header = (side << 31) | 0x3C4E0000 | card
                expected = [(0x49E40, (header, key, payload))] if request_enabled else []
                expected.append((0xA9E94, (0x1E, payload)))
                assert [(pc, args[:3] if pc == 0x49E40 else args[:2])
                        for pc, args in f.calls if pc in (0x49E40, 0xA9E94)] == expected
    print("PASS eight terminal movement requests with unconditional publication")


def check_end_phase_zone_gate():
    f.EXTRA_CODE_RANGES += ((0x3CC34, 0x3CC70),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for zone in (11, 14, 15):
            native.setup()
            f.calls.clear()
            key = 258 + side
            f.u.reg_write(UC_MIPS_REG_S0, side)
            f.u.reg_write(UC_MIPS_REG_S2, key)
            f.u.reg_write(UC_MIPS_REG_V0, zone << 8)
            f.u.emu_start(0x3CC34, 0x3CC70, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0x3CC6C, 0x3CC70), hex(f.u.reg_read(f.UC_MIPS_REG_PC))
            header = (side << 31) | 0x0A4E13A6
            assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                [(header, key, 0)] if zone == 14 else [])
    print("PASS six End Phase request contrasts for descriptor zone")


def check_standby_hand_payload():
    cases = ((0x3F170, 0x3F194, 5132), (0x3F1EC, 0x3F210, 6658))
    f.EXTRA_CODE_RANGES += tuple((start, stop) for start, stop, _ in cases)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for start, stop, card in cases:
        for side in (0, 1):
            for lookup in (258, 511):
                native.setup()
                f.calls.clear()
                f.u.reg_write(UC_MIPS_REG_S1, side)
                f.u.reg_write(UC_MIPS_REG_S0, lookup)
                f.u.emu_start(start, stop, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
                assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == [
                    ((side << 31) | 0x04500000 | card, 0, lookup)]
    print("PASS eight Standby Phase requests with lookup in payload")


def check_battle_reveal_payload_request():
    f.EXTRA_CODE_RANGES += ((0x3643C, 0x3646C),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for slot in (1, 4):
            native.setup()
            f.calls.clear()
            card, key = 6000, 258 + side
            payload = key | (slot << 16)
            f.put(0x10C5C0, slot)
            f.put(f.STACK + 36, payload)
            for reg, value in ((UC_MIPS_REG_A0, 0x80000000), (UC_MIPS_REG_A1, key),
                               (UC_MIPS_REG_A2, side << 31),
                               (UC_MIPS_REG_V1, card), (f.UC_MIPS_REG_SP, f.STACK)):
                f.u.reg_write(reg, value)
            f.u.emu_start(0x3643C, 0x3646C, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x3646C
            assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == [
                ((side << 31) | 0x2A200000 | (slot << 16) | card, key, payload)], f.calls
    print("PASS four battle reveal requests preserving the packed third argument")


def check_paired_battle_record_requests():
    cases = (
        (0x39234, 0x39288, UC_MIPS_REG_S2, UC_MIPS_REG_S5, UC_MIPS_REG_S4),
        (0x398A0, 0x398F4, UC_MIPS_REG_S1, UC_MIPS_REG_S4, UC_MIPS_REG_S5),
    )
    f.EXTRA_CODE_RANGES += tuple((start, stop) for start, stop, *_ in cases)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for index, (start, stop, record_reg, side_reg, other_reg) in enumerate(cases):
        for side in (0, 1):
            native.setup()
            f.calls.clear()
            record, card, key = 0x201400, 6092, 258 + side
            f.put(record + 12, key)
            f.put(record + 16, card)
            f.put(0x10C5BC, 1)
            f.put(0x10C5C0, 4)
            f.u.reg_write(record_reg, record)
            f.u.reg_write(side_reg, side)
            f.u.reg_write(other_reg, 1 - side)
            f.u.emu_start(start, stop, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
            slot, other_slot = (1, 4) if index == 0 else (4, 1)
            header = (side << 31) | 0x00200000 | (slot << 16) | card
            payload = (other_slot << 8) | (1 - side)
            assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == [
                (header, key, payload)]
    print("PASS four mirrored battle requests with separate opposing slot")


def check_departure_lookup_request():
    f.EXTRA_CODE_RANGES += ((0xC6B20, 0xC6B6C),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for code in (0x16, 0x1B):
            for found in (False, True):
                native.setup()
                f.calls.clear()
                f.EXTRA_ENDPOINTS[0xDF81C] = 0 if found else 0xFFFFFFFF
                payload = 0x1234 | (side << 9)
                f.put(f.STACK + 112, code)
                f.put(f.STACK + 216, payload)
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.reg_write(UC_MIPS_REG_S5, side)
                f.u.emu_start(0xC6B20, 0xC6B6C, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xC6B6C
                expected = [((side << 31) | (code << 25) | 0x00501445, 0, payload)]
                assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                    expected if found else [])
    print("PASS eight departure observer lookup and request-code contrasts")


def check_draw_phase_field_request():
    f.EXTRA_CODE_RANGES += ((0x3AD24, 0x3AD8C),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for slot in (0, 4):
            for matched in (False, True):
                native.setup()
                f.calls.clear()
                state, key = f.BASE + side * 0xFAC, 258 + slot
                f.put(state + 0x30 + 20 * slot, (f.descriptor(key) & ~8191) | 5316)
                f.EXTRA_ENDPOINTS[0xE0A38] = int(matched)
                for reg, value in ((UC_MIPS_REG_S1, state), (UC_MIPS_REG_S2, side),
                                   (UC_MIPS_REG_S4, slot),
                                   (UC_MIPS_REG_S5, (side << 31) | 0x00200000)):
                    f.u.reg_write(reg, value)
                stop = 0x3AD8C if matched else 0x3AD90
                f.u.emu_start(0x3AD24, stop, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
                header = (side << 31) | 0x00200000 | (slot << 16) | 5316
                assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                    [(header, key, 0)] if matched else [])
    print("PASS eight Draw Phase raw-zero field scan contrasts")


def check_indexed_group2_request():
    f.EXTRA_CODE_RANGES += ((0xBC6C0, 0xBC710),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for index in (0, 1):
            native.setup()
            f.calls.clear()
            record = 0x201400
            f.put(record, index)
            for entry, code in enumerate((0x12, 0x16)):
                f.u.mem_write(0x10CFB8 + entry, bytes([code]))
                f.put(0x10CFD8 + 4 * entry, 0x10000 + entry)
            f.u.reg_write(UC_MIPS_REG_S0, side)
            f.u.reg_write(UC_MIPS_REG_S1, record)
            f.u.emu_start(0xBC6C0, 0xBC710, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xBC710
            header = (side << 31) | ((0x12 if index == 0 else 0x16) << 25) | 0x005017C9
            assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == [
                (header, 0, 0x10000 + index)]
    print("PASS four indexed Group1 requests retaining native notification payload")


if __name__ == "__main__":
    run()
    check_end_phase_hand_requests()
    check_damage_record_request()
    check_chain_followup_requests()
    check_counter_threshold_request()
    check_battle_defender_requests()
    check_tribute_record_requests()
    check_summon_result_observers()
    check_draw_graveyard_requests()
    check_battle_destruction_sources()
    check_graveyard_recovery_observers()
    check_hand_movement_request_codes()
    check_terminal_movement_request()
    check_end_phase_zone_gate()
    check_standby_hand_payload()
    check_battle_reveal_payload_request()
    check_paired_battle_record_requests()
    check_departure_lookup_request()
    check_draw_phase_field_request()
    check_indexed_group2_request()
