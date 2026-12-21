#!/usr/bin/env python3
"""Bounded original native frame/dispatch slices, not full scheduler execution.

Original 49B6C gate and 49744 dispatcher run unchanged. Registry lookup is a
controlled import; the callback is a four-instruction MIPS probe. No queue
consumer, admission or complete outer dispatcher is simulated as proven.
"""
from pathlib import Path
import hashlib
import struct
import sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_PC,
    UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_S0, UC_MIPS_REG_S1,
    UC_MIPS_REG_S5, UC_MIPS_REG_V0)
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/codex'))
from inventory_native_queue import EU_SHA256, text_section
blob = (ROOT / 'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(blob).hexdigest() == EU_SHA256
address, offset, size = text_section(blob)
u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
u.mem_map(0, 0x120000)
u.mem_map(0x200000, 0x10000)
u.mem_write(address, blob[offset:offset + size])
CTX, ROW, PROBE, STOP = 0x201000, 0x201100, 0x202000, 0x203000
lookups, callbacks, native_special = [], [], []
row_present = True
piles, pending, movements = [[], []], [], []

def word(a, v):
    u.mem_write(a, struct.pack('<I', v & 0xffffffff))

def read(a):
    return struct.unpack('<I', u.mem_read(a, 4))[0]

def hook(uc, pc, size, data):
    if pc in (0xDF014, 0xFC1C8, 0xCD700):
        a, b, c = [uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2)]
        if pc == 0xDF014:
            value = piles[a].index(b) if b in piles[a] else 0xffffffff
        elif pc == 0xFC1C8:
            assert a == 6312
            value = 0
        else:
            if (a & 0x7fff) == 63:
                player, key = b & 1, b >> 6
                assert b & 62 == 30 and key in piles[player]
                pending.append((player, key)); movements.append(('move', player, key))
            elif (a & 0x7fff) == 84:
                player = (a >> 15) & 1
                assert not piles[player]
                movements.append(('shuffle', player))
            else:
                raise AssertionError(f'Unexpected command {a:#x}')
            value = 1
        uc.reg_write(UC_MIPS_REG_V0, value)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif pc == 0x48D74:
        lookups.append(uc.reg_read(UC_MIPS_REG_A0))
        uc.reg_write(UC_MIPS_REG_V0, ROW if row_present else 0)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif pc == 0x2DE4C:
        native_special.append((uc.reg_read(UC_MIPS_REG_A0), uc.reg_read(UC_MIPS_REG_A1)))
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif pc in (PROBE, 0xF30E4):
        callbacks.append((uc.reg_read(UC_MIPS_REG_A0), uc.reg_read(UC_MIPS_REG_A1)))
    elif pc in (0xC4790, 0xCA2A8, 0x81194, 0x65BF0):
        pass  # Controlled by the bounded negation fixture below.
    elif not any(lo <= pc < hi for lo, hi in (
        (0x4D0BC, 0x4D1EC), (0x4D1EC, 0x4D240),
        (0x4BA48, 0x4BB0C), (0x4DE24, 0x4DE54),
        (0x79DC8, 0x79EA0), (0x810C4, 0x81194),
        (0x49744, 0x49808), (0x49B6C, 0x49BB0), (PROBE, PROBE + 16),
        (0xF30E4, 0xF3228), (0xC08C4, 0xC0974), (0xC0A10, 0xC0A94),
        (0xC41B0, 0xC4248), (0xC05F8, 0xC0650))):
        raise AssertionError(f'Unexpected execution {pc:#x}')
u.hook_add(UC_HOOK_CODE, hook)

def reset(flags=0, card=4348, result=0):
    global row_present
    row_present = True
    lookups.clear(); callbacks.clear(); native_special.clear()
    u.mem_write(CTX, b'\0' * 32)
    u.mem_write(CTX, struct.pack('<H', card))
    u.mem_write(CTX + 4, bytes([flags]))
    u.mem_write(CTX + 24, struct.pack('<H', card))
    word(ROW + 4, PROBE)
    # lui v0,hi; ori v0,v0,lo; jr ra; nop.
    u.mem_write(PROBE, struct.pack('<4I', 0x3C020000 | (result >> 16),
        0x34420000 | (result & 0xffff), 0x03E00008, 0))
    u.ctl_remove_cache(PROBE, PROBE + 16)
    word(0x111C7C, 0); word(0x10C084, 0)
    u.reg_write(UC_MIPS_REG_SP, 0x208000)
    u.reg_write(UC_MIPS_REG_RA, STOP)
    u.reg_write(UC_MIPS_REG_S0, 0x12345678)
    u.reg_write(UC_MIPS_REG_S5, CTX)
    u.reg_write(UC_MIPS_REG_A0, CTX)
    u.reg_write(UC_MIPS_REG_S1, 0xDEAD1234)

# Initialization slice: frame pointer, phase and both scratch words.
reset()
u.reg_write(UC_MIPS_REG_V0, 0x110000)
word(0x10CF8C, 99); word(0x10CF90, 100)
u.emu_start(0x4D0BC, 0x4D0DC, count=20)
assert (read(0x10CE6C), read(0x10CF88), read(0x10CF8C), read(0x10CF90)) == (CTX, 0x80, 0, 0)

# Run actual reentry slice + actual dispatch: signed/nonboolean results are exact.
for result in (0, 1, 0x7D, 0x7E, 0x7F, 0x80, 0xFFFFFFFF):
    reset(result=result)
    word(0x10CF88, 0x80); word(0x10CF84, 6)
    u.emu_start(0x4D1EC, 0x4DE24, count=200)
    assert read(0x10CF88) == result, (result, read(0x10CF88), callbacks, lookups)
    assert read(0x10CF84) == (7 if result == 0 else 6)
    assert lookups == [CTX] and callbacks == [(CTX, 0xDEAD1234)]
    assert u.reg_read(UC_MIPS_REG_V0) == 1
    assert u.reg_read(UC_MIPS_REG_SP) == 0x208000
    assert u.reg_read(UC_MIPS_REG_S0) == 0x12345678

# Missing row/callback completes natively with 0; no invented fallback phase.
for absent_row in (False, True):
    reset(); row_present = not absent_row; word(ROW + 4, 0)
    word(0x10CF88, 0x80); word(0x10CF84, 6)
    u.emu_start(0x4D1EC, 0x4DE24, count=200)
    assert read(0x10CF88) == 0 and read(0x10CF84) == 7 and not callbacks

# Actual deferred gate across controller/bit6/current-side combinations.
for controller in (0, 1):
    for flip in (0, 1):
        for current in (0, 1):
            reset(result=0x7E)
            u.mem_write(CTX + 2, bytes([controller, flip << 6]))
            word(0x111C7C, 1); word(0x10C084, current)
            word(0x10CF88, 0x80); word(0x10CF84, 6)
            u.emu_start(0x4D1EC, 0x4DE24, count=200)
            deferred = current != (controller ^ flip)
            assert read(0x10CF84) == 6
            assert read(0x10CF88) == (0x80 if deferred else 0x7E)
            assert len(callbacks) == (0 if deferred else 1)

# Original special branch for 6517: bit5 bypasses row callback, bit2 skips import.
for flags in (0, 0x20, 0x24):
    reset(flags=flags, card=6517, result=0x7D)
    u.emu_start(0x49744, STOP, count=200)
    assert u.reg_read(UC_MIPS_REG_V0) == (0 if flags else 0x7D)
    assert len(callbacks) == (0 if flags else 1)
    assert len(native_special) == (1 if flags == 0x20 else 0)
    if flags: assert bytes(u.mem_read(CTX + 4, 1))[0] == (flags | 8)
print('PASS original native frame slices + 49744 dispatcher + 49B6C gate: init80/scratch reset, exact returns, completion, absent rows, 8 deferred cases, 6517 exception; registry/probe controlled, full scheduler and consumer not executed')

# Connect the real outer reentry slice to the real complete F30E4 procedure.
# ONLY the movement consumer is modeled between outer invocations.
def sync_piles():
    for player, keys in enumerate(piles):
        base = 0x10E4EC + player * 0xFAC
        word(base + 28, len(keys))
        u.mem_write(base + 0xA80, b''.join(struct.pack('<I',
            6312 | ((k & 1) << 13) | ((k >> 1) << 22)) for k in keys) + b'\0' * 8)
        for key in keys:
            word(0x10E4EC + 0x1F6C + 4 * key, 6312)

# Full native frame function entry/epilogue under stage6. Both first-level and
# nested frame pointers are derived by native code, not supplied by the test.
for depth in (1, 2):
    CTX = 0x10CCE0 + (depth - 1) * 24
    previous = CTX - 24 if depth > 1 else 0
    for active in (0, 1):
        for initial in (([], []), ([18], []), ([], [19]), ([18, 30], [19, 31])):
            reset(); piles = [list(x) for x in initial]
            pending.clear(); movements.clear(); sync_piles()
            word(ROW + 4, 0xF30E4); word(0x111C60, active)
            word(0x10CE60, depth)
            word(0x10CF84, 6); word(0x10CFA8, 0); word(0x10CFB4, 0)
            word(0x10CFB0, 2); word(0x111C58, 0x12345678)
            u.reg_write(UC_MIPS_REG_V0, 0x110000)
            u.emu_start(0x4D0BC, 0x4D0DC, count=20)
            steps = 0
            while read(0x10CF84) == 6:
                u.reg_write(UC_MIPS_REG_RA, STOP)
                u.emu_start(0x4BA48, STOP, count=5000)
                steps += 1
                assert steps < 30
                assert u.reg_read(UC_MIPS_REG_SP) == 0x208000
                assert u.reg_read(UC_MIPS_REG_S0) == 0x12345678
                assert u.reg_read(UC_MIPS_REG_S1) == 0xDEAD1234
                for player, key in pending:
                    piles[player].remove(key)
                pending.clear(); sync_piles()
            expected = []
            for player in (active, 1 - active):
                expected += [('move', player, key) for key in reversed(initial[player])]
                if initial[player]: expected.append(('shuffle', player))
            assert movements == expected and not any(piles)
            assert read(0x10CF84) == 7 and read(0x10CF88) == 0 and read(0x10CFA8) == 0
            assert len(callbacks) == steps and callbacks == [(CTX, previous)] * steps
print('PASS 16 integrations: original frame function stage6 entry/epilogue + original dispatch + full F30E4 + batch/movement producers, depth1/2 previous pointers; imports and consumer controlled, other stages unexecuted')

# The frame's real dispatcher runs two native counter resolver bodies.
# Only their downstream movement/state imports are modeled.
chain_imports = []


def negation_hook(uc, pc, size, data):
    args = tuple(uc.reg_read(reg) for reg in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2))
    chain_imports.append((pc, args))
    uc.reg_write(UC_MIPS_REG_V0, 0)
    uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))


for endpoint in (0xC4790, 0xCA2A8, 0x81194, 0x65BF0):
    u.hook_add(UC_HOOK_CODE, negation_hook, begin=endpoint, end=endpoint)

cases = 0
for resolver, card in ((0x79DC8, 5069), (0x810C4, 4861)):
    for depth in (1, 2, 3):
        CTX = 0x10CCE0 + 24 * (depth - 1)
        for side in (0, 1):
            for prior_flags in (1, 15):
                reset(card=card)
                previous = CTX - 24 if depth > 1 else 0
                if previous:
                    prior = struct.pack('<3H14xI', card, 0x800A | (1 ^ side), (258 << 6) | prior_flags, 42)
                    u.mem_write(previous, prior)
                u.mem_write(CTX + 2, struct.pack('<2H', side, 511 << 6))
                chain_imports.clear()
                word(ROW + 4, resolver)
                word(0x10CE60, depth)
                word(0x10CF84, 6)
                word(0x10CF88, 0x80)
                before = bytes(u.mem_read(CTX, 24))
                u.emu_start(0x4BA48, STOP, count=1000)
                assert read(0x10CF84) == 7 and read(0x10CF88) == 0
                assert read(0x10CE60) == depth
                assert bytes(u.mem_read(CTX, 24)) == before
                assert lookups == [CTX]
                if previous:
                    after = bytearray(prior)
                    after[4] |= 14
                    assert bytes(u.mem_read(previous, 24)) == after
                    assert chain_imports == [
                        (0xC4790, (1 ^ side, 5, 258)),
                        (0xCA2A8, (CTX, 1 ^ side, 5)),
                    ]
                    assert bool((after[4] & ~prior[4]) & 2) == (prior_flags == 1)
                else:
                    assert [pc for pc, _ in chain_imports] == ([0x81194] if resolver == 0x810C4 else [])
                cases += 1
print(f'PASS 5G10.296: {cases} original frame and native negation resolver cases')

# A negated frame rejected at stage 5 exits at stage 7 without slot0.
for depth in (1, 2, 3):
    CTX = 0x10CCE0 + 24 * (depth - 1)
    reset(flags=0x0E)
    chain_imports.clear()
    word(0x10CE60, depth)
    word(0x10CF84, 5)
    u.emu_start(0x4BA48, STOP, count=1000)
    assert read(0x10CF84) == 7 and read(0x10CF88) == 0
    assert not lookups and not callbacks
    assert [(pc, args[0]) for pc, args in chain_imports] == [(0x65BF0, CTX)]
print('PASS 5G10.297: 3 stage-5 rejection exits without resolver dispatch')
