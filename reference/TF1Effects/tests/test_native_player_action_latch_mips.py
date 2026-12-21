#!/usr/bin/env python3
"""Replay the CMD 2E terminal branch and the ID 5127 native predicate."""
import native_constructor_cases as native

f = native.f
TURN = 0x111C60
PHASE = 0x111C6C
PACKET = 0x10D0C0
ACTIVE = 0x10D8CC
COMMAND_STAGE = 0x10D8D0
PLAYER_FLAGS = 0x10E608
STRIDE = 0xFAC
MASK = 1 << 20
PREDICATE = 0x6BAEC


def run():
    native.enable(0xCD8C4, 0xD3D78, PREDICATE)
    f.EXTRA_CODE_RANGES += ((0xD3D78, 0xD4058), (PREDICATE, 0x6BB40))
    assert f.word(0x101CF8) == 0x878F8
    assert f.word(0x101CF4) == 5127
    assert f.word(0x101D00) == PREDICATE
    assert f.word(0x10A21C + 4 * 0x2E) == 0xCDBDC
    cases = 0
    for turn in (0, 1):
        for packet_side in (0, 1):
            for phase in (1, 2):
                for busy in (0, 1):
                    native.setup()
                    f.EXTRA_WRITE_RANGES += ((COMMAND_STAGE, COMMAND_STAGE + 4),)
                    f.put(TURN, turn)
                    f.put(PHASE, phase)
                    f.put(ACTIVE, 1)
                    f.put(COMMAND_STAGE, 3)
                    for side in (0, 1):
                        f.put(PLAYER_FLAGS + side * STRIDE, 0x81)
                    f.u.mem_write(PACKET, f.struct.pack("<4H", packet_side << 15 | 0x2E, 0, 0, 0))
                    f.snapshot_queries[0xF75D0] = busy
                    assert native.call(PREDICATE, (PACKET,)) == int(phase == 2)
                    native.call(0xCD8C4, ())
                    committed = phase == 2 and not busy
                    assert (0xD402C in f.executed) == committed
                    assert f.word(ACTIVE) == busy
                    for side in (0, 1):
                        marked = committed and side == turn
                        assert f.word(PLAYER_FLAGS + side * STRIDE) == (0x81 | (MASK if marked else 0))
                        f.u.mem_write(PACKET + 2, bytes((side,)))
                        assert native.call(PREDICATE, (PACKET,)) == int(phase == 2 and not marked)
                    cases += 1
    print(f"PASS CMD 2E native latch and ID 5127 predicate: {cases} contrasts")

def check_flag_command():
    native.enable(0xD5D50)
    observed_side = PACKET + 8
    for side in (0, 1):
        for value in (0, 1):
            native.setup()
            f.put(PHASE, 2)
            f.put(TURN, side ^ 1)
            f.put(ACTIVE, 1)
            f.u.mem_write(PACKET, f.struct.pack("<4H", side << 15 | 0x22, 20, value, 0))
            for player in (0, 1):
                f.put(PLAYER_FLAGS + player * STRIDE, 0x81 | (0 if value else MASK))
            native.call(0xCD8C4, ())
            assert f.word(ACTIVE) == 0
            assert (0xD5DB0 if value else 0xD5DE0) in f.executed
            for player in (0, 1):
                marked = value if player == side else not value
                assert f.word(PLAYER_FLAGS + player * STRIDE) == (0x81 | (MASK if marked else 0))
                f.u.mem_write(observed_side + 2, bytes((player,)))
                assert native.call(PREDICATE, (observed_side,)) == int(not marked)
    print("PASS CMD 22 sets and clears the ID 5127 latch for the packet side: 4 contrasts")


if __name__ == "__main__":
    run()
    check_flag_command()
