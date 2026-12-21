#!/usr/bin/env python3
"""Two dynamic notification sites: early phase end and position variants."""
from test_native_attack_group0_matcher_mips import f, native


def run():
    f.EXTRA_CODE_RANGES += ((0x3E614, 0x3E63C), (0x838F0, 0x83934), (0xA9E94, 0xAA018))
    cases = 0
    for side in (0, 1):
        for phase in (0, 2, 4):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(0x111C60, side)
            f.put(0x111C6C, phase)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(f.UC_MIPS_REG_V0, 0x110000)
            f.u.emu_start(0x3E614, 0x3E63C, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x3E63C
            assert f.word(0x10CFB0) == int(phase in (2, 4))
            if phase in (2, 4):
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x03'
                assert f.word(0x10CFD8) == 0 and f.word(0x10D060) == 1 - side
            cases += 1
        for old_face, new_face in ((0, 0), (1, 0), (0, 1), (1, 1)):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            payload = 258 + side
            f.put(f.STACK + 28, payload)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(f.UC_MIPS_REG_A0, new_face)
            f.u.reg_write(f.UC_MIPS_REG_V1, old_face)
            f.u.emu_start(0x838F0, 0x83934, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x83934
            code = 11 if old_face == new_face else 9 if not new_face else 0
            assert f.word(0x10CFB0) == int(bool(code))
            if code:
                assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([code])
                assert f.word(0x10CFD8) == payload
            cases += 1
    print(f'PASS 5G10.249: {cases} original phase and position notification contrasts')


def run_final():
    from unicorn.mips_const import UC_MIPS_REG_S1, UC_MIPS_REG_S2

    f.EXTRA_CODE_RANGES += ((0x3E6BC, 0x3E7AC),)
    f.EXTRA_ENDPOINTS.update({0x49E40: 0, 0xDF3F0: 0})
    cases = 0
    for side in (0, 1):
        for phase in (0, 2, 4):
            for active, accepted in ((False, False), (True, False), (True, True)):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
                f.u.mem_write(0x10CFA8, bytes(0xC4))
                f.put(0x111C60, side)
                f.put(0x111C6C, phase)
                f.snapshot_queries[(0xDF3F0, (side, 4))] = 6484
                f.snapshot_queries[0x49E40] = int(accepted)
                native.q.field(side, 4, 6484, active=int(active))
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.reg_write(f.UC_MIPS_REG_V0, 0x110000)
                f.u.reg_write(UC_MIPS_REG_S1, side * 0xFAC)
                f.u.reg_write(UC_MIPS_REG_S2, side)
                f.executed.clear()
                f.calls.clear()
                f.u.emu_start(0x3E6BC, 0x3E7A8, count=1000)
                eligible = phase in (2, 4)
                requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
                if eligible and active:
                    assert len(requests) == 1
                    assert requests[0][0] == side << 31 | 0x00600000 | 4 << 16 | 6484
                    assert requests[0][2] == 0
                else:
                    assert not requests
                published = eligible and not accepted
                assert (0x3E79C in f.executed) == published
                assert f.word(0x10CFB0) == int(published)
                if published:
                    assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x04'
                    assert f.word(0x10CFD8) == 0
                cases += 1
    print(f'PASS 5G10.306: {cases} final Main Phase native publication cases')


def run_draw_phase():
    from unicorn.mips_const import UC_MIPS_REG_S2

    f.EXTRA_CODE_RANGES += ((0x3AF98, 0x3B02C),)
    f.EXTRA_ENDPOINTS[0xBE2B8] = 0
    for side in (0, 1):
        native.setup()
        f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x111C90, 0x111C94))
        f.u.mem_write(0x10CFA8, bytes(0xC4))
        f.put(0x111C60, side)
        f.put(0x111C90, 4)
        f.put(0x10CE68, 0x1234)
        f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
        f.u.reg_write(UC_MIPS_REG_S2, side)
        f.calls.clear()
        f.u.emu_start(0x3AF98, 0x3B02C, count=1000)
        assert [args[:3] for pc, args in f.calls if pc == 0xBE2B8] == [(side, 1, 0)]
        assert f.word(0x111C90) == 5 and f.word(0x10CFB0) == 0

        f.calls.clear()
        f.u.emu_start(0x3AFC4, 0x3B02C, count=1000)
        assert not any(pc == 0xBE2B8 for pc, _ in f.calls)
        assert f.word(0x111C90) == 6 and f.word(0x10CE68) == 0
        assert f.word(0x10CFB0) == 1
        assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x01'
        assert f.word(0x10CFD8) == 0
    print('PASS 5G10.307: draw request and draw-phase publication are separate on both sides')


def run_draw_skip():
    f.EXTRA_CODE_RANGES += ((0x3A98C,0x3AB00),(0x3B02C,0x3B050))
    f.EXTRA_ENDPOINTS.update({0x3A8B8:0,0x4589C:0,0xC0AF4:0})
    f.NATIVE_HELPERS.discard(0xC0AF4)
    for side in (0,1):
        for flags, record in ((0,0),(1,0),(1<<24,0),(0,5375),(0,5448),(1<<23,0)):
            native.setup()
            f.EXTRA_ENDPOINTS[0xDADC0]=lambda uc,args: int(args[:3]==(side,11,record))
            f.put(0x111C60,side)
            f.put(0x111C90,0)
            f.put(f.BASE+side*0xFAC+0x11C,flags)
            f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
            f.calls.clear()
            stop=0x3B02C if flags&0x1000001 or record else 0x3AAE4
            f.u.emu_start(0x3A98C,stop,count=500)
            skipped=stop==0x3B02C
            assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
            assert [args[:3] for pc,args in f.calls if pc==0xC0AF4]==(
                [(side,0,0)] if skipped else [])
    print('PASS 5G10.526: native Draw Phase skip flags and player records, both sides')


def run_standby_skip():
    f.EXTRA_CODE_RANGES += ((0x405C4,0x40760),(0x417F0,0x41820))
    f.EXTRA_ENDPOINTS[0x4589C]=0
    assert f.word(0x10AC88)==0x405C4
    for side in (0,1):
        for flag,record in ((0,0),(1,0),(0,1),(1,1)):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C90,0x111C94),)
            f.EXTRA_ENDPOINTS[0xDAFF0]=record
            f.put(0x111C60,side)
            f.put(0x111C90,0)
            f.put(f.BASE+side*0xFAC+0x11C,flag<<24)
            f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
            f.calls.clear()
            stop=0x417F0 if flag or record else 0x40744
            f.u.emu_start(0x405C4,stop,count=500)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
            assert f.word(0x111C90)==(200 if flag or record else 0)
            assert [args[:2] for pc,args in f.calls if pc==0x4589C]==(
                [(side,308)] if record and not flag else [])
    print('PASS 5G10.527: Standby skip transitions to stage 200 on both native routes')


def run_main1_skip():
    f.EXTRA_CODE_RANGES += ((0x481E0,0x4827C),(0x3E208,0x3E330),(0x3E7A8,0x3E7C4))
    f.NATIVE_HELPERS.discard(0xCD700)
    assert f.word(0x10AC8C)==0x3E208
    for side in (0,1):
        for flags, record in ((0,0),(1<<24,0),(0,5041),(1<<24,5041),(1<<23,0)):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C8C,0x111C94),(0x111CA4,0x111CA8))
            f.EXTRA_ENDPOINTS[0xDADC0]=lambda uc,args: int(args[:3]==(side,11,record))
            f.put(0x111C60,side)
            f.put(0x111C8C,3)
            f.put(0x111C90,0)
            f.put(f.BASE+side*0xFAC+0x11C,flags)
            if flags&(1<<24):
                native.call(0x481E0,())
                assert f.word(0x111C8C)==4 and f.word(0x111C90)==0
                assert not any(pc==0xCD700 for pc,_ in f.calls)
            elif record:
                assert native.call(0x3E208,())==0
                assert not any(pc==0xCD700 for pc,_ in f.calls)
                assert f.word(0x111C90)==10, f.word(0x111C90)
            else:
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.calls.clear()
                stop=0x3E32C
                f.u.emu_start(0x3E208,stop,count=300)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop-4,stop)
                assert [args for pc,args in f.calls if pc==0xCD700]==[(0x0E|side<<15,0,0,0)]
                assert f.word(0x111C90)==0
    print('PASS 5G10.528: Main Phase 1 skip advances scheduler, unlike record or normal entry')


def run_end_skip():
    f.EXTRA_ENDPOINTS.pop(0x3D594,None)
    f.EXTRA_CODE_RANGES += ((0x3D594,0x3D738),(0x3E064,0x3E094))
    f.NATIVE_HELPERS.discard(0xCD700)
    f.EXTRA_ENDPOINTS.update({0x3D020:1,0xA9E94:0})
    assert f.word(0x10AC90)==0x3D594
    for side in (0,1):
        for flags in (0,1<<23,1<<24):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C90,0x111C9C),(0x10CE68,0x10CE6C))
            f.put(0x111C60,side)
            f.put(f.BASE+side*0xFAC+0x11C,flags)
            f.put(0x111C90,0)
            assert native.call(0x3D594,())==0
            assert f.word(0x111C90)==1
            skipped=flags==(1<<24)
            assert [args for pc,args in f.calls if pc==0xCD700]==(
                [] if skipped else [(0x11|side<<15,0,0,0)])
            assert native.call(0x3D594,())==0
            assert f.word(0x111C90)==2
            assert [args[:2] for pc,args in f.calls if pc==0xA9E94]==(
                [] if skipped else [(0x05,0)])
    f.EXTRA_ENDPOINTS.pop(0xA9E94)
    print('PASS 5G10.529: End Phase skip suppresses both native entry and publication')


def run_turn_skip_application():
    f.EXTRA_CODE_RANGES += ((0x3E094,0x3E208),)
    f.NATIVE_HELPERS.add(0xC0AF4)
    f.NATIVE_HELPERS.discard(0xCD700)
    f.EXTRA_ENDPOINTS.pop(0xC0AF4,None)
    assert f.word(0x10A21C+0x22*4)==0xCDB1C
    assert (f.word(0xCDB1C),f.word(0xCDB20))==(0x0C035754,0)
    for side in (0,1):
        for record,old in ((0,0),(1,0),(1,1)):
            native.setup()
            state=f.BASE+side*0xFAC+0x11C
            f.EXTRA_WRITE_RANGES += ((state,state+4),)
            f.EXTRA_ENDPOINTS[0xDADC0]=lambda uc,args: record if args[:3]==(side,11,4950) else 0
            f.put(0x111C60,side)
            f.put(0x111C90,1)
            f.put(state,old<<24)
            assert native.call(0x3E094,())==1
            packets=[args for pc,args in f.calls if pc==0xCD700 and args[0]&0x7FFF==0x22]
            expected=(0x22|side<<15,24,1,0)
            assert packets==([expected] if record and not old else [])
            assert f.word(state)==old<<24
            if packets:
                f.u.mem_write(0x10D0C0,f.struct.pack('<4H',*expected))
                f.put(0x10D8CC,1)
                native.call(0xCD8C4,())
                assert f.word(state)==1<<24 and f.word(0x10D8CC)==0
    print('PASS 5G10.530: native turn-start record condition and skip flag application')


def run_standby_completion():
    f.EXTRA_CODE_RANGES += ((0x405C4,0x41820),(0x481E0,0x4827C))
    f.EXTRA_ENDPOINTS.pop(0x405C4,None)
    f.EXTRA_ENDPOINTS.update({0xDAFF0:0,0xDADC0:0,0xB95F4:0,0xB939C:0})
    for side in (0,1):
        for start in (150,200):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C8C,0x111C94),)
            f.put(0x111C60,side)
            f.put(0x111C8C,2)
            f.put(0x111C90,start)
            if start==150:
                assert native.call(0x481E0,())==0
                assert (f.word(0x111C8C),f.word(0x111C90))==(2,200)
            assert native.call(0x481E0,())==0
            assert (f.word(0x111C8C),f.word(0x111C90))==(2,201)
            assert native.call(0x481E0,())==0
            assert (f.word(0x111C8C),f.word(0x111C90))==(3,0)
    print('PASS 5G10.532: Standby tail runs shared cleanup and advances scheduler once')


def run_draw_completion():
    f.EXTRA_CODE_RANGES += ((0x3A98C,0x3AA1C),(0x3AFC4,0x3B050),(0x481E0,0x4827C))
    f.EXTRA_ENDPOINTS.update({0xDADC0:0,0xA9E94:0})
    f.EXTRA_ENDPOINTS.pop(0x3A98C,None)
    assert f.word(0x10AC84)==0x3A98C
    assert (f.word(0x100320+7*4),f.word(0x100320+8*4))==(0x3AFC4,0x3AFF4)
    for side in (0,1):
        for pending in (0,1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C8C,0x111C94),(0x10CE68,0x10CE6C))
            f.put(0x111C60,side)
            f.put(0x111C8C,1)
            f.put(0x111C90,7)
            assert native.call(0x481E0,())==0
            assert (f.word(0x111C8C),f.word(0x111C90))==(1,8)
            assert [args[:2] for pc,args in f.calls if pc==0xA9E94]==[(1,0)]
            f.put(0x10CE68,pending)
            assert native.call(0x481E0,())==0
            assert (f.word(0x111C8C),f.word(0x111C90))==(1,7 if pending else 9)
            if pending:
                assert native.call(0x481E0,())==0
                assert (f.word(0x111C8C),f.word(0x111C90))==(1,8)
                assert native.call(0x481E0,())==0
                assert (f.word(0x111C8C),f.word(0x111C90))==(1,9)
            assert native.call(0x481E0,())==0
            assert (f.word(0x111C8C),f.word(0x111C90))==(2,0)
    print('PASS 5G10.533: Draw Phase completes after publication and pending-response loop')


def run_end_completion():
    f.EXTRA_CODE_RANGES += ((0x3D594,0x3D714),(0x3DFE8,0x3E094),(0x481E0,0x4827C))
    f.EXTRA_ENDPOINTS.pop(0x3D594,None)
    assert f.word(0x10AC90)==0x3D594
    for side in (0,1):
        for pending in (0,1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C8C,0x111C9C),)
            f.EXTRA_ENDPOINTS.update({0x3D020:1,0xDADC0:0})
            f.put(0x111C60,side)
            f.put(0x111C8C,4)
            f.put(0x111C90,20)
            f.put(0x111C94,5)
            assert native.call(0x481E0,())==0
            assert (f.word(0x111C8C),f.word(0x111C90),f.word(0x111C94))==(4,21,0)
            if pending:
                f.EXTRA_ENDPOINTS[0x3D020]=0
                assert native.call(0x481E0,())==0
                assert (f.word(0x111C8C),f.word(0x111C90))==(4,21)
            f.EXTRA_ENDPOINTS[0x3D020]=1
            assert native.call(0x481E0,())==0
            assert (f.word(0x111C8C),f.word(0x111C90))==(5,0)
    print('PASS 5G10.534: End Phase cleanup and completion survive the native wait gate')


def run_main_completion():
    f.EXTRA_CODE_RANGES += ((0x3E208,0x3E330),(0x3E6BC,0x3E7C4),(0x481E0,0x4827C))
    f.EXTRA_ENDPOINTS.pop(0x3E208,None)
    f.EXTRA_ENDPOINTS.update({0xDADC0:0,0xA9E94:0})
    for side in (0,1):
        for phase in (0,2,4):
            for accepted in (0,1):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x111C8C,0x111C94),)
                f.EXTRA_ENDPOINTS[0xDF3F0]=lambda uc,args: 6484 if args[:2]==(side,4) else 0
                f.EXTRA_ENDPOINTS[0x49E40]=accepted
                native.q.field(side,4,6484,active=1)
                f.put(0x111C60,side)
                f.put(0x111C6C,phase)
                f.put(0x111C8C,3)
                f.put(0x111C90,30)
                assert native.call(0x481E0,())==0
                waiting=phase in (2,4) and accepted
                assert (f.word(0x111C8C),f.word(0x111C90))==((3,30) if waiting else (4,0))
                assert [args[:2] for pc,args in f.calls if pc==0xA9E94]==(
                    [(4,0)] if phase in (2,4) and not accepted else [])
    print('PASS 5G10.535: final Main Phase publication and scheduler completion by route')


def run_battle_protection():
    f.EXTRA_CODE_RANGES += ((0x81730,0x81774),)
    f.NATIVE_HELPERS.add(0xC0AF4)
    f.NATIVE_HELPERS.discard(0xCD700)
    f.EXTRA_ENDPOINTS.pop(0xC0AF4,None)
    assert f.word(0x8175C)==0x0C0302BD
    for side in (0,1):
        for blocked,already_active in ((0,0),(1,0),(0,1)):
            native.setup()
            ctx=f.STACK+256
            state=f.BASE+side*0xFAC+0x11C
            f.u.mem_write(ctx,bytes((0,0,side,0,blocked<<2)))
            f.EXTRA_WRITE_RANGES += ((state,state+4),)
            before=(1<<24)|(already_active<<23)
            f.put(state,before)
            assert native.call(0x81730,(ctx,))==0
            packets=[args for pc,args in f.calls if pc==0xCD700]
            should_apply=not blocked and not already_active
            packet=(0x22|side<<15,23,1,0)
            assert packets==([packet] if should_apply else [])
            assert f.word(state)==before
            if should_apply:
                f.u.mem_write(0x10D0C0,f.struct.pack('<4H',*packet))
                f.put(0x10D8CC,1)
                native.call(0xCD8C4,())
                assert f.word(state)==before|(1<<23) and f.word(0x10D8CC)==0
    print('PASS 5G10.537: Waboku resolver sets and commits only battle protection')


def run_alternate_publishers():
    from unicorn.mips_const import UC_MIPS_REG_S1

    # Stop at the first instruction after each publisher. The stage inputs
    # model the values loaded by the original enclosing state machines.
    routes = (
        (0x10BC, 0x1184, 1, 3),
        (0x406EC, 0x40848, 2, 2),
        (0x3D660, 0x3D714, 1, 5),
    )
    for start, stop, stage, code in routes:
        f.EXTRA_CODE_RANGES += ((start, stop),)
        for side in (0, 1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C),)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(0x111C60, side)
            f.put(0x10C38C, stage)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(f.UC_MIPS_REG_V1, stage)
            f.u.reg_write(UC_MIPS_REG_S1, 0)
            f.u.emu_start(start, stop, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
            assert f.word(0x10CFB0) == 1
            assert bytes(f.u.mem_read(0x10CFB8, 1)) == bytes([code])
            assert f.word(0x10CFD8) == 0
    print('PASS 5G10.360: six alternate phase publisher cases (raw 3, 2, 5)')


def run_indirect_raw3():
    f.EXTRA_CODE_RANGES += ((0x10A8, 0x1218), (0x1218, 0x12D8))
    f.EXTRA_ENDPOINTS[0x3A760] = 0
    for side in (0, 1):
        for index in (3, 6, 9):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x10C384, 0x10C394))
            assert f.word(0x10AAC8 + index * 4) == (0 if index == 9 else 0x10A8)
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(0x111C60, side)
            f.put(0x10C388, index)
            f.put(0x10C38C, 1)
            assert native.call(0x1218, ()) == int(index == 9)
            assert f.word(0x10C388) == index
            assert f.word(0x10C38C) == (1 if index == 9 else 2)
            assert f.word(0x10CFB0) == int(index != 9)
            if index == 9:
                assert 0x117C not in f.executed
                continue
            assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x03'
            assert f.word(0x10CFD8) == 0
            assert native.call(0x1218, ()) == 0
            assert [args[0] for pc, args in f.calls if pc == 0x3A760] == [side]
            assert f.word(0x10CFB0) == 1
    print('PASS 5G10.361: indirect raw-3 dispatch at indices 3 and 6, null control at 9')


def run_outer_phase_routes():
    f.EXTRA_CODE_RANGES += ((0x3E208, 0x3E7C4),)
    f.EXTRA_ENDPOINTS.update({0xDADC0: 0, 0x30EC8: 0})
    for side in (0, 1):
        for mode, outer, index, expected_outer, publisher in (
            (1, 2, 3, 2, 0x117C),
            (1, 2, 6, 2, 0x117C),
            (1, 2, 9, 30, None),
            (0, 2, 3, 3, None),
            (0, 21, 3, 22, 0x3E634),
        ):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x10C384, 0x10C394),
                                     (0x111C90, 0x111C94))
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(0x111C60, side)
            f.put(0x111C6C, 2)
            f.put(0x111C90, outer)
            f.put(0x10C088 + side * 4, mode)
            f.put(0x10C388, index)
            f.put(0x10C38C, 1)
            assert native.call(0x3E208, ()) == 0
            assert f.word(0x111C90) == expected_outer
            assert [pc for pc in f.executed if pc in (0x117C, 0x3E634)] == (
                [] if publisher is None else [publisher])
            assert f.word(0x10CFB0) == int(publisher is not None)
    print('PASS 5G10.362: 10 original outer phase dispatch cases')


def run_raw3_index_sequence(commit_phase=False):
    f.EXTRA_CODE_RANGES += ((0xB88, 0xCA0), (0xEB8, 0xFC0))
    f.EXTRA_ENDPOINTS.update({0x3A760: 1, 0xCD700: 0, 0x26CC: 0,
                              0x1C294: 0, 0x1CA34: 0, 0xA84C: 0,
                              0xCA0: 0, 0x31DDC: 1, 0x31F4C: 0,
                              0x1C8F4: 0})
    f.EXTRA_CODE_RANGES += ((0xCD8C4, 0xCDF90), (0xD5A50, 0xD5B1C))
    f.EXTRA_ENDPOINTS.update({0xF7588: 0, 0xD95C8: 0})
    for side in (0, 1):
        native.setup()
        f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x10C384, 0x10C394),
                                 (0x111C9C, 0x111CA4), (0x111C6C, 0x111C70),
                                 (0x10D8CC, 0x10D8D4))
        assert f.word(0x10A21C + 0x10 * 4) == 0xCD9FC
        f.u.mem_write(0x10CFA8, bytes(0xC4))
        f.put(0x111C60, side)
        f.put(0x111C6C, 2)
        f.put(0x10C388, 3)
        f.put(0x10C38C, 1)
        emitted = []
        for _ in range(16):
            index = f.word(0x10C388)
            native.call(0x1218, ())
            if 0x117C in f.executed:
                emitted.append((index, f.word(0x111C6C)))
            packets = [args for pc, args in f.calls if pc == 0xCD700]
            if packets and commit_phase:
                assert packets == [(0x10 | side << 15, 0, 0, 0)]
                f.u.mem_write(0x10D0C0, f.struct.pack('<4H', *packets[0]))
                native.call(0xCD8C4, ())
                assert [args for pc, args in f.calls if pc == 0xF7588] == [(4, side, 4, 0)]
                assert f.word(0x111C6C) == 4
            if len(emitted) == 2:
                break
        assert emitted == [(3, 2), (6, 4 if commit_phase else 2)]
    if commit_phase:
        print('PASS 5G10.364: original CMD 0x10 dispatch separates phase 2 and 4')
    else:
        print('PASS 5G10.363: both alternate publishers reached by the same dispatcher sequence')


def run_standby_queue_before_notification():
    from unicorn.mips_const import UC_MIPS_REG_S0

    f.EXTRA_CODE_RANGES += ((0x3FD9C, 0x3FF18), (0x407D0, 0x4086C), (0x406EC, 0x406F8))
    f.EXTRA_ENDPOINTS.update({0xDF3F0: 0, 0x49E40: 0})
    for side in (0, 1):
        for enabled in (False, True):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x10CE68, 0x10CE6C),
                                     (0x111C90, 0x111C9C))
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(0x111C60, side)
            f.put(0x111C90, 1)
            f.put(0x111C94, 32)
            f.put(0x111C98, 4)
            assert f.word(0x1004C8 + 32 * 4) == 0x3FD9C
            f.snapshot_queries[(0xDF3F0, (side, 4))] = 6167
            field = f.BASE + side * 0xFAC + 4 * 20
            f.u.mem_write(field + 0x38, f.struct.pack('<H', int(enabled)))
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(UC_MIPS_REG_S0, side)
            f.u.reg_write(f.UC_MIPS_REG_V0, 0x100000)
            f.u.reg_write(f.UC_MIPS_REG_V1, 32)
            f.calls.clear()
            stop = 0x417F0 if enabled else 0x40810
            f.u.emu_start(0x407D0, stop, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop, stop - 4)
            requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
            assert requests == ([((side << 31) | 0x04240000 | 6167, 0, 0)] if enabled else [])
            assert f.word(0x10CFB0) == 0
            assert f.word(0x111C94) == (32 if enabled else 33)

            # Skip the remaining stage-1 entries to isolate its tail.
            f.put(0x111C94, 67)
            f.u.emu_start(0x40810, 0x417F0, count=1000)
            assert f.word(0x111C90) == 2 and f.word(0x10CFB0) == 0
            f.u.reg_write(f.UC_MIPS_REG_V1, 2)
            f.u.emu_start(0x406EC, 0x417F0, count=1000)
            assert f.word(0x111C90) == 3 and f.word(0x10CFB0) == 1
            assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x02'
    print('PASS 5G10.365: four native Standby candidate and notification contrasts')


def run_end_notification_before_queue():
    from unicorn.mips_const import UC_MIPS_REG_S1, UC_MIPS_REG_S5

    f.EXTRA_CODE_RANGES += ((0x3D704, 0x3D738), (0x3DEFC, 0x3DF28),
                            (0x3B664, 0x3B7D0))
    for turn_side in (0, 1):
        for enabled in (False, True):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (0x10CE68, 0x10CE6C),
                                     (0x111C90, 0x111C9C))
            f.u.mem_write(0x10CFA8, bytes(0xC4))
            f.put(0x111C60, turn_side)
            f.put(0x111C90, 1)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(UC_MIPS_REG_S1, 0)
            f.u.reg_write(f.UC_MIPS_REG_A0, 5)
            f.calls.clear()
            f.u.emu_start(0x3D704, 0x3E064, count=1000)
            assert f.word(0x111C90) == 2
            assert f.word(0x10CFB0) == 1
            assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x05'
            assert not any(pc == 0x49E40 for pc, _ in f.calls)

            # Enter the later table at the End Phase callback and final slot.
            owner = 1 - turn_side
            assert f.word(0x100374 + 6 * 4) == 0x3B664
            f.put(0x111C90, 11)
            f.put(0x111C98, 9)
            f.snapshot_queries[(0xDF3F0, (owner, 4))] = 6106
            field = f.BASE + owner * 0xFAC + 4 * 20
            f.u.mem_write(field + 0x38, f.struct.pack('<H', int(enabled)))
            f.u.reg_write(f.UC_MIPS_REG_V0, 0x100000)
            f.u.reg_write(f.UC_MIPS_REG_V1, 6)
            f.u.reg_write(UC_MIPS_REG_S5, turn_side)
            stop = 0x3E064 if enabled else 0x3DF24
            f.u.emu_start(0x3DEFC, stop, count=1000)
            requests = [args[:3] for pc, args in f.calls if pc == 0x49E40]
            assert requests == ([((owner << 31) | 0x0A240000 | 6106, 0, 0)] if enabled else [])
            assert f.word(0x10CFB0) == 1
    print('PASS 5G10.366: four End Phase notification and later G1 cases')


def run_phase_scheduler_index():
    f.EXTRA_CODE_RANGES += ((0x481E0, 0x4827C),)
    for phase in (2, 3, 4):
        for table_index in (2, 3, 4):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C8C, 0x111C94),)
            f.put(0x111C6C, phase)
            f.put(0x111C8C, table_index)
            f.put(0x111C90, 12)
            targets = (0x405C4, 0x3E208, 0x3D594)
            assert tuple(f.word(0x10AC80 + 4 * index) for index in (2, 3, 4)) == targets
            f.EXTRA_ENDPOINTS.update({0xDADC0: 0, **dict.fromkeys(targets, 1)})
            assert native.call(0x481E0, ()) == 0
            assert [pc for pc, _ in f.calls if pc in targets] == [targets[table_index - 2]]
            assert f.word(0x111C8C) == table_index + 1
            assert f.word(0x111C90) == 0
            assert f.word(0x111C6C) == phase
    print('PASS 5G10.398: nine native scheduler index and visible phase contrasts')


def run_battle_entry_producer():
    f.EXTRA_ENDPOINTS.pop(0x3E208, None)
    f.EXTRA_ENDPOINTS.pop(0x3A760, None)
    f.EXTRA_CODE_RANGES += ((0x3A760, 0x3A7C8), (0x32920, 0x32A7C))
    f.EXTRA_ENDPOINTS.update({0xDB14C: 0xFFFFFFFF, 0xC16C8: 0, 0x4589C: 0})
    for side in (0, 1):
        for prevented in (0, 1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C90, 0x111CA8),)
            f.put(0x111C60, side)
            f.put(0x111C90, 22)
            f.put(0x111C9C, 0)
            f.put(0x111CA0, 0)
            f.put(0x111CA4, 0)
            f.EXTRA_ENDPOINTS[0x31F00] = prevented
            assert f.word(0x10AB3C) == 0x32920
            assert native.call(0x3E208, ()) == 0
            assert 0x3E658 in f.executed and 0x32920 in f.executed
            packets = [args for pc, args in f.calls if pc == 0xCD700]
            if prevented:
                assert not packets
                assert f.word(0x111C9C) == 13 and f.word(0x111CA4) == 1
            else:
                assert [p for p in packets if p[0] & 0x7FFF == 0x0F] == [
                    (0x0F | side << 15, 0, 0, 0)]
                assert f.word(0x111CA0) == 0 and f.word(0x111C9C) == 1
    print('PASS 5G10.399: four native battle-stage permission and scheduling cases')


def run_phase_setup_direct():
    from unicorn.mips_const import UC_MIPS_REG_S1

    f.EXTRA_CODE_RANGES += ((0x462E0, 0x463CC),)
    source = 0x201400

    def prefix_compare(uc, args):
        assert args[:3] == (source, 0x10AB9C, 5)
        return int(bytes(uc.mem_read(source, 5)) != b'Phase')

    f.EXTRA_ENDPOINTS[0xFA2D8] = prefix_compare
    for text, phase, outer, inner in (
        (b'Phase=B', 3, 22, 1),
        (b'Phase=D', 0, 1, 8),
        (b'Other=B', 2, 17, 8),
    ):
        native.setup()
        f.EXTRA_WRITE_RANGES += ((0x111C6C, 0x111C70), (0x111C8C, 0x111CA0))
        f.put(0x111C6C, 2)
        f.put(0x111C90, 17)
        f.put(0x111C9C, 8)
        f.u.mem_write(source, text + b'\0')
        f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
        f.u.reg_write(UC_MIPS_REG_S1, source)
        f.u.reg_write(f.UC_MIPS_REG_A1, 0x110000)
        f.calls.clear()
        f.u.emu_start(0x462E0, 0x46C90, count=1000)
        assert f.u.reg_read(f.UC_MIPS_REG_PC) in (0x46C8C, 0x46C90)
        assert (f.word(0x111C6C), f.word(0x111C90), f.word(0x111C9C)) == (phase, outer, inner)
        assert not any(pc == 0xCD700 for pc, _ in f.calls)
    print('PASS 5G10.401: three text setup cases distinguish direct phase assignment')


def run_main_entry_producers():
    for side in (0, 1):
        for outer, blocked, expected in (
            (0, False, [(0x0E | side << 15, 0, 0, 0)]),
            (0, True, []),
            (22, False, [(0x10 | side << 15, 0, 0, 0)]),
            (22, True, []),
        ):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C90, 0x111CA8), (0x111CC8, 0x111CCC))
            f.put(0x111C60, side)
            f.put(0x111C90, outer)
            f.put(0x111CA4, int(blocked))
            f.put(f.BASE + side * 0xFAC + 0x11C, 0)
            f.EXTRA_ENDPOINTS.update({0xDADC0: int(blocked and outer == 0), 0x3A760: 1})
            native.call(0x3E208, ())
            assert [args for pc, args in f.calls if pc == 0xCD700] == expected
            assert f.word(0x111C90) == (10 if blocked and outer == 0 else
                                      22 if blocked else 1 if outer == 0 else 2)
    print('PASS 5G10.402: eight native Main Phase producer contrasts')


def run_end_entry_producer():
    from unicorn.mips_const import UC_MIPS_REG_S1, UC_MIPS_REG_S5

    f.EXTRA_CODE_RANGES += ((0x3D6AC, 0x3D704),)
    for side in (0, 1):
        for alternate in (0, 1):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C90, 0x111C9C),)
            f.put(0x111C90, 0)
            f.put(0x111C94, 8)
            f.put(0x111C98, 9)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(UC_MIPS_REG_S1, alternate)
            f.u.reg_write(UC_MIPS_REG_S5, side)
            f.calls.clear()
            f.u.emu_start(0x3D6AC, 0x3E064, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x3E064
            assert [args for pc, args in f.calls if pc == 0xCD700] == (
                [] if alternate else [(0x11 | side << 15, 0, 0, 0)])
            assert (f.word(0x111C90), f.word(0x111C94), f.word(0x111C98)) == (1, 0, 0)
    print('PASS 5G10.404: four End Phase entry producer contrasts')


def run_initial_phase_entries():
    from unicorn.mips_const import UC_MIPS_REG_S0, UC_MIPS_REG_S2

    f.EXTRA_CODE_RANGES += ((0x3AAE4, 0x3AB48), (0x40744, 0x40794))
    for side in (0, 1):
        for standby in (False, True):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C90, 0x111C9C),)
            f.put(0x111C90, 0)
            f.put(0x111C94, 7)
            f.put(0x111C98, 8)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(UC_MIPS_REG_S0 if standby else UC_MIPS_REG_S2, side)
            f.calls.clear()
            start, stop = (0x40744, 0x417F0) if standby else (0x3AAE4, 0x3B02C)
            f.u.emu_start(start, stop, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
            high = side << 15
            expected = [(0x0D | high, 0, 0, 0)] if standby else [
                (0x0C | high, 0, 0, 0), (0x28 | high, 13, 0, 0)]
            assert [args for pc, args in f.calls if pc == 0xCD700] == expected
            assert f.word(0x111C90) == 1
            assert (f.word(0x111C94), f.word(0x111C98)) == ((0, 0) if standby else (7, 8))
    print('PASS 5G10.405: four Draw and Standby entry producers')


def run_native_battle_entry_gate(site=0x3E658):
    from unicorn.mips_const import UC_MIPS_REG_S0

    f.EXTRA_ENDPOINTS.pop(0x32920, None)
    f.EXTRA_ENDPOINTS.pop(0x31F00, None)
    f.EXTRA_ENDPOINTS.pop(0x3A760, None)
    f.EXTRA_CODE_RANGES += ((0x31F00, 0x31F4C),)
    for side in (0, 1):
        for blocked_by in (0, 5793, 5378):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111C90, 0x111CA8),)
            f.put(0x111C60, side)
            f.put(0x111C90, 22)
            f.put(0x111C9C, 0)
            f.put(0x111CA0, 0)
            f.put(0x111CA4, 0)
            f.EXTRA_ENDPOINTS[0xDADC0] = lambda uc, args: int(args[2] == blocked_by)
            f.EXTRA_ENDPOINTS[0xDAFF0] = int(blocked_by == 5378)
            if site == 0x3EC4C:
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                f.u.reg_write(UC_MIPS_REG_S0, side)
                f.calls.clear()
                f.executed.clear()
                f.u.emu_start(site, 0x3ECD8, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x3ECD8
            elif site == 0x119C:
                f.put(0x10C38C, 2)
                assert native.call(0x10A8, ()) == 0
                assert 0x119C in f.executed
            else:
                assert native.call(0x3E208, ()) == 0
                assert 0x3E658 in f.executed
            assert 0x31F00 in f.executed
            assert [args[:3] for pc, args in f.calls if pc == 0xDADC0] == (
                ([(side, 11, 5041)] if site == 0x3E658 else []) + [(side, 11, 5793)])
            assert [args[:3] for pc, args in f.calls if pc == 0xDAFF0] == (
                [] if blocked_by == 5793 else [(side, 11, 5378)])
            packets = [args for pc, args in f.calls if pc == 0xCD700]
            assert [(p[0] & 0x7FFF) for p in packets].count(0x0F) == int(not blocked_by)
            assert f.word(0x111CA4) == int(bool(blocked_by))
            assert f.word(0x111C9C) == (13 if blocked_by else 1)
    print(f'PASS six original battle-entry rule gate cases (site={site:#x})')


def run_other_battle_dispatch_entries():
    from unicorn.mips_const import UC_MIPS_REG_S0

    f.EXTRA_CODE_RANGES += ((0x3A7C8, 0x3A8B8), (0x3EBF8, 0x3EC78))
    f.EXTRA_ENDPOINTS.update({0xC0A94: 0, 0xDADC0: 1, 0x32920: 0, 0x32A7C: 0})
    stage_six = None
    for side in (0, 1):
        native.setup()
        f.EXTRA_WRITE_RANGES += ((0x111C9C, 0x111CB0), (0x111D08, 0x111D0C),
                                 (0x10C5B4, 0x10C5B8))
        f.put(0x111D08, 0)
        f.put(0x111C60, side)
        assert native.call(0x3A7C8, (side, 0)) == 0
        assert f.word(0x111C9C) == 6 and f.word(0x111CA0) == 1
        assert f.word(0x111D08) == 1 and 0x3A884 not in f.executed
        stage_six = f.word(0x10AB3C + 6 * 4)
        f.EXTRA_ENDPOINTS[stage_six] = 0
        assert native.call(0x3A7C8, (side, 0)) == 0
        assert 0x3A884 in f.executed
        assert [pc for pc, _ in f.calls if pc in (stage_six, 0x32920)] == [stage_six]

        for mode in (0, 3):
            f.put(0x111C70, mode)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(UC_MIPS_REG_S0, side)
            f.u.emu_start(0x3EBF8, 0x3ECD8, count=1000)
            assert f.word(0x111C9C) == int(mode == 3)
            f.calls.clear()
            f.u.emu_start(0x3EC4C, 0x3ECD8, count=1000)
            assert [args[0] for pc, args in f.calls if pc == (0x32A7C if mode == 3 else 0x32920)] == [side]
    f.EXTRA_ENDPOINTS.pop(stage_six)
    print('PASS 5G10.411: native forced-stage and alternate battle dispatcher provenance')


def run_attack_post_response_record_gate():
    from unicorn.mips_const import UC_MIPS_REG_S0

    f.EXTRA_CODE_RANGES += ((0x350B4, 0x35128),)
    f.EXTRA_ENDPOINTS[0x42BCC] = 0
    for side in (0, 1):
        for slot in (0, 4):
            for occupancy, status in ((0, 0), (1, 0), (1, 2), (1, 32), (2, 32)):
                native.setup()
                record = f.BASE + side * 0xFAC + slot * 20
                f.u.mem_write(record + 0x38, f.struct.pack('<H', occupancy))
                f.put(record + 0x40, status)
                f.put(0x10C5BC, slot)
                f.u.reg_write(UC_MIPS_REG_S0, side)
                f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
                allowed = occupancy & (~1 if status & 34 else -1)
                stop = 0x35128 if allowed else 0x35370
                f.u.emu_start(0x350B4, stop, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop, stop - 4)
    print('PASS 5G10.413: 20 original post-response attack record gate cases')


def run_attack_post_response_target_gate():
    from unicorn.mips_const import UC_MIPS_REG_S3

    f.EXTRA_CODE_RANGES += ((0x35370, 0x353EC),)
    for side in (0, 1):
        for slot in (0, 4):
            for bypass, occupancy, status, proceeds in (
                (0, 0, 0, False),
                (0, 1, 0, True),
                (0, 1, 2, False),
                (0, 1, 32, False),
                (0, 2, 34, True),
                (1, 1, 0, False),
            ):
                native.setup()
                record = f.BASE + side * 0xFAC + slot * 20
                f.u.mem_write(record + 0x38, f.struct.pack('<H', occupancy))
                f.put(record + 0x40, status)
                f.put(0x10C5A8, bypass)
                f.put(0x10C5C0, slot)
                f.u.reg_write(UC_MIPS_REG_S3, side)
                stop = 0x353EC if proceeds else 0x35604
                f.u.emu_start(0x35370, stop, count=1000)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
    print('PASS 5G10.414: 24 original post-response target gate cases')


def run_battle_stage_five_flag_writer():
    from unicorn.mips_const import UC_MIPS_REG_S1

    f.EXTRA_CODE_RANGES += ((0x33248, 0x33278),)
    for side in (0, 1):
        for helper_result in (0, 1):
            f.EXTRA_ENDPOINTS[0xE6CE0] = helper_result
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10C5A8, 0x10C5AC), (0x111CA0, 0x111CA4))
            f.put(0x10C5A8, 0)
            f.put(0x111CA0, 3)
            f.u.reg_write(UC_MIPS_REG_S1, side)
            stop = 0x33AA0 if helper_result else 0x33278
            f.u.emu_start(0x33248, stop, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
            assert f.word(0x10C5A8) == helper_result
            assert f.word(0x111CA0) == (5 if helper_result else 3)
    print('PASS 5G10.415: four original battle stage-five flag writer cases')


def run_battle_defender_availability():
    from unicorn.mips_const import UC_MIPS_REG_S1

    f.EXTRA_ENDPOINTS.pop(0xE6CE0, None)
    f.EXTRA_CODE_RANGES += ((0xE6BF4, 0xE6D24),)
    for side in (0, 1):
        for attacker_ok, card, occupancy, status, spell, skips in (
            (0, 0, 0, 0, 0, False),
            (1, 0, 0, 0, 0, True),
            (1, 6310, 1, 0, 0, False),
            (1, 6310, 1, 2, 0, False),
            (1, 5710, 1, 0, 0, True),
            (1, 5069, 1, 0, 0, False),
            (1, 5069, 1, 0, 1, True),
        ):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x10C5A8, 0x10C5AC), (0x111CA0, 0x111CA4))
            f.EXTRA_ENDPOINTS[0xE68E4] = attacker_ok
            f.EXTRA_ENDPOINTS[0xE411C] = spell
            def defender_id(uc, args):
                assert args[0] == 1 - side
                return card if args[1] == 4 else 0

            f.EXTRA_ENDPOINTS[0xDF3F0] = defender_id
            record = f.BASE + (1 - side) * 0xFAC + 4 * 20
            f.u.mem_write(record + 0x38, f.struct.pack('<H', occupancy))
            f.put(record + 0x40, status)
            f.put(0x10C5A8, 0)
            f.put(0x111CA0, 3)
            f.u.reg_write(f.UC_MIPS_REG_SP, f.STACK)
            f.u.reg_write(UC_MIPS_REG_S1, side)
            stop = 0x33AA0 if skips else 0x33278
            f.u.emu_start(0x33248, stop, count=1000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC) == stop
            assert f.word(0x10C5A8) == int(skips)
            assert f.word(0x111CA0) == (5 if skips else 3)
    print('PASS 5G10.416: 14 original battle defender availability cases')


def run_summon_observer_code_selector():
    from unicorn import UC_HOOK_CODE
    from unicorn.mips_const import UC_MIPS_REG_S1, UC_MIPS_REG_S4

    f.EXTRA_CODE_RANGES += ((0x20844, 0x208BC),)
    for mode in range(8):
        for marked in (0, 32):
            for classified, special in ((0, 0), (1, 0), (1, 1)):
                native.setup()
                f.u.mem_write(0x10D0BB, bytes([mode | 0xA0]))
                f.u.mem_write(0x201400, bytes([marked]))
                f.u.reg_write(UC_MIPS_REG_S1, 0x201400)
                f.EXTRA_ENDPOINTS[0xFC168] = classified
                f.EXTRA_ENDPOINTS[0xFC1D8] = special
                stop = f.u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data: uc.emu_stop(),
                                    begin=0x208B8, end=0x208B8)
                f.u.emu_start(0x20844, f.STOP, count=100)
                f.u.hook_del(stop)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) == 0x208B8
                expected = (6 if marked else 9) if mode == 1 else (7 if mode == 2 and not special else 8)
                assert f.u.reg_read(UC_MIPS_REG_S4) == expected
    print('PASS 5G10.445: 48 native summon observer code assignments')


def run_battle_relation_cleanup_scan():
    f.EXTRA_CODE_RANGES += ((0x3A6BC, 0x3A760), (0xC1B94, 0xC1C10))
    f.EXTRA_ENDPOINTS[0xC15C4] = 0
    for side in (0, 1):
        for slot in (5, 9, 10):
            for matched in (False, True):
                native.setup()
                f.calls.clear()
                native.q.field(side, slot, 5113 if matched else 6092)
                assert native.call(0x3A6BC, ()) == 1
                expected = [(player, target, side | (slot << 8), 1)
                            for player in range(2) for target in range(5)]
                assert [args for pc, args in f.calls if pc == 0xC15C4] == (
                    expected if matched and slot < 10 else [])
    print("PASS twelve battle cleanup scans and relation removal request contrasts")


if __name__ == '__main__':
    run_battle_relation_cleanup_scan()
    run()
    run_final()
    run_draw_phase()
    run_draw_skip()
    run_standby_skip()
    run_main1_skip()
    run_alternate_publishers()
    run_indirect_raw3()
    run_outer_phase_routes()
    run_raw3_index_sequence()
    run_raw3_index_sequence(commit_phase=True)
    run_standby_queue_before_notification()
    run_end_notification_before_queue()
    run_phase_scheduler_index()
    run_battle_entry_producer()
    run_phase_setup_direct()
    run_main_entry_producers()
    run_end_entry_producer()
    run_initial_phase_entries()
    run_native_battle_entry_gate()
    run_native_battle_entry_gate(0x119C)
    run_other_battle_dispatch_entries()
    run_native_battle_entry_gate(0x3EC4C)
    run_attack_post_response_record_gate()
    run_attack_post_response_target_gate()
    run_battle_stage_five_flag_writer()
    run_battle_defender_availability()
    run_summon_observer_code_selector()
    run_end_skip()
    run_turn_skip_application()
    run_standby_completion()
    run_draw_completion()
    run_end_completion()
    run_main_completion()
    run_battle_protection()
