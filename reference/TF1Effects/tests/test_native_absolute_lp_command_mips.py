#!/usr/bin/env python3
"""Replay absolute LP assignment separately from battle-damage record clearing."""
import native_constructor_cases as native

f = native.f
TURN = 0x10C084
PACKET = 0x10D0C0
ACTIVE = 0x10D8CC
COMMAND_STAGE = 0x10D8D0
BATTLE_RECORD = 0x10C63C
STRIDE = 0xFAC


def prepare(side, command, argument, stage):
    native.setup()
    f.EXTRA_WRITE_RANGES += ((COMMAND_STAGE, COMMAND_STAGE + 4),
                             (BATTLE_RECORD, BATTLE_RECORD + 40))
    f.put(ACTIVE, 1)
    f.put(COMMAND_STAGE, stage)
    f.u.mem_write(PACKET, f.struct.pack("<4H", (side << 15) | command, argument, 0, 0))
    for player in (0, 1):
        f.put(f.BASE + player * STRIDE, 4000 + 500 * player)


def check_assignment():
    for side in (0, 1):
        for turn in (0, 1):
            for target in (0, 2000, 4000 + 500 * side, 9000):
                prepare(side, 0x26, target, 0)
                f.put(TURN, turn)
                assert [f.word(f.BASE + player * STRIDE) for player in (0, 1)] == [4000, 4500]
                native.call(0xCD8C4, ())
                assert f.word(COMMAND_STAGE) == 1
                assert (0xF7588, (13, side, target, 0)) in f.calls
                f.snapshot_queries[0xF75D0] = 1
                native.call(0xCD8C4, ())
                assert f.word(ACTIVE) == 1
                assert 0xCD5C0 not in f.executed
                f.snapshot_queries[0xF75D0] = 0
                native.call(0xCD8C4, ())
                assert 0xCD5C0 in f.executed
                assert f.word(ACTIVE) == 0
                assert f.word(f.BASE + side * STRIDE) == target
                assert f.word(f.BASE + (side ^ 1) * STRIDE) == 4000 + 500 * (side ^ 1)
                assert not any(pc in (0xCCEF4, 0xA9E94) for pc, _ in f.calls)
    print("PASS CMD 26 absolute LP assignment: 16 cases with two precommit ticks")


def check_battle_record_clear():
    for side in (0, 1):
        for first_recipient in (0, 1):
            prepare(side, 0x27, 0, 0)
            for index in (0, 1):
                f.put(BATTLE_RECORD + 20 * index, 700 + index)
                f.put(BATTLE_RECORD + 12 + 20 * index, first_recipient ^ index)
            native.call(0xCD8C4, ())
            assert f.word(ACTIVE) == 0
            assert [f.word(f.BASE + player * STRIDE) for player in (0, 1)] == [4000, 4500]
            assert [f.word(BATTLE_RECORD + 20 * index) for index in (0, 1)] == [
                0 if (first_recipient ^ index) == side else 700 + index for index in (0, 1)
            ], (side, first_recipient, f.u.mem_read(BATTLE_RECORD, 20).hex())
    print("PASS CMD 27 clears the selected battle-buffer word and preserves both LP totals")

def check_producers():
    f.EXTRA_ENDPOINTS[0xCD700] = 0
    for side in (0, 1):
        for target in (0, 4000, 65535, 65536):
            prepare(side, 0, 0, 0)
            native.call(0xBD2B0, (side, target))
            assert (0xCD700, (side << 15 | 0x26, min(target, 65535), 0, 0)) in f.calls
        prepare(side, 0, 0, 0)
        f.u.mem_write(PACKET + 2, bytes((side,)))
        native.call(0x7AEF0, (PACKET,))
        assert (0xCD700, (side << 15 | 0x27, 0, 0, 0)) in f.calls
    assert f.word(0x1078BC) == 4064
    assert f.word(0x1078C0) == 0x7AEF0
    print("PASS native CMD 26/27 producers, including absolute LP upper limit")


if __name__ == "__main__":
    native.enable(0xCD8C4, 0xCD510, 0xCD678, 0x48574, 0x48640, 0x48508, 0xBD2B0, 0x7AEF0)
    f.EXTRA_CODE_RANGES += ((0xCD510, 0xCD700), (0x48508, 0x48688),
                            (0xBD2B0, 0xBD2E8), (0x7AEF0, 0x7AF34))
    assert f.word(0x10A21C + 4 * 0x26) == 0xCDB5C
    assert f.word(0x10A21C + 4 * 0x27) == 0xCDB6C
    check_assignment()
    check_battle_record_clear()
    check_producers()
