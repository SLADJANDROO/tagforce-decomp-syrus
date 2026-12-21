#!/usr/bin/env python3
"""Replay two native command consumers through the terminal result publisher."""
from test_native_duel_result_publication_mips import (
    f, native, PUBLIC_RESULT, RESULT, TERMINAL_STAGE, TURN,
)

PACKET = 0x10D0C0
COMMAND_STAGE = 0x10D8D0
REASON = f.BASE + 0x2C
STRIDE = 0xFAC


def prepare(turn, side, stage, command, arg, detail=0, aux=0):
    native.setup()
    f.EXTRA_WRITE_RANGES += (
        (RESULT, RESULT + 4), (PUBLIC_RESULT, PUBLIC_RESULT + 8),
        (COMMAND_STAGE, COMMAND_STAGE + 4), (0x110454, 0x110458),
        (0x111CAC, 0x111CB0),
    )
    for address in (PUBLIC_RESULT, PUBLIC_RESULT + 4, RESULT, 0x110454):
        f.put(address, 0)
    f.put(TURN, turn)
    f.put(COMMAND_STAGE, stage)
    f.u.mem_write(PACKET, f.struct.pack('<4H', (side << 15) | command, arg, detail, aux))
    for player in (0, 1):
        f.put(f.BASE + player * STRIDE, 8000)
        f.put(REASON + player * STRIDE, 0x70 + player)


def publish(outcome, reason):
    f.put(TERMINAL_STAGE, 3)
    assert native.call(0x483C4, ()) == 1
    assert native.call(0xF6F8C, ()) == outcome
    assert native.call(0xF6FA4, ()) == reason


def compare_lp():
    native.enable(0x2F334)
    f.EXTRA_CODE_RANGES += ((0x2F334, 0x2F5A4),)
    assert f.word(0x10AC94) == 0x2F334
    cases = 0
    for turn in (0, 1):
        for lp0, lp1, threshold in ((8000, 4000, 3), (4000, 8000, 3),
                                     (4000, 4000, 3), (8000, 4000, 2)):
            prepare(turn, turn, 0, 0, 0)
            f.EXTRA_WRITE_RANGES += ((0x111C90, 0x111C94),)
            for address, value in ((0x111C60, turn), (0x111C64, threshold),
                                   (0x111C68, 0), (0x111C78, 0),
                                   (0x111C90, 2), (f.BASE, lp0),
                                   (f.BASE + STRIDE, lp1)):
                f.put(address, value)
            native.call(0x2F334, ())
            if lp0 != lp1 and threshold == 3:
                winner = int(lp1 > lp0)
                outcome = 1 if winner == turn else 2
                assert f.word(RESULT) == outcome
                assert f.word(REASON + winner * STRIDE) == 9
                assert f.word(0x110454) == 1
                publish(outcome, 9)
            else:
                assert f.word(RESULT) == 0
                assert f.word(0x110454) == 0
                assert [args for pc, args in f.calls if pc == 0xCD700] == [
                    ((turn << 15) | 4, 0, 0, 0)
                ]
            cases += 1
    return cases


def run():
    native.enable(0xCD8C4, 0xCCDC4, 0xD58A4, 0x47A1C, 0x483C4, 0xF6F8C, 0xF6FA4)
    f.EXTRA_CODE_RANGES += (
        (0xCD8C4, 0xCDF90), (0xCCDC4, 0xCCEF4), (0xD58A4, 0xD5974),
        (0x47A1C, 0x47A90), (0x483C4, 0x48508), (0xF6F8C, 0xF6FB0),
    )
    f.EXTRA_ENDPOINTS[0xCD700] = 0
    assert f.word(0x10A230) == 0xCD94C
    assert f.word(0x10A2A8) == 0xCDB2C
    cases = 0
    for turn in (0, 1):
        for loser in (0, 1):
            prepare(turn, loser, 0, 0x23, 11)
            native.call(0x47A1C, (loser,))
            packet = ((loser << 15) | 0x23, 11, 0, 0)
            assert [args for pc, args in f.calls if pc == 0xCD700] == [packet]
            assert f.word(RESULT) == (2 if loser == turn else 1)
            native.call(0x47A1C, (loser ^ 1,))
            assert not any(pc == 0xCD700 for pc, _ in f.calls)
            cases += 2
            for reason, busy in ((11, 0), (11, 1), (7, 0), (7, 1)):
                prepare(turn, loser, 1, 0x23, reason)
                f.snapshot_queries[0xF75D0] = busy
                native.call(0xCD8C4, ())
                assert 0xCCED4 in f.executed or (busy and reason != 11)
                if busy and reason != 11:
                    assert f.word(RESULT) == 0
                    assert f.word(f.BASE + loser * STRIDE) == 8000
                else:
                    winner = loser ^ 1
                    outcome = 1 if winner == turn else 2
                    assert f.word(RESULT) == outcome
                    assert f.word(f.BASE + loser * STRIDE) == 0
                    assert f.word(REASON + winner * STRIDE) == reason
                    publish(outcome, reason)
                cases += 1
        for outcome_arg in (1, 2, 3):
            for side, stage in ((turn ^ 1, 0), (turn, 0), (turn ^ 1, 1)):
                prepare(turn, side, stage, 0x05, outcome_arg, 0x42, 0x96)
                native.call(0xCD8C4, ())
                assert 0xD58B0 in f.executed
                if side == turn or stage:
                    assert f.word(RESULT) == 0
                    assert f.word(REASON + STRIDE) == 0x71
                else:
                    outcome = 3 - outcome_arg if outcome_arg in (1, 2) else outcome_arg
                    assert f.word(RESULT) == outcome
                    assert f.word(REASON) == 0x42
                    assert f.word(REASON + STRIDE) == 0x96
                    source = turn ^ (outcome == 2)
                    publish(outcome, 0x96 if source else 0x42)
                cases += 1
    cases += compare_lp()
    print(f'PASS duel result command paths: {cases} native producer and publication contrasts')


def check_turn_baseline_command():
    native.enable(0xD64FC)
    f.EXTRA_CODE_RANGES += ((0xD64FC, 0xD6580),)
    for arg in (0, 1, 0xFFFF):
        prepare(0, 0, 0, 0x0B, arg)
        f.EXTRA_WRITE_RANGES += ((0x111C68, 0x111C6C), (0x10D8CC, 0x10D8D4))
        f.put(0x111C64, 13)
        f.put(0x111C68, 5)
        f.put(0x10D8CC, 1)
        native.call(0xCD8C4, ())
        assert (0xD6530 in f.executed) == (arg == 0)
        assert f.word(0x111C68) == (13 if arg == 0 else 5)
        assert f.word(COMMAND_STAGE) == 1
        assert [args for pc, args in f.calls if pc == 0xF7588] == [(0x3D, arg, 0, 0)]
        f.put(0x111C64, 14)
        f.snapshot_queries[0xF75D0] = 1
        native.call(0xCD8C4, ())
        assert f.word(0x10D8CC) == 1 and 0xD6530 not in f.executed
        f.snapshot_queries[0xF75D0] = 0
        native.call(0xCD8C4, ())
        assert f.word(0x10D8CC) == 0 and 0xD6530 not in f.executed
        assert f.word(0x111C68) == (13 if arg == 0 else 5)
    print("PASS CMD0B: turn baseline capture, UI-only nonzero values, busy and release")


if __name__ == '__main__':
    run()
    check_turn_baseline_command()
