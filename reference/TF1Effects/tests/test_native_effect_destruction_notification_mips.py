#!/usr/bin/env python3
"""Distinguish the native destruction route from generic Graveyard movement."""
from test_native_sakuretsu_masked_movement_mips import configure_movement, f, native


def run(replace_source=False):
    configure_movement(native_route=True)
    f.EXTRA_CODE_RANGES += ((0xA9E94, 0xAA018), (0xCF91C, 0xD0798))
    f.EXTRA_ENDPOINTS.pop(0xA9E94)
    f.EXTRA_ENDPOINTS[0xFC160] = 0
    cases = 0
    for side in (0, 1):
        for slot in (0, 2, 4):
            for flags in (0, 2, 0x100, 0x102):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x110448, 0x110450))
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                native.q.field(side, slot, 6092)
                field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
                key = 258 + side
                f.put(field, f.descriptor(key))
                f.put(0x111C60, 1 - side)
                assert native.call(0xC9564, (side, slot, 0x10E, flags)) == 1
                assert f.word(0x10CFB0) == 1
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x1b'
                payload = f.word(0x10CFD8)
                destroy = bool(flags & 2)
                assert payload & 511 == key
                assert (payload >> 9) & 1 == side
                assert (payload >> 10) & 15 == slot
                assert (payload >> 19) & 15 == 14
                assert bool(payload & (1 << 15)) == destroy
                assert f.word(0x10D8C8) == 1
                assert f.word(0x10D0C8) & 0x7FFF == (0x31 if destroy else 0x40)
                assert f.word(field) & 0x1FFF == 6092
                graveyard = f.BASE + side * 0xFAC
                other_key = 510 + side
                f.put(graveyard + 0x14, 1)
                f.put(graveyard + 0x710, f.descriptor(other_key))
                if replace_source:
                    f.put(field, f.descriptor(400 + side))
                native.drain()
                assert f.word(field) & 0x1FFF == 0
                assert f.word(graveyard + 0x14) == 2
                assert f.word(graveyard + 0x710) == f.descriptor(other_key)
                added = f.word(graveyard + 0x714)
                assert added & 0x1FFF == 6092
                assert ((added >> 13) & 1) | (((added >> 22) & 255) << 1) == (400 + side if replace_source else key)
                cases += 1
    print(f'PASS {cases} original FIFO commits (replace_source={replace_source})')


def run_packet_alias():
    from unicorn.mips_const import UC_MIPS_REG_T0

    f.EXTRA_CODE_RANGES += ((0xBF8E0, 0xC0190),)
    f.EXTRA_ENDPOINTS.update({0xFC150: 0, 0xFC0F0: 0, 0xE42EC: 0})
    for side in (0, 1):
        for slot in (0, 4):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x110448, 0x110450))
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            native.q.field(side, slot, 6092)
            field = f.BASE + side * 0xFAC + 0x30 + 20 * slot
            key = 258 + side
            f.put(field, f.descriptor(key))
            assert native.call(0xC9564, (side, slot, 0x10E, 2)) == 1
            first = bytes(f.u.mem_read(0x10D0C8, 8))
            assert f.word(0x10CFB0) == 1

            for destination in (14, 15):
                f.EXTRA_ENDPOINTS[0xD87B8] = destination == 14
                native.setup()
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                f.put(field, f.descriptor(key))
                f.u.reg_write(UC_MIPS_REG_T0, 0)
                native.call(0xBF8E0, (side, slot, 0, field))
                assert f.word(0x10D8C8) == 1
                assert bytes(f.u.mem_read(0x10D0C8, 8)) == first[:4] + bytes([destination]) + first[5:]
                assert f.word(0x10CFB0) == 1
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x1e'
                payload = f.word(0x10CFD8)
                assert payload & 511 == key
                assert (payload >> 12) & 15 == destination
    print('PASS 5G10.371: eight complete field-helper notifications')


def run_helper_wrappers(missing=False):
    f.EXTRA_CODE_RANGES += ((0xC0190, 0xC0260), (0xDEEB8, 0xDF100))
    for side in (0, 1):
        for entry, zone, offset, count_offset in (
            (0xC0190, 11, 0x120, 0x0C),
            (0xC0204, 12, 0x620, 0x18),
            (0xC01A8, 13, 0x3A0, 0x10),
        ):
            native.setup()
            f.EXTRA_ENDPOINTS[0xD87B8] = 1
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            state = f.BASE + side * 0xFAC
            first = state + offset
            index = 1
            card = first + index * 4
            f.put(state + count_offset, 2)
            neighbor = f.descriptor(400 + side)
            f.put(first, neighbor)
            key = 258 + side
            f.put(card, f.descriptor(key))
            args = (side, index, card, 0) if zone == 11 else (side, index, 0)
            native.call(entry, args)
            assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == (
                0x31 | side << 15, zone, 14, key)
            assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x1e'
            assert f.word(0x10CFD8) & 511 == key
            # The native consumer must find the captured key after reordering.
            if missing:
                f.put(state + count_offset, 1)
                f.put(card, 0)
            else:
                f.put(first, f.descriptor(key))
                f.put(card, neighbor)
            native.drain()
            assert f.word(state + count_offset) == 1
            assert f.word(first) == neighbor
            assert f.word(state + 0x14) == int(not missing)
            if missing:
                continue
            added = f.word(state + 0x710)
            assert added & 0x1FFF == 6092
            assert ((added >> 13) & 1) | (((added >> 22) & 255) << 1) == key
    print(f'PASS six native off-field FIFO lookups (missing={missing})')


def run_departure_destination():
    from unicorn import UC_HOOK_CODE

    f.EXTRA_CODE_RANGES += ((0xE8FA0, 0xE9118),)
    for side in (0, 1):
        for destination in (14, 15):
            for marked in (False, True):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x110448, 0x110450))
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                native.q.field(side, 4, 6092)
                field = f.BASE + side * 0xFAC + 0x30 + 80
                key = 258 + side
                f.put(field, f.descriptor(key))
                assert native.call(0xC9564, (side, 4, 0x100 | destination, 2 * marked)) == 1
                payload = f.word(0x10CFD8)
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x1b'
                assert (payload >> 19) & 15 == destination
                assert bool(payload & 0x8000) == marked
                assert payload & 511 == key
                assert f.word(0x10D8C8) == 1
                expected_command = 0x31 if marked else 0x40
                assert f.word(0x10D0C8) & 0x7FFF == expected_command, (destination, marked, hex(f.word(0x10D0C8) & 0x7FFF))
                assert f.word(field) & 0x1FFF == 6092
                calls = []
                hooks = [
                    f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: calls.append(pc),
                                 begin=site, end=site)
                    for site in (0xE0878, 0xE088C)
                ]
                native.drain()
                for hook in hooks:
                    f.u.hook_del(hook)
                assert calls == [0xE0878 if destination == 14 else 0xE088C]
                state = f.BASE + side * 0xFAC
                assert f.word(field) & 0x1FFF == 0
                assert (f.word(state + 0x14), f.word(state + 0x1C)) == (
                    int(destination == 14), int(destination == 15))
                added = f.word(state + (0x710 if destination == 14 else 0xA80))
                assert added & 0x1FFF == 6092
                assert ((added >> 13) & 1) | (((added >> 22) & 255) << 1) == key
    print('PASS 5G10.377: eight native departure-to-arrival cases')


def run_direct_banish_append():
    from unicorn.mips_const import UC_MIPS_REG_SP

    f.EXTRA_CODE_RANGES += ((0xD4C78, 0xD4C80), (0xE8FA0, 0xE9118))
    for side in (0, 1):
        for card in (0, 6092):
            native.setup()
            state = f.BASE + side * 0xFAC
            descriptor = f.STACK + 0x100
            f.put(descriptor, (f.descriptor(258 + side) & ~0x1FFF) | card)
            f.u.reg_write(UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(f.UC_MIPS_REG_A0, descriptor)
            f.u.reg_write(f.UC_MIPS_REG_A1, 0xBEEF)
            f.u.emu_start(0xD4C78, 0xD4C80, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xD4C80
            assert f.word(state + 0x1C) == int(bool(card))
            if card:
                assert f.word(state + 0xA80) & 0x1FFF == card
    print('PASS 5G10.378: four original direct banish append cases')


def run_destruction_substitution():
    from unicorn import UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_S2, UC_MIPS_REG_S4, UC_MIPS_REG_S5

    f.EXTRA_CODE_RANGES += ((0xC9668, 0xC96C0),)
    f.NATIVE_HELPERS.discard(0xC9564)
    for side in (0, 1):
        for marked in (0, 2):
            for substitute in (0, 1):
                native.setup()
                f.EXTRA_ENDPOINTS.update({
                    0xD9CB8: substitute,
                    0xDA7EC: (side ^ 1) | (3 << 8),
                    0xC9564: 1,
                })
                for reg, value in ((UC_MIPS_REG_S2, marked), (UC_MIPS_REG_S4, 4),
                                   (UC_MIPS_REG_S5, side), (f.UC_MIPS_REG_SP, f.STACK)):
                    f.u.reg_write(reg, value)
                f.calls.clear()
                routed = bool(marked and substitute)
                end = 0xC9D50 if routed else 0xC96C0
                handle = f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(), begin=end, end=end)
                f.u.emu_start(0xC9668, f.STOP, count=100)
                f.u.hook_del(handle)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == end
                calls = [args for address, args in f.calls if address == 0xC9564]
                assert calls == ([(side ^ 1, 3, 14, 2)] if routed else []), (side, marked, substitute, calls)
                if routed:
                    assert f.u.reg_read(f.UC_MIPS_REG_V0) == 0
    print('PASS 5G10.434: eight native destruction replacement branch cases')


def run_card_specific_marked_movement():
    from unicorn import UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S2, UC_MIPS_REG_S5

    f.EXTRA_CODE_RANGES += ((0xC8CF4, 0xC8D50), (0xC8F70, 0xC9000))
    f.NATIVE_HELPERS.discard(0xC9564)
    f.EXTRA_ENDPOINTS[0xC9564] = 1
    cases = 0
    for side in (0, 1):
        for start, ends, cards, destination, cause in (
            (0xC8CF4, (0xC8D48, 0xC8D4C), (6087, 6088, 6092), 15, 6089),
            (0xC8F70, (0xC8FFC,), (5224, 5271, 5274, 6092), 14, 5224),
        ):
            for card in cards:
                for occupied in (0, 1):
                    native.setup()
                    state = f.BASE + side * 0xFAC
                    record = state + 3 * 20
                    f.put(record + 0x30, card)
                    f.u.mem_write(record + 0x38, f.struct.pack('<H', occupied))
                    for reg, value in ((UC_MIPS_REG_S0, state), (UC_MIPS_REG_S1, 3),
                                       (UC_MIPS_REG_S2, cause), (UC_MIPS_REG_S5, side),
                                       (f.UC_MIPS_REG_V0, card)):
                        f.u.reg_write(reg, value)
                    f.calls.clear()
                    handles = [f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(),
                                            begin=end, end=end) for end in ends]
                    f.u.emu_start(start, f.STOP, count=100)
                    for handle in handles:
                        f.u.hook_del(handle)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) in ends
                    calls = [args for address, args in f.calls if address == 0xC9564]
                    assert calls == ([(side, 3, destination, 2)] if card != 6092 and occupied else [])
                    cases += 1
    print(f'PASS 5G10.435: {cases} native card-specific destruction-marked movement cases')


def run_cause_payload_comparison():
    from unicorn.mips_const import UC_MIPS_REG_T0

    for side in (0, 1):
        for destination in (14, 15):
            baseline = None
            for origin in (0, 5224, 6089):
                native.setup()
                f.NATIVE_HELPERS.add(0xC9564)
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x110448, 0x110450))
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                native.q.field(side, 4, 6092)
                field = f.BASE + side * 0xFAC + 0x30 + 80
                f.put(field, f.descriptor(258 + side))
                f.u.reg_write(UC_MIPS_REG_T0, origin)
                assert native.call(0xC9564, (side, 4, 0x100 | destination, 2)) == 1
                source_calls = [args for pc, args in f.calls if pc == 0xC55DC]
                assert len(source_calls) == 1 and source_calls[0][2] == origin
                assert source_calls[0][3] == (2 | (0x80000 if origin else 0))
                comparison = (bytes(f.u.mem_read(0x10D0C8, 8)), f.word(0x10CFD8))
                if baseline is None:
                    baseline = comparison
                assert comparison == baseline
    print('PASS 5G10.436: 12 native origin, notification and packet comparisons')



def run_release_flag_comparison():
    from unicorn.mips_const import UC_MIPS_REG_T0

    f.EXTRA_CODE_RANGES += ((0xD3124,0xD3710),(0xE8EFC,0xE9078))
    cases=0
    for side in (0,1):
        for slot in (0,4):
            for flags in (0,0x1000):
                native.setup()
                f.NATIVE_HELPERS.add(0xC9564)
                f.EXTRA_WRITE_RANGES += ((0x10CFA8,0x10D06C),(0x110448,0x110450))
                f.u.mem_write(0x10CFA8,bytes(0xC4))
                native.q.field(side,slot,6092)
                field=f.BASE+side*0xFAC+0x30+slot*20
                f.put(field,f.descriptor(258+side))
                f.u.reg_write(UC_MIPS_REG_T0,0)
                assert native.call(0xC9564,(side,slot,14,flags))==1
                helper=[args for pc,args in f.calls if pc==0xC55DC]
                assert len(helper)==1 and helper[0][3]==flags
                packet=f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))
                assert (packet[0]&0x7FFF)==(0x46 if flags else 0x40),(side,slot,flags,packet)
                if flags:
                    assert packet==(0x46|(side<<15),slot,14,258+side),packet
                assert not f.word(0x10CFD8)&0x8000
                native.drain()
                assert not f.word(field)&8191
                assert f.word(f.BASE+side*0xFAC+0x14)==1
                cases+=1
    print(f'PASS native release flag selects CMD 0x46: {cases} contrasts')


def run_battle_buffer_cmd46():
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_RA, UC_MIPS_REG_SP

    f.EXTRA_CODE_RANGES += ((0xCB144,0xCB3C4),)
    f.EXTRA_ENDPOINTS.update({0xD87B8:1,0xFC160:0,0xDF584:6092})
    cases=0
    for role in (0,1):
        for slot in (0,4):
            native.setup()
            side=role
            key=258+role
            f.put(0x10C5A0+4*role,side)
            f.put(0x10C5BC+4*role,slot)
            f.put(0x10C664+20*role,f.descriptor(key))
            f.u.reg_write(UC_MIPS_REG_SP,f.STACK)
            f.u.reg_write(UC_MIPS_REG_RA,f.STOP)
            f.u.reg_write(UC_MIPS_REG_A0,role)
            f.u.emu_start(0xCB144,0xCB3B0,count=2000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xCB3B0
            packet=f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))
            assert packet==(0x46|(side<<15),slot,14,key),packet
            cases+=1
    print(f'PASS native battle-buffer CMD 0x46 shares release packet fields: {cases} contrasts')


def run_release_fifo_ordinal():
    from unicorn import UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_RA, UC_MIPS_REG_T0

    cases=0
    for side in (0,1):
        for release_first in (True,False):
            native.setup()
            f.NATIVE_HELPERS.add(0xC9564)
            f.EXTRA_WRITE_RANGES += ((0x10CFA8,0x10D06C),(0x110448,0x110450))
            f.u.mem_write(0x10CFA8,bytes(0xC4))
            slot=4
            key=258+side
            packet=(0x46|(side<<15),slot,14,key)
            native.q.field(side,slot,6092)
            field=f.BASE+side*0xFAC+0x30+slot*20
            f.put(field,f.descriptor(key))
            if not release_first:
                native.call(0xCD700,packet)
            ordinal=f.word(0x10D8C8)
            f.u.reg_write(UC_MIPS_REG_T0,0)
            assert native.call(0xC9564,(side,slot,14,0x1000))==1
            if release_first:
                native.call(0xCD700,packet)
            assert f.word(0x10D8C8)==2
            assert f.u.mem_read(0x10D0C8,16)==f.struct.pack('<4H',*packet)*2
            promoted=[]
            removed=[]
            operands=[]

            def observe(uc,pc,size,data):
                if pc==0xCE124:
                    promoted.append(f.word(0x10D8C8))
                elif pc==0xE0650 and uc.reg_read(UC_MIPS_REG_RA)==0xD35DC:
                    operands.append(tuple(uc.reg_read(reg) for reg in
                                          (UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2)))
                elif pc==0xE07A8 and f.word(field)&8191:
                    removed.append(len(promoted)-1)

            hooks=[f.u.hook_add(UC_HOOK_CODE,observe,begin=pc,end=pc)
                   for pc in (0xCE124,0xE0650,0xE07A8)]
            try:
                native.drain()
            finally:
                for hook in hooks:
                    f.u.hook_del(hook)
            assert promoted==[2,1],promoted
            assert removed==[0],removed
            assert operands and operands[0]==(side,slot,0),operands
            assert (removed[0]==ordinal)==release_first
            assert f.word(f.BASE+side*0xFAC+0x14)==1
            cases+=1
    print(f'PASS native FIFO ordinal disambiguates identical release packets: {cases} contrasts')


def run_hand_release_route():
    f.EXTRA_CODE_RANGES += ((0xC38D8,0xC39D4),(0xC31CC,0xC38D8),(0xDF624,0xDF794),(0xD9390,0xD9404))
    native.enable(0xC31CC)
    f.EXTRA_ENDPOINTS.update({0xE0F04:0,0xD87B8:1,0xFC0F0:1,0xC04EC:0})
    cases=0
    for side in (0,1):
        for slot in (0,3):
            for mode,replacement,destination in ((0,0,14),(1,0,14),(1,1,13),(1,1,12)):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8,0x10D06C),)
                f.u.mem_write(0x10CFA8,bytes(0xC4))
                key=258+side
                state=f.BASE+side*0xFAC
                f.put(state+0x0C,slot+1)
                for i in range(slot):
                    f.put(state+0x120+4*i,f.descriptor(270+i))
                f.put(state+0x120+4*slot,f.descriptor(key))
                f.EXTRA_ENDPOINTS.update({0xE0F04:replacement,0xFC1C8:int(destination==12)})
                native.call(0xC38D8,(side,slot,mode))
                assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))==(0x46|(side<<15),11,destination,key)
                assert [args for pc,args in f.calls if pc==0xC04EC]==[(side,5346,2,0)]
                assert f.word(0x10CFB0)==1
                assert bytes(f.u.mem_read(0x10CFB8,1))==bytes([0x1E])
                native.drain()
                assert f.word(state+0x0C)==slot
                count_offset={12:0x18,13:0x10,14:0x14}[destination]
                assert f.word(state+count_offset)==1
                array_offset={12:0x620,13:0x3A0,14:0x710}[destination]
                placed=f.word(state+array_offset)
                assert placed&8191==f.descriptor(key)&8191
                assert (((placed>>22)&255)<<1)|((placed>>13)&1)==key
                cases+=1
    print(f'PASS native hand release CMD 0x46 and non-discard notification: {cases} cases')

def run_departure_terminal_requests():
    from unicorn import UC_HOOK_CODE
    from unicorn.mips_const import (
        UC_MIPS_REG_S0, UC_MIPS_REG_S3, UC_MIPS_REG_S4,
        UC_MIPS_REG_S5, UC_MIPS_REG_S7, UC_MIPS_REG_S8,
    )

    f.EXTRA_CODE_RANGES += ((0xC76EC, 0xC77CC),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    f.NATIVE_HELPERS.discard(0x49E40)
    for state in (0, 1, 2, 3):
        for code in (0x16, 0x1B):
            native.setup()
            stack = f.STACK
            payload = 258 | (1 << 15) | (14 << 19) | (3 << 17)
            for offset, value in ((112, code), (208, 5224), (216, payload)):
                f.put(stack + offset, value)
            for reg, value in ((UC_MIPS_REG_S0, state), (UC_MIPS_REG_S3, 1),
                               (UC_MIPS_REG_S4, 6092), (UC_MIPS_REG_S5, 0),
                               (UC_MIPS_REG_S7, 5), (UC_MIPS_REG_S8, 258),
                               (f.UC_MIPS_REG_SP, stack)):
                f.u.reg_write(reg, value)
            f.calls.clear()
            handle = f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(),
                                  begin=0xC77C4, end=0xC77C8)
            f.u.emu_start(0xC76EC, f.STOP, count=100)
            f.u.hook_del(handle)
            calls = [args[:3] for pc, args in f.calls if pc == 0x49E40]
            if state == 1:
                slot = (payload >> 19) & 15
                assert calls == [((1 << 31) | (code << 25) | (2 << 21) |
                                  (slot << 16) | 6092, 258, payload)]
            elif state == 3:
                assert calls == [((code << 25) | (1 << 21) | (5 << 16) | 6092, 258, payload)]
            else:
                assert not calls
    print('PASS 5G10.437: eight native terminal departure queue argument cases')


def run_deck_destination_request():
    from unicorn.mips_const import UC_MIPS_REG_S3, UC_MIPS_REG_S4, UC_MIPS_REG_S8

    f.EXTRA_CODE_RANGES += ((0xC6524, 0xC6588),)
    f.EXTRA_ENDPOINTS[0x49E40] = 1
    for side in (0, 1):
        for code in (0x16, 0x1B):
            for destination in (12, 13):
                for active in (False, True):
                    native.setup()
                    f.calls.clear()
                    record = 0x201420
                    key = 258 + side
                    payload = (destination << 19) | key | (side << 9)
                    f.put(record + 8, int(active))
                    for offset, value in ((112, code), (212, record), (216, payload)):
                        f.put(f.STACK + offset, value)
                    for reg, value in ((UC_MIPS_REG_S3, side), (UC_MIPS_REG_S4, 6092),
                                       (UC_MIPS_REG_S8, key), (f.UC_MIPS_REG_SP, f.STACK)):
                        f.u.reg_write(reg, value)
                    f.u.emu_start(0xC6524, 0xC6588, count=1000)
                    assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0xC6588
                    expected = side << 31 | code << 25 | 0x004D0000 | 6092
                    assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                        [(expected, key, payload)] if destination == 13 and active else [])
    print("PASS 16 G1 Deck destination requests with Fusion Deck and inactive controls")


if __name__ == '__main__':
    run()
    run(replace_source=True)
    run_packet_alias()
    run_helper_wrappers()
    run_helper_wrappers(missing=True)
    run_departure_destination()
    run_cause_payload_comparison()
    run_release_flag_comparison()
    run_battle_buffer_cmd46()
    run_release_fifo_ordinal()
    run_hand_release_route()
    run_direct_banish_append()
    run_destruction_substitution()
    run_card_specific_marked_movement()
    run_departure_terminal_requests()
    run_deck_destination_request()
