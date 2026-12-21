#!/usr/bin/env python3
"""Original CMD54 consumer + Deck permutation; UI endpoints controlled; bounded RNG also exercised unchanged.
No emulator/game execution and no random-distribution claim.
"""
from pathlib import Path
import hashlib, struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.mips_const import *
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/codex'))
from inventory_native_queue import EU_SHA256
binary = (ROOT / 'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(binary).hexdigest() == EU_SHA256
sh = struct.unpack_from('<I', binary, 32)[0]
sections = [struct.unpack_from('<10I', binary, sh + 40*i) for i in range(struct.unpack_from('<H', binary, 48)[0])]
u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
u.ctl_set_cpu_model(UC_CPU_MIPS32_24KF)
u.mem_map(0, 0x120000)
u.mem_map(0x200000, 0x10000)
for s in sections:
    if s[2] & 2 and s[1] != 8:
        u.mem_write(s[3], binary[s[4]:s[4]+s[5]])
def word(addr): return struct.unpack('<I', u.mem_read(addr, 4))[0]
def put(addr, value): u.mem_write(addr, struct.pack('<I', value))
assert word(0x10A21C + 0x54*4) == 0xCDE3C
assert word(0xCDE3C) == 0x0C03555A and word(0xCDE40) == 0
STOP, STACK = 0x203000, 0x208000
calls = []
policy, busy = 0, 0
def hook(uc, pc, size, data):
    if pc == 0x478B8 and policy == 3:
        calls.append((pc, tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))))
        return
    if pc in (0xF7588, 0xF75D0, 0x478B8):
        args = tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))
        calls.append((pc, args))
        if pc == 0x478B8:
            assert args[0] > 0
            value = (0, args[0]-1, args[0]//2)[policy]
        else:
            value = busy if pc == 0xF75D0 else 0
        uc.reg_write(UC_MIPS_REG_V0, value)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif not (0xD5568 <= pc < 0xD5670 or 0xDF794 <= pc < 0xDF81C or 0xDE650 <= pc < 0xDE664 or 0x47884 <= pc < 0x478E8):
        raise AssertionError(hex(pc))
def write(uc, access, addr, size, value, data):
    assert (0x200000 <= addr < 0x210000 or addr in (0x10D8CC, 0x10D8D0, 0x111C58)
            or any(0x10E88C + p*0xFAC <= addr < 0x10E88C + p*0xFAC + 80*4 for p in (0,1))), hex(addr)
u.hook_add(UC_HOOK_CODE, hook)
u.hook_add(UC_HOOK_MEM_WRITE, write)
# The original swap uses COP1 word loads/stores, not arithmetic.
u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | (1 << 29))
def run():
    u.reg_write(UC_MIPS_REG_SP, STACK)
    u.reg_write(UC_MIPS_REG_RA, STOP)
    u.reg_write(UC_MIPS_REG_S0, 0x1234)
    u.reg_write(UC_MIPS_REG_S1, 0x5678)
    calls.clear()
    u.emu_start(0xD5568, STOP, count=20000)
    assert u.reg_read(UC_MIPS_REG_PC) == STOP
    assert u.reg_read(UC_MIPS_REG_SP) == STACK
    assert u.reg_read(UC_MIPS_REG_S0) == 0x1234 and u.reg_read(UC_MIPS_REG_S1) == 0x5678

def descriptors(p):
    # Equal printed IDs with distinct physical keys and high bits retained.
    return [6312 | ((i & 1) << 13) | ((i >> 1) << 22) | (p << 16) for i in range(80)]
def setup(player, n, seed):
    for p in (0,1):
        put(0x10E4FC+p*0xFAC, n if p == player else 80)
        u.mem_write(0x10E88C+p*0xFAC, struct.pack('<80I', *descriptors(p)))
    u.mem_write(0x10D0C0, struct.pack('<4H', 0x54 | (player << 15), seed & 0xFFFF, seed >> 16, 0xBEEF))
    put(0x10D8D0, 0); put(0x10D8CC, 0x7777); put(0x111C58, 0xABCDEF01)
def deck(p): return list(struct.unpack('<80I', u.mem_read(0x10E88C+p*0xFAC, 320)))
count = 0
for player in (0,1):
    for n in (0,1,2,3,40,80):
        for seed in (0,0xFFFFFFFF,0x12345678):
            for policy in range(4):
                setup(player,n,seed); before = deck(player)
                run()
                if n < 2:
                    assert not calls and word(0x10D8CC) == 0 and word(0x10D8D0) == 0
                    assert word(0x111C58) == 0xABCDEF01 and deck(player) == before
                else:
                    assert calls == [(0xF7588,(19,player,0,0))]
                    assert word(0x10D8D0) == 1 and word(0x10D8CC) == 0x7777
                    assert deck(player) == before and word(0x111C58) == 0xABCDEF01
                    busy = 1; run()
                    assert [pc for pc,_ in calls] == [0xF75D0]
                    assert deck(player) == before and word(0x111C58) == 0xABCDEF01
                    busy = 0; run()
                    assert [args[0] for pc,args in calls if pc == 0x478B8] == list(range(n,0,-1))
                    assert calls[0][0] == 0xF75D0 and calls[-1] == (0xF7588,(20,player,13,0))
                    expected = before[:]
                    final_seed = seed
                    for i in range(n-1,-1,-1):
                        if policy == 3:
                            final_seed = (final_seed * 0x343FD + 0x269EC3) & 0xFFFFFFFF
                            j = ((i+1) * ((final_seed >> 16) & 0x7FFF)) >> 15
                        else:
                            j = (0,i,(i+1)//2)[policy]
                        expected[i],expected[j] = expected[j],expected[i]
                    assert deck(player) == expected
                    assert word(0x111C58) == final_seed and word(0x10D8CC) == 0
                    assert word(0x10D8D0) == 1 # outer dispatcher owns further phase/reset
                assert deck(1-player) == descriptors(1-player)
                assert word(0x10E4FC+player*0xFAC) == n
                count += 1
# Unknown consumer stage is inert; not a new command or an error recovery path.
for player in (0,1):
    setup(player,40,0xFEDCBA98);put(0x10D8D0,2);run()
    assert not calls and deck(player) == descriptors(player)
    assert word(0x111C58) == 0xABCDEF01 and word(0x10D8CC) == 0x7777
# Counterexample to consumer-level idempotence: completed stage1 can execute
# again when called outside the queue lifecycle. Private procedure guards matter.
policy = 3; busy = 0
for player in (0,1):
    setup(player,40,0x12345678)
    run(); run()
    once = deck(player)
    run()
    assert sum(pc == 0x478B8 for pc,_ in calls) == 40
    expected = once[:]; state = 0x12345678
    for i in range(39,-1,-1):
        state = (state * 0x343FD + 0x269EC3) & 0xFFFFFFFF
        j = ((i+1) * ((state >> 16) & 0x7FFF)) >> 15
        expected[i],expected[j] = expected[j],expected[i]
    assert deck(player) == expected and expected != once
    assert word(0x111C58) == state and word(0x10D8D0) == 1
# COP1 transport must preserve arbitrary descriptor bits, including NaN-shaped
# words; it is not a numeric float operation. Test aliased swap too.
swap_cases = 0
for a in (0, 0xFFFFFFFF, 0x7FC00001, 0x80000000, 0x3F800000):
    for b in (0, 0xFFFFFFFF, 0x7FA12345, 0x80000000):
        for alias in (False, True):
            left, right = 0x201000, 0x201000 if alias else 0x201004
            put(left, a)
            if not alias: put(right, b)
            u.reg_write(UC_MIPS_REG_A0, left); u.reg_write(UC_MIPS_REG_A1, right)
            u.reg_write(UC_MIPS_REG_RA, STOP); u.reg_write(UC_MIPS_REG_SP, STACK)
            u.emu_start(0xDE650, STOP, count=10)
            assert u.reg_read(UC_MIPS_REG_PC) == STOP
            assert word(left) == (a if alias else b) and word(right) == a
            swap_cases += 1
assert swap_cases == 40
print(f'PASS CMD54 original consumer/permutation/swap: {count} scenarios + 2 unknown-stage negatives + {swap_cases} raw-word swaps + 2 replay counterexamples; UI mocked; 36 unmocked-RNG scenarios (24 reach RNG), others controlled; no game/queue-drain/distribution proof')
