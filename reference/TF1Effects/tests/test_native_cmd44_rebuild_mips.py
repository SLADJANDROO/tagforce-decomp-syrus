#!/usr/bin/env python3
"""Replay the scenario setup producer and its CMD 44 reconstruction."""
from native_after_move_cases import call, enable, f, q, setup
from unicorn.mips_const import UC_MIPS_REG_A0


def check_direct_producer_candidates():
    from pathlib import Path
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts/codex"))
    from inventory_native_queue import inventory, text_section

    blob = (Path(__file__).resolve().parents[1] / "originals/gmodule/libduel_eng.prx").read_bytes()
    inventory(blob, 0xCD700)  # Enforce the EU hash before using fixed addresses.
    base, offset, size = text_section(blob)
    words = f.struct.unpack_from(f"<{size // 4}I", blob, offset)

    def direct_sites(target):
        return [i for i, word in enumerate(words)
                if word >> 26 in (2, 3) and (word & 0x03FFFFFF) << 2 == target]

    fifo = direct_sites(0xCD700)
    assert len(fifo) == 222
    candidates = [
        base + i * 4 for i in fifo
        if any(word >> 26 in (8, 9, 13) and word & 0xFFFF in (0x44, 0x8044)
               for word in words[max(0, i - 24):i + 2])
    ]
    assert candidates == [0x46DEC, 0x46E20]
    assert words[(0x46DC4 - base) // 4] == 0x34420044
    assert words[(0x46E10 - base) // 4] == 0x3442003A
    assert [base + i * 4 for i in direct_sites(0xD487C)] == [0xCDD3C]
    assert [base + i * 4 for i in direct_sites(0xCD7D8)] == [0x481A0, 0xF6ABC]
    assert [base + i * 4 for i in direct_sites(0xCD870)] == [0xF03E8]
    assert [base + i * 4 for i in direct_sites(0x48178)] == [0x45E18, 0xCE2B0]
    assert not direct_sites(0xF6AB4) and not direct_sites(0xF6ABC)
    print("PASS CMD44 bounded producer search: 222 direct FIFO sites, one true literal candidate")


def run():
    enable(0xD761C,0xDE644,0xD8044)
    f.EXTRA_CODE_RANGES += ((0x46CA8, 0x46E4C), (0xD487C, 0xD4CBC),
                            (0xDE678, 0xDE6CC))
    f.EXTRA_ENDPOINTS.update({
        0x460A8: 0, 0xCD700: 0, 0xFC1D8: 0,
        0x478E8: lambda uc,args: int(bool(f.word(f.BASE+args[0]*0xFAC+0x30+args[1]*20)&0x1FFF)),
    })
    f.EXTRA_ENDPOINTS[0xD77A8]=f.EXTRA_ENDPOINTS[0x478E8]
    for player in (0, 1):
        for slot in (5, 9):
            setup()
            field=f.BASE+player*0xFAC+0x30+slot*20
            q.field(player,slot,6484,active=1)
            f.put(field,(f.descriptor(258)&~0x1FFF)|6484)
            f.EXTRA_WRITE_RANGES += ((f.BASE,f.BASE+2*0xFAC),(0x110458,0x11145C))
            f.u.reg_write(f.UC_MIPS_REG_SP,f.STACK)
            f.u.reg_write(UC_MIPS_REG_A0,0)
            f.calls.clear();f.executed.clear()
            f.u.emu_start(0x46CA8,0x46E48,count=3000)
            assert f.u.reg_read(f.UC_MIPS_REG_PC)==0x46E48
            packet=[args for pc,args in f.calls if pc==0xCD700 and args[0]&0x7FFF==0x44]
            assert packet==[(0x44|player<<15,slot,6484,1)]
            assert f.word(field)&0x1FFF==0 and 0x46DB0 in f.executed
            f.u.mem_write(0x10D0C0,f.struct.pack("<4H",*packet[0]))
            call(0xCD8C4,())
            assert 0xD4BB0 in f.executed and 0xD49D8 not in f.executed
            assert f.word(field)&0x1FFF==6484,(player,slot,packet,[hex(f.word(f.BASE+player*0xFAC+0x30+20*i)) for i in range(12)])
    print("PASS CMD44 scenario setup producer clears the slot before the reconstruction branch: 4 contrasts")


def check_received_rewrite():
    f.EXTRA_CODE_RANGES += ((0x48178, 0x481E0), (0xCD7D8, 0xCD870))
    packet_addr = 0x201400
    for side in (0, 1):
        for requested in (6092, 6484):
            setup()
            slot, key = 7, 258 + side
            field = f.BASE + side * 0xFAC + 0x30 + slot * 20
            q.field(side, slot, 6092)
            f.put(field, f.descriptor(key))
            metadata = f.BASE + 0x1F6C + key * 4
            f.u.mem_write(metadata, f.struct.pack("<H", 0xA000 | 6092))
            f.EXTRA_WRITE_RANGES += ((field, field + 20), (metadata, metadata + 2))
            packet = f.struct.pack("<4H", 0x44 | side << 15, slot, requested, 0)
            f.u.mem_write(packet_addr, packet)
            pending = [packet]
            f.EXTRA_ENDPOINTS.update({
                0xF7518: lambda uc, args: int(not pending),
                0xF74D4: packet_addr,
                0xF74F4: lambda uc, args: bool(pending.pop()),
            })
            call(0x48178, (1,))
            assert {0x481A0, 0xCD7FC, 0xCD864} <= f.executed
            assert not pending and f.word(0x10D8C8) == 1
            assert bytes(f.u.mem_read(0x10D0C8, 8)) == packet
            call(0x48178, (1,))
            assert 0x481A0 not in f.executed and f.word(0x10D8C8) == 1
            for _ in range(10):
                call(0xCE07C, ())
                if 0xD4A40 in f.executed:
                    break
            else:
                raise AssertionError("received CMD 44 did not reach the native rewrite")
            assert 0xD4BB0 not in f.executed and f.word(0x10D8C8) == 0
            assert f.word(field) == (f.descriptor(key) & ~0x1FFF) | requested
            assert int.from_bytes(f.u.mem_read(metadata, 2), "little") == (0xA000 | requested)
    print("PASS received CMD44: real receive loop, FIFO pump and rewrite on both sides; frame source controlled")


def check_off_field_rewrites():
    enable(0xD77A8, 0x478E8)
    f.EXTRA_CODE_RANGES += ((0xD77A8, 0xD7950), (0x478E8, 0x479A4))
    zones = ((11, 0x0C, 0x120), (12, 0x18, 0x620), (13, 0x10, 0x3A0),
             (14, 0x14, 0x710), (15, 0x1C, 0xA80))
    for side in (0, 1):
        for zone, count_offset, array_offset in zones:
            for requested in (6092, 6484, 0):
                setup()
                state = f.BASE + side * 0xFAC
                entry = state + array_offset + 4
                original = f.descriptor(258 + side)
                f.put(state + count_offset, 2)
                f.put(entry - 4, f.descriptor(260 + side))
                f.put(entry, original)
                neighbor = f.word(entry - 4)
                mapping = 0x110458 + (258 + side) * 4
                f.u.mem_write(mapping, f.struct.pack("<H", 0xA000 | 6092))
                f.EXTRA_WRITE_RANGES += ((entry, entry + 4), (mapping, mapping + 2))
                f.u.mem_write(0x10D0C0, f.struct.pack("<4H", 0x44 | side << 15,
                                                     zone | 1 << 8, requested, 0))
                call(0xCD8C4, ())
                assert {0xD77A8 if zone == 11 else 0x478E8, 0xD761C, 0xD49D8, 0xD4A40} <= f.executed
                assert f.word(entry) == (original & ~0x1FFF) | requested
                assert f.word(entry - 4) == neighbor and f.word(state + count_offset) == 2
                assert int.from_bytes(f.u.mem_read(mapping, 2), "little") == (0xA000 | requested)
    print("PASS CMD44 off-field rewrite: 30 native cases across five zones, ID-only mutation")


def check_battle_buffer_rewrite():
    for side in (0, 1):
        for wrong_side, wrong_slot in ((False, False), (True, False), (False, True)):
            saved_attacker = not (wrong_side or wrong_slot)
            setup()
            slot, key = 7, 258 + side
            buffer = 0x10C664 if saved_attacker else 0x10C678
            other = 0x10C678 if saved_attacker else 0x10C664
            f.put(0x10C5A0, side ^ int(wrong_side))
            f.put(0x10C5BC, slot - int(wrong_slot))
            f.put(buffer, f.descriptor(key))
            f.put(other, f.descriptor(260))
            mapping = 0x110458 + key * 4
            f.EXTRA_WRITE_RANGES += ((buffer, buffer + 4), (mapping, mapping + 2))
            for requested in (6484, 0):
                f.put(buffer, f.descriptor(key))
                f.u.mem_write(mapping, f.struct.pack("<H", 0xA000 | 6092))
                f.u.mem_write(0x10D0C0, f.struct.pack("<4H", 0x44 | side << 15,
                                                     slot | 4 << 8, requested, 0))
                call(0xCD8C4, ())
                assert {0xD77A8, 0xD761C, 0xD49D8, 0xD4A40} <= f.executed
                assert f.word(buffer) == (f.descriptor(key) & ~0x1FFF) | requested
                assert f.word(other) == f.descriptor(260)
                assert int.from_bytes(f.u.mem_read(mapping, 2), "little") == (0xA000 | requested)
    print("PASS CMD44 virtual battle buffer: twelve native writes, both sides, wrong-side and wrong-slot fallback")


def check_zero_id_write():
    for side in (0, 1):
        setup()
        slot, key = 7, 258 + side
        record = f.BASE + side * 0xFAC + 0x30 + slot * 20
        original = f.descriptor(key)
        f.put(record, original)
        mapping = 0x110458 + key * 4
        f.u.mem_write(mapping, f.struct.pack("<H", 0xA000 | 6092))
        f.EXTRA_WRITE_RANGES += ((record, record + 4), (mapping, mapping + 2))
        f.u.mem_write(0x10D0C0, f.struct.pack("<4H", 0x44 | side << 15, slot, 0, 0))
        call(0xCD8C4, ())
        assert {0xD49D8, 0xD4A40} <= f.executed
        assert 0xD4BB0 not in f.executed and 0xE0650 not in f.executed
        assert f.word(record) == original & ~0x1FFF
        assert int.from_bytes(f.u.mem_read(mapping, 2), "little") == 0xA000
    print("PASS CMD44 zero ID: writes both ID fields without standard zone removal")


if __name__=="__main__":
    check_direct_producer_candidates()
    run()
    check_received_rewrite()
    check_off_field_rewrites()
    check_battle_buffer_rewrite()
    check_zero_id_write()
