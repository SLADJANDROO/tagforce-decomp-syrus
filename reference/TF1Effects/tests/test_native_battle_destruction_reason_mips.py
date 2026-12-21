#!/usr/bin/env python3
"""Original battle payload compared with the effect-destruction reason bit."""
from unicorn.mips_const import (
    UC_MIPS_REG_S1, UC_MIPS_REG_S2, UC_MIPS_REG_S3,
    UC_MIPS_REG_S4, UC_MIPS_REG_S5,
)
from test_native_attack_group0_matcher_mips import f, native

OBSERVER = 0x201400
SUBJECT = 0x201420


def execute(start, stop):
    f.u.emu_start(start, stop, count=1000)
    assert f.u.reg_read(f.UC_MIPS_REG_PC) in (stop, stop - 4), (hex(start), hex(f.u.reg_read(f.UC_MIPS_REG_PC)))


def run():
    f.EXTRA_CODE_RANGES += ((0x37B3C, 0x37C34), (0x37D68, 0x37DA8),
                            (0x37FAC, 0x37FF4))
    f.EXTRA_ENDPOINTS[0xE0F04] = 0
    f.EXTRA_ENDPOINTS[0xFC160] = 0
    cases = 0
    for side in (0, 1):
        for observer_key, subject_key in ((258, 511), (511, 258)):
            for replacement in (0, 1):
                for active in (0, 1):
                    native.setup()
                    for addr, descriptor in (
                        (OBSERVER, (1 - side, 4, 1, observer_key, 6484)),
                        (SUBJECT, (side, 2, 1, subject_key, 6092)),
                    ):
                        f.u.mem_write(addr, f.struct.pack('<5I', *descriptor))
                    f.put(f.STACK + 148, 0)
                    for reg, value in ((f.UC_MIPS_REG_SP, f.STACK), (UC_MIPS_REG_S2, OBSERVER),
                                       (UC_MIPS_REG_S3, SUBJECT), (UC_MIPS_REG_S4, 1 - side),
                                       (UC_MIPS_REG_S5, side)):
                        f.u.reg_write(reg, value)
                    execute(0x37B3C, 0x37C34)
                    payload = f.word(f.STACK + 148)
                    assert payload & 511 == subject_key
                    assert (payload >> 15) & 1 == 1
                    assert (payload >> 19) & 15 == 14
                    f.snapshot_queries[0xE0F04] = replacement
                    execute(0x37D68, 0x37DA8)
                    payload = f.word(f.STACK + 148)
                    assert (payload >> 19) & 15 == (13 if replacement else 14)
                    assert (payload >> 15) & 1 == 1

                    f.u.reg_write(UC_MIPS_REG_S1, active)
                    f.calls.clear()
                    execute(0x37FAC, 0x37FF4)
                    header = 0x2C200000 | (1 - side) << 31 | 4 << 16 | 6484
                    assert [args[:3] for pc, args in f.calls if pc == 0x49E40] == (
                        [(header, observer_key, payload)] if active else [])
                    cases += 1
    print(f'PASS 5G10.236: {cases} original battle reason and destination contrasts')


def check_publication_before_movement():
    f.EXTRA_CODE_RANGES += ((0xCAAD0, 0xCABF8),)
    native.enable(0xCAAD0)
    f.EXTRA_ENDPOINTS.update(dict.fromkeys((0xCD700, 0xC55DC, 0xA9E94, 0xC8844), 0))
    cases = 0
    for side in (0, 1):
        for slot in (0, 4, 5):
            for destination in (13, 14, 15):
                native.setup()
                f.put(SUBJECT, 6092)
                payload = (destination << 19) | (1 << 15) | (slot << 10) | (side << 9) | (258 + side)
                f.calls.clear()
                native.call(0xCAAD0, (SUBJECT, payload))
                publication = [(pc, args) for pc, args in f.calls if pc in (0xA9E94, 0xC8844)]
                if slot == 5:
                    assert not publication
                else:
                    assert [pc for pc, _ in publication] == [0xA9E94, 0xC8844]
                    assert publication[0][1][:2] == (0x16, payload)
                    assert publication[1][1][:3] == (SUBJECT, side, slot)
                cases += 1
    print(f'PASS 5G10.256: {cases} original battle publication and movement-order cases')


def check_token_departure_dispatch():
    f.EXTRA_CODE_RANGES += ((0xC9D08,0xC9D50),)
    for side in (0,1):
        for slot in (0,4):
            for card,token in ((5115,1),(6092,0)):
                native.setup()
                f.EXTRA_ENDPOINTS[0xFC160]=token
                payload=(14<<19)|(slot<<10)|(side<<9)|(258+side)
                f.put(f.STACK+88,SUBJECT)
                f.put(f.STACK+92,payload)
                f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
                for name,value in (('S0',0),('S2',14),('S4',slot),('S5',side),('S6',card)):
                    f.u.reg_write(getattr(f,f'UC_MIPS_REG_{name}'),value)
                f.calls.clear()
                f.u.emu_start(0xC9D08,0xC9D50,count=100)
                assert [args[0] for pc,args in f.calls if pc==0xFC160]==[card]
                assert [args[:2] for pc,args in f.calls if pc==0xA9E94]==(
                    [] if token else [(0x1B,payload)])
                assert [args[:4] for pc,args in f.calls if pc==0xC8844]==[
                    (SUBJECT,side,slot,14)]
    print('PASS 5G10.574: original token departure bypasses the common field departure notification')


def check_token_removal_command():
    f.EXTRA_CODE_RANGES += ((0xC9BA4,0xC9BE4),)
    for side in (0,1):
        for slot in (0,4):
            native.setup()
            f.EXTRA_ENDPOINTS[0xFC160]=1
            f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
            f.put(f.STACK+92,258+side)
            for name,value in (('A0',5115),('S4',slot),('S5',side<<15)):
                f.u.reg_write(getattr(f,f'UC_MIPS_REG_{name}'),value)
            f.calls.clear()
            f.u.emu_start(0xC9BA4,0xC9CDC,count=100)
            assert f.u.reg_read(f.UC_MIPS_REG_PC)==0xC9CDC
            assert [args for pc,args in f.calls if pc==0xCD700]==[
                (0x31|side<<15,slot,16,258+side)]
    print('PASS 5G10.575: token removal routes to CMD 0x31 destination 16')


if __name__ == '__main__':
    run()
    check_publication_before_movement()
    check_token_departure_dispatch()
    check_token_removal_command()
