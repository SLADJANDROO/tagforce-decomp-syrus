#!/usr/bin/env python3
"""Ten original damage producer-to-FIFO completion scenarios."""
from unicorn import UC_HOOK_CODE
from unicorn.mips_const import UC_MIPS_REG_S0, UC_MIPS_REG_S1, UC_MIPS_REG_S4
from test_native_battle_damage_payload_mips import RECORD, execute, f, native

SCENARIOS = (
    (0, 1, 0),
    (1, 1, 0),
    (0, 7999, 0),
    (1, 8000, 0),
    (0, 8001, 0),
    (1, 65535, 0),
    (0, 65536, 0),
    (1, 250, 1),
    (0, 500, 2),
    (1, 8001, 2),
)


def run():
    f.EXTRA_CODE_RANGES += ((0xBD674, 0xBD760), (0xBE198, 0xBE1A4),
                            (0xA9E94, 0xAA018), (0xCCEF4, 0xCD510))
    native.enable(0xCD700)
    f.EXTRA_ENDPOINTS.update(dict.fromkeys(
        (0x48640, 0x48688, 0x48508, 0x48574, 0xFC168), 0))
    assert f.word(0x10A21C + 4 * 0x25) == 0xCDB4C
    for receiver, amount, waits in SCENARIOS:
        native.setup()
        lp = f.BASE + receiver * 0xFAC
        f.EXTRA_WRITE_RANGES += ((0x10CFA8, 0x10D06C), (lp, lp + 4))
        f.u.mem_write(0x10CFA8, bytes(0xC4))
        f.u.mem_write(RECORD, f.struct.pack('<5I', amount, 1 - receiver, 4, receiver, 2))
        f.put(f.STACK + 44, 0)
        f.put(0x10C5A8, 0)
        for reg, value in ((f.UC_MIPS_REG_SP, f.STACK), (UC_MIPS_REG_S0, receiver),
                           (UC_MIPS_REG_S1, 6484), (UC_MIPS_REG_S4, RECORD)):
            f.u.reg_write(reg, value)
        execute(0xBD674, 0xBD760)
        clamped = min(amount, 65535)
        assert f.struct.unpack('<4H', f.u.mem_read(0x10D0C8, 8)) == (
            0x25 | receiver << 15, clamped, 1, 6484)
        execute(0xBE198, 0xBE1A4)
        assert bytes(f.u.mem_read(0x10CFB8, 1)) == b'\x0f'
        assert f.word(0x10CFD8) & 65535 == clamped
        assert f.word(lp) == 8000
        for _ in range(24):
            if f.word(0x10D8D0) == 4:
                break
            native.call(0xCE07C, ())
            assert f.word(lp) == 8000
        assert f.word(0x10D8D0) == 4, (f.word(0x10D8D0), f.word(0x10D8C8), f.word(0x10D8CC), f.calls)
        f.snapshot_queries[0xF75D0] = 1
        for _ in range(waits):
            native.call(0xCE07C, ())
            assert f.word(0x10D8D0) == 4 and f.word(lp) == 8000
        f.snapshot_queries[0xF75D0] = 0
        native.call(0xCE07C, ())
        assert 0xCD3E8 in f.executed
        expected = max(0, 8000 - clamped)
        assert f.word(lp) == expected
        native.drain()
        assert f.word(lp) == expected
        assert f.word(f.BASE + (1 - receiver) * 0xFAC) == 8000
    print(f'PASS 5G10.241: {len(SCENARIOS)} original damage completion scenarios')


def check_effect_damage_commit():
    cases = 0
    for receiver, amount, waits in SCENARIOS:
        native.setup()
        lp = f.BASE + receiver * 0xFAC
        f.EXTRA_WRITE_RANGES += ((lp, lp+4),)
        native.call(0xCD700, (0x25 | receiver<<15, min(amount, 65535), 0, 0))
        for _ in range(24):
            if f.word(0x10D8D0)==4:
                break
            native.call(0xCE07C, ())
            assert f.word(lp)==8000
        assert f.word(0x10D8D0)==4
        f.snapshot_queries[0xF75D0]=1
        for _ in range(waits):
            native.call(0xCE07C, ())
            assert f.word(lp)==8000 and f.word(0x10D8D0)==4
        f.snapshot_queries[0xF75D0]=0
        native.call(0xCE07C, ())
        assert 0xCD3E8 in f.executed
        expected=max(0, 8000-min(amount, 65535))
        assert f.word(lp)==expected
        native.drain()
        assert f.word(lp)==expected
        cases += 1
    print(f'PASS 5G10.270: {cases} original effect-damage commit scenarios')


def check_gain_commit():
    for receiver in (0,1):
        for amount in (1,250,65535):
            native.setup()
            lp=f.BASE+receiver*0xFAC
            f.EXTRA_WRITE_RANGES += ((lp,lp+4),)
            native.call(0xCD700, (0x24 | receiver<<15,amount,4,0))
            for _ in range(24):
                if f.word(0x10D8D0)==4:
                    break
                native.call(0xCE07C, ())
                assert f.word(lp)==8000
            assert f.word(0x10D8D0)==4
            f.snapshot_queries[0xF75D0]=1
            native.call(0xCE07C, ())
            assert f.word(lp)==8000 and f.word(0x10D8D0)==4
            f.snapshot_queries[0xF75D0]=0
            native.call(0xCE07C, ())
            assert 0xCD414 in f.executed
            expected=8000+amount
            assert f.word(lp)==expected, f.word(lp)
            native.drain()
            assert f.word(lp)==expected
    print('PASS 5G10.271: 6 native LP gain and busy cases')


def check_deduction_commit(mode):
    f.EXTRA_CODE_RANGES += ((0xBD2E8, 0xBD388),)
    producer = 0xBD2E8 if mode == 2 else 0xBD338
    if mode == 3:
        assert (f.word(0x33ED4), f.word(0x33ED8)) == (0x0C02F4CE, 0x00022843)
        assert (f.word(0x7C4E8), f.word(0x7C4EC)) == (0x24051388, 0x0C02F4CE)
    f.EXTRA_ENDPOINTS[0xD8D2C] = 0  # auxiliary post-payment record bookkeeping
    for receiver in (0, 1):
        for amount in (0, 250, 9000):
            native.setup()
            lp=f.BASE+receiver*0xFAC
            native.call(producer,(receiver,amount))
            if not amount:
                assert f.word(0x10D8C8)==0 and f.word(lp)==8000
                continue
            assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))==(
                0x25 | receiver<<15,amount,mode,0)
            for _ in range(24):
                if f.word(0x10D8D0)==4:
                    break
                native.call(0xCE07C,())
                assert f.word(lp)==8000
            assert f.word(0x10D8D0)==4
            f.snapshot_queries[0xF75D0]=1
            native.call(0xCE07C,())
            assert f.word(lp)==8000 and f.word(0x10D8D0)==4
            f.snapshot_queries[0xF75D0]=0
            native.call(0xCE07C,())
            assert 0xCD3E8 in f.executed
            assert f.word(lp)==max(0,8000-amount)
            native.drain()
            assert f.word(f.BASE+(1-receiver)*0xFAC)==8000
    print(f'PASS native LP producer, busy/commit at mode {mode}, both sides')


def check_waboku_damage_reduction():
    from unicorn.mips_const import UC_MIPS_REG_S2, UC_MIPS_REG_S3

    paths=((0x44424,0x44474,UC_MIPS_REG_S4,UC_MIPS_REG_S2,0x44450,0x4446C),
           (0x45138,0x45188,UC_MIPS_REG_S3,UC_MIPS_REG_S1,0x45164,0x45180))
    f.EXTRA_CODE_RANGES += tuple((start,end+4) for start,end,*_ in paths)
    f.EXTRA_CODE_RANGES += ((0xBD5E8,0xBD684),(0xBE1A8,0xBE1CC))
    assert f.word(0x45894)==0x08010B7F and f.word(0x45898)==0x00002821
    for start,end,side_register,record_register,waboku_store,other_store in paths:
        for side in (0,1):
            for flag,record,amount in ((0,0,500),(1<<23,0,500),(1<<24,0,500),
                                       (0,6149,500),(1<<23,0,0)):
                native.setup()
                damage=f.STACK+256
                f.put(damage+44,amount)
                f.put(f.BASE+side*0xFAC+0x11C,flag)
                f.put(f.BASE+(side^1)*0xFAC+0x11C,1<<23)
                f.EXTRA_ENDPOINTS[0xDADC0]=lambda uc,args: int(args[:3]==(side,11,record))
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.u.reg_write(side_register,side)
                f.u.reg_write(record_register,damage)
                f.executed.clear()
                f.calls.clear()
                f.u.emu_start(start,end,count=160)
                assert f.u.reg_read(f.UC_MIPS_REG_PC) in (end-4,end)
                assert f.word(damage+44)==(0 if flag&(1<<23) or record else amount)
                assert (waboku_store in f.executed)==bool(flag&(1<<23))
                assert (other_store in f.executed)==bool(record)
                if f.word(damage+44)==0:
                    native.call(0xBD5E8,(damage+44,))
                    assert 0xBD678 in f.executed and 0xBE1A8 in f.executed
                    assert f.word(0x10D8C8)==0
                    assert not any(pc in (0xCD700,0xA9E94) for pc,_ in f.calls)
    print('PASS 5G10.538: 20 native battle protection and alternate zeroing cases')


def check_attack_selection_presentation():
    f.EXTRA_CODE_RANGES += ((0xCE2D4, 0xCE324),)
    for side in (0, 1):
        native.setup()
        f.u.mem_write(0x10D0C0, f.struct.pack("<4H", 0x15 | side << 15, 4, 0, 0))
        f.put(0x10D8CC, 1)
        native.call(0xCD8C4, ())
        assert [(pc, args) for pc, args in f.calls] == [
            (0xF7588, (9, side, 0, 0)), (0xF7588, (0x24, 0, 0, 0))
        ]
        assert f.word(0x10D8CC) == 0
    print("PASS CMD 15 only submits two UI notifications before retiring")


def check_calculator_callers():
    f.EXTRA_CODE_RANGES += ((0xCEC70,0xCEC9C),(0xCE840,0xCE900),(0x45894,0x4589C))
    f.EXTRA_ENDPOINTS.update({0x42BCC:0,0x42DFC:0})
    for side in (0,1):
        for command in (0x16,0x17):
            native.setup()
            site,consumer=(0xCDA5C,0xCEC70) if command==0x16 else (0xCDA6C,0xCE840)
            assert f.word(0x10A21C+4*command)==site
            assert f.word(site)==0x0C000000|(consumer>>2)
            f.u.mem_write(0x10D0C0,f.struct.pack('<4H',command|side<<15,4,0,0))
            f.put(0x10D8CC,1)
            f.put(0x10D8D0,0)
            f.snapshot_queries[0xF75D0]=1
            native.call(0xCD8C4,())
            assert [args[:2] for pc,args in f.calls if pc==0x42DFC]==[(0,0)]
            if command==0x17:
                assert f.word(0x10D8CC)==1 and f.word(0x10D8D0)==1
                native.call(0xCD8C4,())
                assert f.word(0x10D8CC)==1 and not any(pc==0x42DFC for pc,_ in f.calls)
            else:
                assert f.word(0x10D8CC)==0
    f.EXTRA_CODE_RANGES += ((0xCEE44, 0xCEE7C), (0x42BCC, 0x42BD4))
    native.enable(0x42BCC)
    f.EXTRA_ENDPOINTS[0x41910] = 0
    for side in (0, 1):
        native.setup()
        f.EXTRA_WRITE_RANGES += ((0x111C9C, 0x111CA4),)
        f.u.mem_write(0x10D0C0, f.struct.pack("<4H", 0x1F | side << 15, 0, 0, 0))
        f.put(0x111CA0, 6)
        f.put(0x10D8CC, 1)
        native.call(0xCD8C4, ())
        assert {0xCDAEC, 0xCEE4C, 0x42BCC} <= f.executed
        assert [args[:2] for pc,args in f.calls if pc==0x41910]==[(0,0)]
        assert not any(pc==0x42DFC for pc,_ in f.calls)
        assert f.word(0x111C9C)==9 and f.word(0x111CA0)==0
        assert f.word(0x10D8CC)==0
    print("PASS CMD1F: original dispatcher and tail jump call 41910(0,0) before stage 9")
    f.EXTRA_CODE_RANGES += ((0x35858,0x358EC),(0x36024,0x36048),(0x3648C,0x364B0))
    assert f.word(0x1002CC+4*4)==0x36024
    for side in (0,1):
        native.setup()
        f.EXTRA_WRITE_RANGES += ((0x111CA0,0x111CA4),)
        f.put(0x10C5A4,side^1)
        f.put(0x111CA0,4)
        assert native.call(0x35858,(side,))==0
        assert [args[:2] for pc,args in f.calls if pc==0x42DFC]==[(1,0)]
        assert f.word(0x111CA0)==5
    print('PASS 5G10.539: battle stage 4 and two commands share the calculator with different arguments')


def check_damage_record_publication():
    f.EXTRA_CODE_RANGES += ((0x364B0,0x36A84),)
    f.EXTRA_ENDPOINTS.update({0xC08C4:0,0xC0A10:0,0xE0BA4:0,0xE0C90:0,
                              0xA9E94:0,0x49E40:0,0xBD5E8:0})
    records=(0x10C63C,0x10C650)
    for side in (0,1):
        for amounts in ((0,0),(250,0),(0,500),(250,500)):
            for skip_notification in (0,1):
                native.setup()
                f.EXTRA_WRITE_RANGES += ((0x111CA0,0x111CA4),)
                for receiver,(record,amount) in enumerate(zip(records,amounts)):
                    f.u.mem_write(record,f.struct.pack('<5I',amount,receiver^1,4,receiver,2))
                f.put(0x10C5A4,side^1)
                f.put(0x10C5A8,1)
                f.put(0x10C5B4,skip_notification)
                f.put(0x111CA0,0)
                native.call(0x364B0,(side,))
                published=[(args[1]>>21&1,args[1]&65535) for pc,args in f.calls if pc==0xA9E94]
                assert published==[(i,amount) for i,amount in enumerate(amounts)
                                   if amount and not skip_notification]
                assert f.word(0x111CA0)==1
                native.call(0x364B0,(side,))
                assert 0x3664C in f.executed
                assert f.word(0x111CA0)==2
                assert not any(pc in (0xA9E94,0xBD5E8) for pc,_ in f.calls)
                assert tuple(f.word(record) for record in records)==amounts
                native.call(0x364B0,(side,))
                assert [args[0] for pc,args in f.calls if pc==0xBD5E8]==list(records)
                assert tuple(f.word(record) for record in records)==amounts
    print('PASS 5G10.541: 16 native damage stage transitions with notification enabled or skipped')


def check_damage_stage_special_requests():
    f.EXTRA_ENDPOINTS[0xC16C8]=0
    records=(0x10C63C,0x10C650)
    for side in (0,1):
        for card,query,phase,opposite_battle_value in (
            (4780,1,3,0),(4780,0,3,0),(5067,0,3,0),
            (5067,0,2,0),(5067,0,3,250),(0,1,3,0),
        ):
            native.setup()
            f.EXTRA_ENDPOINTS[0xE0BA4]=query
            f.EXTRA_WRITE_RANGES += ((0x111CA0,0x111CA4),)
            actor=0x10C5CC+56*side
            f.put(actor+16,card)
            f.u.mem_write(actor+12,f.struct.pack('<H',0x2345))
            f.put(0x10C5A4,side^1)
            f.put(0x10C5A8,0)
            f.put(0x10C5BC,3)
            f.put(0x111C60,side)
            f.put(0x111C6C,phase)
            f.put(0x111CA0,2)
            f.put(records[side],500)
            f.put(records[side^1],125)
            f.put(0x10C5F8+56*(side^1),opposite_battle_value)
            native.call(0x364B0,(side,))
            assert [args[:4] for pc,args in f.calls if pc==0xC16C8]==(
                [(side,3,4780,1)] if card==4780 and query else [])
            assert [args[:3] for pc,args in f.calls if pc==0x49E40]==(
                [(side<<31|0x1E230000|5067,0x2345,0)]
                if card==5067 and phase==3 and not opposite_battle_value else [])
            assert [args[0] for pc,args in f.calls if pc==0xBD5E8]==list(records)
            assert f.word(records[side])==500
            assert f.word(records[side^1])==125
    print('PASS 5G10.542: 12 native stage 2 special request paths on both sides')


def check_penalty_reader(expected):
    f.u.reg_write(f.UC_MIPS_REG_V1,1)
    f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
    f.u.reg_write(f.UC_MIPS_REG_S1,2000)
    f.u.reg_write(f.UC_MIPS_REG_S5,1500)
    f.u.emu_start(0xECD54,0xEE264,count=500)
    assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xEE264
    assert f.u.reg_read(f.UC_MIPS_REG_S1)==expected
    assert f.u.reg_read(f.UC_MIPS_REG_S5)==1500


def check_rocket_warrior_dispatch():
    native.enable(0x49E40,0x4DE54,0x49744,0x86238,0xCD700)
    f.EXTRA_CODE_RANGES += ((0x86238,0x86310),(0x49744,0x49808),
                            (0xD1568,0xD15FC),(0xD8D2C,0xD8DEC),
                            (0xD8AB0,0xD8AE0),(0xECD54,0xED2B8))
    f.EXTRA_CODE_RANGES += ((0xC14B4,0xC14E4),)
    native.enable(0xC14B4,0xD8D2C,0xD8AE0)
    f.EXTRA_CODE_RANGES += ((0xD9730,0xD98D8),(0xD8AE0,0xD8C38),(0xD9404,0xD95C8))
    f.EXTRA_ENDPOINTS[0xD8ED4]=0
    pool=f.BASE+0x276C
    assert f.word(0x1055F4)==5067 and f.word(0x1055F8)==0x86238
    for side in (0,1):
        for matches in (False,True):
            native.setup()
            f.EXTRA_WRITE_RANGES += ((0x111CA0,0x111CA4),)
            f.EXTRA_WRITE_RANGES += ((pool,pool+16),)
            f.u.mem_write(pool,bytes(512*8))
            f.put(0x10D8C8,0)
            f.put(0x10D8CC,0)
            actor=0x10C5CC+56*side
            key=258+side
            native.q.field(side,3,5067)
            f.put(f.BASE+side*0xFAC+0x30+20*3,(f.descriptor(key)&~8191)|5067)
            native.q.field(side^1,2,6092)
            target_key=300+(side^1)
            f.put(f.BASE+(side^1)*0xFAC+0x30+20*2,(f.descriptor(target_key)&~8191)|6092)
            f.put(actor+16,5067)
            f.u.mem_write(actor+12,f.struct.pack('<H',key))
            f.put(0x10C5A0,side)
            f.put(0x10C5A4,side^1)
            f.put(0x10C5A8,0)
            f.put(0x10C5BC,3)
            f.put(0x10C5C0,2)
            f.put(0x10C5D8+56*(side^1),target_key if matches else target_key+2)
            f.put(0x111C60,side)
            f.put(0x111C6C,3)
            f.put(0x111CA0,2)
            native.call(0x364B0,(side,))
            assert 0x86238 not in f.executed
            assert f.word(0x10CE70)==1
            card,source,serial=f.struct.unpack('<3H',f.u.mem_read(0x10C9E0,6))
            assert (card,source&1,(source>>6)&63,(serial>>6)&511)==(5067,side,0x0F,key)
            native.call(0x4DE54,())
            assert f.word(0x10CE60)==1 and f.word(0x10CE70)==0
            assert native.call(0x49744,(0x10CCE0,0))==0
            assert 0x86238 in f.executed, f.calls
            assert (0xC14B4 in f.executed)==matches
            assert f.word(0x10CE70)==0
            assert f.word(0x10D8C8)==int(matches)
            head=f.BASE+(side^1)*0xFAC+0x3A+20*2
            assert f.struct.unpack('<H',f.u.mem_read(head,2))==(0,)
            if matches:
                native.call(0xCE07C,())
                cmd=tuple(f.struct.unpack('<4H',f.u.mem_read(0x10D0C0,8)))
                assert cmd==(0x36|((side^1)<<15),0x202,5067,0), (cmd, f.calls)
                assert 0xD8D2C in f.executed
                assert f.struct.unpack('<H',f.u.mem_read(head,2))==(1,), (f.calls, bytes(f.u.mem_read(pool,16)).hex())
                assert bytes(f.u.mem_read(pool+8,8))==f.struct.pack('<HBBHH',5067,2,0,0,0)
                assert f.word(0x10D8C8)==0 and f.word(0x10D8CC)==0
                for card,record_class,expected in ((5067,2,1500),(0x6400,2,2000),(5067,14,2000)):
                    if (card,record_class)!=(5067,2):
                        f.u.mem_write(pool+8,f.struct.pack('<HBBHH',card,record_class,0,0,0))
                    check_penalty_reader(expected)
                f.u.mem_write(pool+8,f.struct.pack('<HBBHH',5067,2,0,0,0))
                f.ZERO_SIZES.add(8)
                native.call(0xD9730,(side^1,3))
                assert f.struct.unpack('<H',f.u.mem_read(head,2))==(1,)
                native.call(0xD9404,())
                assert 0xD949C in f.executed and 0xD8AE0 in f.executed
                assert f.struct.unpack('<H',f.u.mem_read(head,2))==(0,)
                assert bytes(f.u.mem_read(pool+8,8))==bytes(8)
                f.u.mem_write(head,f.struct.pack('<H',1))
                f.u.mem_write(pool+8,f.struct.pack('<HBBHH',5067,2,0,0,0))
                native.call(0xD9730,(side^1,2))
                assert 0xD8AE0 in f.executed
                assert f.struct.unpack('<H',f.u.mem_read(head,2))==(0,)
                assert bytes(f.u.mem_read(pool+8,8))==bytes(8)
                # Observe the actual store and its destination for two commits.
                f.EXTRA_WRITE_RANGES += ((pool,pool+24),)
                links=[]
                def capture_link(uc, pc, size, data):
                    links.append((uc.reg_read(f.UC_MIPS_REG_A1),uc.reg_read(f.UC_MIPS_REG_V0)))

                hook=f.u.hook_add(UC_HOOK_CODE,capture_link,begin=0xD8D94,end=0xD8D94)
                try:
                    for _ in range(2):
                        f.u.reg_write(f.UC_MIPS_REG_T0,0)
                        native.call(0xC14B4,(side^1,2,5067,2))
                        native.call(0xCE07C,())
                        assert 0xD15CC in f.executed and 0xD15D0 in f.executed
                finally:
                    f.u.hook_del(hook)
                assert links==[(head,1),(pool+14,2)]
                assert f.struct.unpack('<H',f.u.mem_read(head,2))==(1,)
                assert bytes(f.u.mem_read(pool+8,16))==(
                    f.struct.pack('<HBBHH',5067,2,0,0,2)+
                    f.struct.pack('<HBBHH',5067,2,0,0,0))
                native.call(0xD9404,())
                assert f.struct.unpack('<H',f.u.mem_read(head,2))==(0,)
                assert bytes(f.u.mem_read(pool+8,16))==bytes(16)
    print('PASS 5G10.549: Rocket Warrior commit link destinations and original delay slot')


def check_amazoness_penalty():
    f.EXTRA_CODE_RANGES += ((0x80814,0x808A0),(0xC14E4,0xC1580))
    pool=f.BASE+0x276C
    for side in (0,1):
        for selected,valid,blocked in ((0,0,0),(1,0,0),(1,1,1),(1,1,0)):
            native.setup()
            entry=f.STACK+256
            f.u.mem_write(entry,f.struct.pack('<H',5646))
            def selection(uc,args):
                f.put(args[2],side|2<<8)
                return selected
            f.EXTRA_ENDPOINTS.update({0xA3174:selection,0x48F78:valid,0xE7FD8:blocked})
            f.NATIVE_HELPERS.difference_update((0xA3174,0x48F78))
            f.EXTRA_WRITE_RANGES += ((pool,pool+16),)
            f.u.mem_write(pool,bytes(16))
            f.put(0x10D8C8,0)
            f.put(0x10D8CC,0)
            assert native.call(0x80814,(entry,))==0
            assert (0x8087C in f.executed)==bool(valid)
            assert bool([pc for pc,_ in f.calls if pc==0xE7FD8])==bool(valid)
            assert f.word(0x10D8C8)==(valid and not blocked)
            if valid and not blocked:
                native.call(0xCE07C,())
                assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C0,8))==(
                    0x36|side<<15,0x202,5646,0)
                assert bytes(f.u.mem_read(pool+8,8))==f.struct.pack('<HBBHH',5646,2,0,0,0)
                check_penalty_reader(1500)
    print('PASS 5G10.554: Amazoness selection, applicability gate, commit and ATK on both sides')


def check_exarion_penalty():
    f.EXTRA_CODE_RANGES += ((0x7B63C,0x7B714),)
    pool=f.BASE+0x276C
    for side in (0,1):
        for matches,active in ((True,True),(False,True),(True,False)):
            native.setup()
            entry=f.STACK+256
            key=258+side
            f.u.mem_write(entry,f.struct.pack('<3H',5452,side|2<<1,key<<6))
            native.q.field(side,2,5452,int(active))
            field=f.BASE+side*0xFAC+0x30+20*2
            f.put(field,(f.descriptor(key if matches else key+2)&~8191)|5452)
            f.EXTRA_WRITE_RANGES += ((pool,pool+16),)
            f.u.mem_write(pool,bytes(16))
            f.put(0x10D8C8,0)
            f.put(0x10D8CC,0)
            assert native.call(0x7B63C,(entry,))==0
            assert f.word(0x10D8C8)==(matches and active)
            if matches and active:
                native.call(0xCE07C,())
                assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C0,8))==(
                    0x36|side<<15,0x202,5452,0)
                assert bytes(f.u.mem_read(pool+8,8))==f.struct.pack('<HBBHH',5452,2,0,0,0)
                check_penalty_reader(1600)
    print('PASS 5G10.555: Exarion checks its own instance, commits class 2 and loses 400 ATK')


def check_battle_stat_records():
    from unicorn.mips_const import UC_MIPS_REG_S2, UC_MIPS_REG_S3, UC_MIPS_REG_S5, UC_MIPS_REG_S6

    paths=((0x37578,0x37788,UC_MIPS_REG_S2,UC_MIPS_REG_S6,UC_MIPS_REG_S4,0x10C5C0),
           (0x37860,0x37A78,UC_MIPS_REG_S3,UC_MIPS_REG_S0,UC_MIPS_REG_S5,0x10C5BC))
    f.EXTRA_CODE_RANGES += tuple((start,end+4) for start,end,*_ in paths)
    f.EXTRA_CODE_RANGES += ((0x370D8,0x37154),)
    f.EXTRA_ENDPOINTS[0xBD1CC]=0
    f.EXTRA_CODE_RANGES += ((0x72BB8,0x72BE8),(0xDADC0,0xDAE10))
    native.enable(0xDADC0,0xDAAC8)
    pool=f.BASE+0x276C
    for start,end,actor_reg,gate_reg,side_reg,slot_address in paths:
        for side in (0,1):
            for card,dispatch,gate,exists in (
                (5245,1,1,1),(5245,1,0,1),(5245,1,1,0),
                (5245,0,1,1),(5246,1,1,1),(4768,1,1,0),(4768,1,0,1),
            ):
                native.setup()
                f.EXTRA_ENDPOINTS[0xE0BA4]=exists
                f.EXTRA_WRITE_RANGES += ((pool,pool+16),)
                f.u.mem_write(pool,bytes(16))
                caller_side=side^1 if start==0x37578 else side
                f.put(0x10C5A4,caller_side^1)
                f.u.reg_write(f.UC_MIPS_REG_A0,caller_side)
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.u.emu_start(0x370D8,0x37160,count=32)
                assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x37160
                actor=f.u.reg_read(actor_reg)
                assert actor==0x10C5CC+56*side
                f.put(0x10C5CC+56*(side^1)+16,5246 if card==5245 else 5245)
                f.put(actor+16,card)
                f.put(f.STACK-176+100,dispatch)
                f.u.reg_write(f.UC_MIPS_REG_S7,dispatch)
                atk_penalty=card==5245 and dispatch and gate and exists
                queen_record=card==4768 and dispatch and gate
                admitted=atk_penalty or queen_record
                f.put(actor+12,258+side)
                f.put(slot_address,2)
                f.put(0x10D8C8,0)
                f.put(0x10D8CC,0)
                for reg,value in ((actor_reg,actor),(gate_reg,gate),(side_reg,side)):
                    f.u.reg_write(reg,value)
                f.calls.clear()
                execute(start,0x3778C if start==0x37578 and not dispatch else end)
                assert [args[:3] for pc,args in f.calls if pc==0xBD1CC]==(
                    [(side,2,258+side)] if atk_penalty else [])
                assert f.word(0x10D8C8)==admitted
                if admitted:
                    native.call(0xCE07C,())
                    record_class=3 if atk_penalty else 1
                    assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C0,8))==(
                        0x36|side<<15,record_class<<8|2,card,0)
                    assert bytes(f.u.mem_read(pool+8,8))==f.struct.pack('<HBBHH',card,record_class,0,0,0)
                    check_penalty_reader(1800 if atk_penalty else 2000)
                    if queen_record:
                        entry=f.STACK+256
                        for owner,slot,key,expected in (
                            (side,2,4768,1),(side^1,2,4768,0),
                            (side,3,4768,0),(side,2,4769,0),
                        ):
                            f.u.mem_write(entry,f.struct.pack('<2H',key,owner|slot<<1))
                            assert native.call(0x72BB8,(entry,))==expected, (side,owner,slot,key,expected)
                        f.ZERO_SIZES.add(8)
                        f.u.mem_write(pool+16,bytes(510*8))
                        native.call(0xD9404,())
                        f.u.mem_write(entry,f.struct.pack('<2H',4768,side|2<<1))
                        assert native.call(0x72BB8,(entry,))==0
    print('PASS 5G10.562: Insect Queen class 1 record gates its original condition')


def check_insect_queen_token_request():
    f.EXTRA_CODE_RANGES += ((0x8F8E0,0x8FB10),)
    packets=[]
    def capture(uc,args):
        packets.append((args[0],args[2],f.word(args[1]),uc.reg_read(f.UC_MIPS_REG_T0)))
        return 0
    f.EXTRA_ENDPOINTS[0x219D8]=capture
    for side in (0,1):
        for available,allowed in ((0,1),(1,0),(1,1)):
            native.setup()
            entry=f.STACK+256
            f.u.mem_write(entry,f.struct.pack('<2H',4768,side|2<<1))
            f.EXTRA_ENDPOINTS.update({0xE2BB0:available,0xD8574:allowed})
            packets.clear()
            assert native.call(0x8F8E0,(entry,))==0
            assert packets==(
                [(side,1,5115|side<<13,4768<<16|1)] if available and allowed else [])
    print('PASS 5G10.563: Insect Queen issues its token request only after two gates')


def check_native_token_action(origin,token,position_mode):
    f.EXTRA_CODE_RANGES += ((0x219D8,0x21BE4),)
    native.enable(0x219D8,0x213DC,0x1F324,0xE0B38)
    f.EXTRA_CODE_RANGES += ((0x1F628,0x1F6BC),(0x1F884,0x1F894))
    assert f.word(0x10A21C+4*0x48)==0xCDD7C
    assert f.word(0xCDD7C)==0x0C033256
    f.EXTRA_CODE_RANGES += ((0xCC958,0xCCC68),(0xDE678,0xDE6CC))
    native.enable(0xDE678,0xDE6CC,0xDE644)
    action=0x10D0A4
    for side in (0,1):
        for slot in (-1,0,4):
            native.setup()
            f.u.mem_write(action,bytes(28))
            entry=f.STACK+256
            f.u.mem_write(entry,f.struct.pack('<2H',origin,side|2<<1))
            f.EXTRA_ENDPOINTS.update({
                0xE2BB0:1,0xD8574:1,0xD84A0:1,0xE2D00:slot&0xFFFFFFFF,
                0xE0F04:0,0xDEA14:0,0x1D54C:1,0xC0AF4:0,
            })
            f.NATIVE_HELPERS.difference_update((0xE2D00,0xDEA14,0x1D54C,0xC0AF4))
            f.put(0x10C088+4*side,0)
            native.call(0x8F8E0,(entry,))
            assert 0x219D8 in f.executed
            assert (0x213DC in f.executed)==(slot>=0)
            assert [args[0] for pc,args in f.calls if pc==0x1D54C]==(
                [origin] if slot>=0 else [])
            assert [args[:3] for pc,args in f.calls if pc==0xC0AF4]==(
                [(side^1,16,1)] if slot>=0 else [])
            if slot<0:
                assert bytes(f.u.mem_read(action,28))==bytes(28)
                continue
            assert f.u.mem_read(action+22,1)[0]&0xC0==0x40
            assert f.word(action)&0xFF==side|slot<<1|0x20|position_mode<<6
            assert f.word(action)>>8&8191==token
            assert f.word(action+4)==origin<<16|5
            assert f.u.mem_read(action+23,1)[0]&7==3
            f.EXTRA_ENDPOINTS[0xFC160]=1
            f.put(0x10D8C8,0)
            f.put(0x10D8CC,0)
            f.u.mem_write(action+24,b"\x02")
            assert native.call(0x1F324,())==0
            assert [args[0] for pc,args in f.calls if pc==0xFC160]==[token]
            assert f.u.mem_read(action+24,1)==b'\x08'
            assert f.word(0x10D8C8)==1
            assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))==(
                0x48|side<<15,(slot<<4|position_mode<<1|1)<<8,token,0)
            field=f.BASE+side*0xFAC+0x30+20*slot
            f.u.mem_write(field,bytes(20))
            f.ZERO_SIZES.add(20)
            f.EXTRA_WRITE_RANGES += ((0x111C5C,0x111C60),(field,field+20))
            f.u.mem_write(f.BASE+0x1F6C,bytes(512*4))
            f.EXTRA_WRITE_RANGES += ((f.BASE+0x1F6C,f.BASE+0x276C),)
            counter=f.BASE+side*0xFAC+4
            f.put(counter,37+slot)
            native.call(0xCE07C,())
            assert 0xCCAD4 in f.executed and 0xDE6CC in f.executed
            assert f.word(field)&8191==token
            placed=f.word(field)
            serial=((placed>>22)&255)*2+((placed>>13)&1)
            assert serial==2*(37+slot)+side
            assert f.word(counter)==38+slot
            assert [args[2:4] for pc,args in f.calls if pc==0xF7588 and args[0]==0x1B]==[(token,serial)]
            native.drain()
            assert f.word(field)==placed
            f.u.mem_write(field,bytes(20))
            assert native.call(0x1F324,())==1
            assert f.word(0x10D8C8)==0
            assert f.u.mem_read(action+24,1)==b'\x08'
            f.put(field,placed)
            assert native.call(0x1F324,())==0
            assert 0x1F914 in f.executed
            assert f.u.mem_read(action+24,1)==b'\x09'
            assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))==(
                0x45|side<<15,slot,5,0)
            native.drain()
            assert f.word(field)&8191==token
            assert f.word(0x10D8C8)==f.word(0x10D8CC)==0
            f.snapshot_queries[0x66700]=1
            assert native.call(0x1F324,())==0
            assert f.u.mem_read(action+24,1)==b'\x09'
            f.snapshot_queries[0x66700]=0
            assert native.call(0x1F324,())==0
            assert f.u.mem_read(action+24,1)==b'\x0a'
            assert f.word(action)>>23==side
            assert f.word(field)&8191==token
            native.enable(0xA9E94)
            f.EXTRA_CODE_RANGES += ((0xA9E94,0xAA018),(0xDEDA4,0xDEE08))
            f.EXTRA_ENDPOINTS.update({0xE0A38:0,0xC0B88:0,0xEEE90:0,0xB91F4:0,0xE7E74:0,0xEF8DC:0})
            f.EXTRA_WRITE_RANGES += ((0x10CFA8,0x10D06C),)
            f.u.mem_write(0x10CFA8,bytes(0xC4))
            assert native.call(0x20530,())==1
            assert 0x211E8 in f.executed and f.u.mem_read(0x10CFB8,1)==b'\x08'
            payload=f.word(0x10CFD8)
            assert (payload&511,(payload>>9)&1,(payload>>10)&15)==(serial,side,slot)
    print(f'PASS 5G10.584: source {origin} token {token} through placement and Special result')


def check_alternate_token_constructors():
    f.EXTRA_CODE_RANGES += ((0x7F090,0x7F110),(0x9B424,0x9B48C))
    action=0x10D0A4
    for start,stop,token,context_register in (
        (0x7F090,0x7F10C,5368,UC_MIPS_REG_S0),
        (0x9B424,0x9B48C,6165,UC_MIPS_REG_S1),
    ):
        for side in (0,1):
            for slot in (-1,4):
                native.setup()
                f.u.mem_write(action,bytes(28))
                entry=f.STACK+256
                f.u.mem_write(entry,f.struct.pack('<2H',0,side))
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                f.u.reg_write(context_register,entry)
                f.u.reg_write(f.UC_MIPS_REG_V0,side)
                f.put(0x10C088+4*side,0)
                f.EXTRA_ENDPOINTS.update({
                    0xE2BB0:1,0xE2D00:slot&0xFFFFFFFF,0xE0F04:0,
                    0xDEA14:0,0x1D54C:0,0xC0AF4:0,
                })
                f.calls.clear()
                execute(start,stop)
                assert [args[0] for pc,args in f.calls if pc==0xE2D00]==[side]
                if slot<0:
                    assert bytes(f.u.mem_read(action,28))==bytes(28)
                else:
                    assert f.word(action)&255==side|slot<<1|0x60
                    assert f.word(action)>>8&8191==token
                    assert f.word(action+4)==5
                    assert f.u.mem_read(action+22,2)==b'\x40\x03'
                    f.EXTRA_ENDPOINTS[0xFC160]=1
                    f.put(0x10D8C8,0)
                    f.put(0x10D8CC,0)
                    f.u.mem_write(action+24,b"\x02")
                    assert native.call(0x1F324,())==0
                    assert f.struct.unpack('<4H',f.u.mem_read(0x10D0C8,8))==(
                        0x48|side<<15,(slot<<4|3)<<8,token,0)
                    field=f.BASE+side*0xFAC+0x30+20*slot
                    f.u.mem_write(field,bytes(20))
                    f.ZERO_SIZES.add(20)
                    f.EXTRA_WRITE_RANGES += ((0x111C5C,0x111C60),(field,field+20),
                                              (f.BASE+0x1F6C,f.BASE+0x276C))
                    counter=f.BASE+side*0xFAC+4
                    f.put(counter,53)
                    native.call(0xCE07C,())
                    placed=f.word(field)
                    assert placed&8191==token
                    serial=((placed>>22)&255)*2+((placed>>13)&1)
                    assert serial==106+side
                    assert 0xCCB7C in f.executed
                    assert [args[2:4] for pc,args in f.calls if pc==0xF7588 and args[0]==0x1B]==[
                        (token,serial)]
                    native.drain()
                    assert f.word(field)==placed
    print('PASS 5G10.586: zero-origin token producers reach the native placement notification')


def check_gain_request_conversion():
    f.EXTRA_CODE_RANGES += ((0xBE1CC, 0xBE2B8),)
    f.EXTRA_ENDPOINTS.update(dict.fromkeys((0xE0C90, 0xBD210, 0xBD4B4,
                                          0xCD700, 0xA9E94, 0xB8E68), 0))
    for side in (0, 1):
        for conversion in (0, 1):
            for amount in (0, 500, 65536):
                native.setup()
                f.calls.clear()
                f.EXTRA_ENDPOINTS[0xE0C90] = conversion
                native.call(0xBE1CC, (side, amount))
                requests = [(pc, args) for pc, args in f.calls if pc in (0xBD4B4, 0xCD700)]
                if not amount:
                    assert not requests
                elif conversion:
                    assert requests == [(0xBD4B4, (side, amount, 1, 4694))]
                else:
                    assert requests == [(0xCD700, (0x24 | (side << 15), min(amount, 65535), 4, 0))]
                assert [pc for pc, _ in f.calls if pc == 0xA9E94] == (
                    [0xA9E94] if amount and not conversion else [])
    for endpoint in (0xE0C90, 0xBD210, 0xBD4B4, 0xCD700, 0xA9E94, 0xB8E68):
        del f.EXTRA_ENDPOINTS[endpoint]
    print("PASS twelve gain request contrasts including conversion to effect damage")


def check_summon_bookkeeping_command():
    f.EXTRA_CODE_RANGES += ((0xCB5D4, 0xCB8F0),)
    f.EXTRA_ENDPOINTS.update({0x486CC: 0, 0x48688: 0, 0xD8044: 0, 0xFC160: 0})
    assert f.word(0x10A21C + 4 * 0x45) == 0xCDD4C
    for side in (0, 1):
        for mode, detail, mask, counter in ((5, 0, 0x40008, 25),
                                             (0, 0, 0x10000, 21),
                                             (0, 0x100, 0x20000, 22)):
            native.setup()
            slot = 2
            field = f.BASE + side * 0xFAC + 0x30 + slot * 20
            f.u.mem_write(field, f.struct.pack("<5I", f.descriptor(258 + side), 0x00010000, 0, 0, 0x1000))
            before = f.word(field)
            mapping = f.BASE + 0x1F6C + (258 + side) * 4
            f.EXTRA_WRITE_RANGES += ((field, field + 20), (mapping, mapping + 4))
            f.put(0x10C084, side)
            f.put(0x10D8CC, 1)
            f.u.mem_write(0x10D0C0, f.struct.pack("<4H", side << 15 | 0x45, slot, mode, detail))
            native.call(0xCD8C4, ())
            assert not f.word(0x10D8CC)
            assert f.word(field + 16) == 0x1000 | mask
            assert f.word(field) & 0x1FFF == before & 0x1FFF
            assert (f.word(field) ^ before) == (0x4000 if mode else 0)
            assert [args[:2] for pc,args in f.calls if pc == 0x48688] == ([(counter, 1), (28, 1)] if mode else [(counter, 1)])
            assert [args for pc,args in f.calls if pc == 0xD8044] == [(side, slot, 1, 0)]
    print("PASS CMD45: six bookkeeping replays preserve the physical descriptor across three branches")


if __name__ == '__main__':
    check_gain_request_conversion()
    run()
    check_effect_damage_commit()
    check_gain_commit()
    check_deduction_commit(2)
    check_deduction_commit(3)
    check_waboku_damage_reduction()
    check_attack_selection_presentation()
    check_calculator_callers()
    check_summon_bookkeeping_command()
    check_damage_record_publication()
    check_damage_stage_special_requests()
    check_rocket_warrior_dispatch()
    check_amazoness_penalty()
    check_exarion_penalty()
    check_battle_stat_records()
    check_insect_queen_token_request()
    for origin,token,position_mode in (
        (4768,5115,0),(5119,5370,0),(5443,5454,2),
        (5525,5565,2),(5564,5566,0),(5589,5635,2),
        (5632,5689,2),(6565,6490,2),(6711,6299,2),
    ):
        check_native_token_action(origin,token,position_mode)
    check_alternate_token_constructors()
