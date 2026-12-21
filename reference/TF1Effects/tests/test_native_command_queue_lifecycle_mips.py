#!/usr/bin/env python3
"""Original enqueue/pump/dispatch/shuffle integration; UI/copy/packet-callback endpoints controlled."""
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
policy, busy = 3, 0
global_busy = 0
packet_observations = []
def hook(uc, pc, size, data):
    if pc in (0xF7650, 0xF7468):
        args = tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))
        if pc == 0xF7650:
            assert args[2] == 8
            uc.mem_write(args[0], bytes(uc.mem_read(args[1], 8)))
        else:
            packet_observations.append(bytes(uc.mem_read(args[0], 8)))
        uc.reg_write(UC_MIPS_REG_V0, args[0])
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA)); return
    if pc == 0x478B8 and policy == 3:
        calls.append((pc, tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))))
        return
    if pc in (0xF7588, 0xF75D0, 0x478B8, 0xEA4DC, 0x48574, 0x4589C, 0x45BFC, 0xD95C8, 0x4827C, 0xDF3F0, 0xF7658, 0xF7698, 0xFC0A0, 0xF7744):
        args = tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))
        calls.append((pc, args))
        if pc == 0x478B8:
            assert args[0] > 0
            value = (0, args[0]-1, args[0]//2)[policy]
        elif pc == 0x45BFC:
            value = busy
        else:
            value = (global_busy if args[0] == 0 else busy) if pc == 0xF75D0 else 0
        uc.reg_write(UC_MIPS_REG_V0, value)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif not (0xD5568 <= pc < 0xD5670 or 0xDF794 <= pc < 0xDF81C or 0xDE650 <= pc < 0xDE664 or 0x47884 <= pc < 0x478E8 or 0xCD700 <= pc < 0xCD870
              or 0x483C4 <= pc < 0x48508 or 0x46ED8 <= pc < 0x47000 or 0xD5A50 <= pc < 0xD5B1C or 0xD6694 <= pc < 0xD6788 or 0xD5974 <= pc < 0xD5A50 or 0xD6AE8 <= pc < 0xD6BF0 or 0xEA5B0 <= pc < 0xEA688 or 0xDE644 <= pc < 0xDE664
              or 0x45938 <= pc < 0x45960
              or 0xCEE7C <= pc < 0xCEF30 or 0xE7400 <= pc < 0xE74F4
              or 0xCD8C4 <= pc < 0xCDF90 or 0xCE07C <= pc < 0xCE2D4):
        raise AssertionError(hex(pc))
def write(uc, access, addr, size, value, data):
    assert 0x200000 <= addr < 0x210000 or 0x10C000 <= addr < 0x112000, hex(addr)

u.hook_add(UC_HOOK_CODE, hook)
u.hook_add(UC_HOOK_MEM_WRITE, write)
# The original swap uses COP1 word loads/stores, not arithmetic.
u.reg_write(UC_MIPS_REG_CP0_STATUS, u.reg_read(UC_MIPS_REG_CP0_STATUS) | (1 << 29))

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

def entry(pc, args=()):
    for r,v in zip((UC_MIPS_REG_A0,UC_MIPS_REG_A1,UC_MIPS_REG_A2,UC_MIPS_REG_A3),args):u.reg_write(r,v)
    u.reg_write(UC_MIPS_REG_SP,STACK);u.reg_write(UC_MIPS_REG_RA,STOP)
    u.reg_write(UC_MIPS_REG_S0,0x1234);u.reg_write(UC_MIPS_REG_S1,0x5678)
    calls.clear();u.emu_start(pc,STOP,count=30000)
    assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
    assert u.reg_read(UC_MIPS_REG_S0)==0x1234 and u.reg_read(UC_MIPS_REG_S1)==0x5678
    return u.reg_read(UC_MIPS_REG_V0)
def reset(n):
    setup(0,n,0)
    put(0x10E4FC+0xFAC,n)
    for addr in (0x10D8C8,0x10D8CC,0x10D8D0,0x10D8D4,0x111CF4,0x111C7C,0x10C088):put(addr,0)
    u.mem_write(0x10C9D0,b'\0');packet_observations.clear()
def enqueue(p,seed):entry(0xCD700,(0x54|(p<<15),seed&0xFFFF,seed>>16,0))
def expected(p,n,seed):
    result=descriptors(p);state=seed
    for i in range(n-1,-1,-1):
        state=(state*0x343FD+0x269EC3)&0xFFFFFFFF
        j=((i+1)*((state>>16)&0x7FFF))>>15
        result[i],result[j]=result[j],result[i]
    return result,state
scenarios=0
for n in (0,1,2,40,80):
    reset(n)
    seed0,seed1=0x12345678,0xFEDCBA98
    enqueue(0,seed0);enqueue(1,seed1)
    assert word(0x10D8C8)==2 and len(packet_observations)==2
    assert packet_observations==[struct.pack('<4H',0x54,0x5678,0x1234,0),struct.pack('<4H',0x8054,0xBA98,0xFEDC,0)]
    assert deck(0)==descriptors(0) and deck(1)==descriptors(1)
    assert word(0x111C58)==0xABCDEF01 and word(0x111CF4)==0
    before0,before1=deck(0),deck(1)
    global_busy=1;assert entry(0xCE07C)==1
    assert word(0x10D8C8)==2 and deck(0)==before0 and deck(1)==before1
    global_busy=0
    assert entry(0xCE07C)==1
    assert word(0x10D8C8)==1
    assert bytes(u.mem_read(0x10D0C0,8))==packet_observations[0]
    assert bytes(u.mem_read(0x10D0C8,8))==packet_observations[1]
    if n>=2:
        assert word(0x111CF4)==1 and word(0x10D8D0)==1
        assert [(pc,a) for pc,a in calls if pc==0xF7588]==[(0xF7588,(19,0,0,0))]
        busy=1
        for _ in range(3):
            assert entry(0xCE07C)==1
            assert not any(pc==0x478B8 or pc==0xF7588 for pc,_ in calls)
            assert word(0x10D8C8)==1 and deck(0)==before0 and deck(1)==before1
        busy=0;assert entry(0xCE07C)==1
        want,state=expected(0,n,seed0)
        assert deck(0)==want and word(0x111C58)==state
        assert sum(pc==0x478B8 for pc,_ in calls)==n
    else:
        assert deck(0)==before0
    assert word(0x111CF4)==0 and deck(1)==before1
    assert entry(0xCE07C)==(1 if n>=2 else 0)
    assert word(0x10D8C8)==0 and bytes(u.mem_read(0x10D0C0,8))==packet_observations[1]
    if n>=2:
        assert word(0x111CF4)==1 and word(0x10D8D0)==1
        # Stage was reset by the outer pump: second command starts at UI19.
        assert [(pc,a) for pc,a in calls if pc==0xF7588]==[(0xF7588,(19,1,0,0))]
        assert entry(0xCE07C)==0
        want,state=expected(1,n,seed1)
        assert deck(1)==want and word(0x111C58)==state
    assert word(0x111CF4)==0
    final0,final1=deck(0),deck(1)
    for _ in range(3):
        assert entry(0xCE07C)==0 and not any(pc==0x478B8 or pc==0xF7588 for pc,_ in calls)
        assert deck(0)==final0 and deck(1)==final1
    scenarios+=1
# Exact 256-slot admission, halfword truncation, full/unsigned corrupt count,
# and mode3 suppression. CD700 has no success receipt contract.
for size in (0,255,256,0xFFFFFFFF):
    reset(2);put(0x10D8C8,size)
    entry(0xCD700,(0x12348054,0xAAAABBBB,0xCCCCDDDD,0xEEEEFFFF))
    if size<256:
        assert word(0x10D8C8)==size+1
        assert bytes(u.mem_read(0x10D0C8+8*size,8))==struct.pack('<4H',0x8054,0xBBBB,0xDDDD,0xFFFF)
        assert len(packet_observations)==1
    else:assert word(0x10D8C8)==size and not packet_observations
# Full queue compaction: real original copy loop visits255 pending slots.
reset(2)
packets=[]
for i in range(256):
    packet=struct.pack('<4H',0xFFF,i,i^0xFFFF,0)
    packets.append(packet);entry(0xCD700,(0xFFF,i,i^0xFFFF,0))
assert word(0x10D8C8)==256
assert entry(0xCE07C)==1
assert word(0x10D8C8)==255 and word(0x111CF4)==0
assert bytes(u.mem_read(0x10D0C0,8))==packets[0]
assert bytes(u.mem_read(0x10D0C8,255*8))==b''.join(packets[1:])
assert not any(pc==0x478B8 or pc==0xF7588 for pc,_ in calls)
# External bit3 handshake can hold a finished command at pump stage2.
reset(2);enqueue(0,0x12345678);entry(0xCE07C)
u.mem_write(0x10C9D0,b'\0');entry(0xCE07C)
assert word(0x111CF4)==2
finished=deck(0)
for _ in range(3):
    assert entry(0xCE07C)==1 and word(0x111CF4)==2 and deck(0)==finished
    assert not any(pc==0x478B8 or pc==0xF7588 for pc,_ in calls)
u.mem_write(0x10C9D0,b'\x08');assert entry(0xCE07C)==0
assert word(0x111CF4)==0 and deck(0)==finished
reset(2);put(0x10C088,3);enqueue(0,0x1234)
assert word(0x10D8C8)==0 and not packet_observations
print(f'PASS original CD700->CE07C->CD8C4->CMD54->RNG/swap: {scenarios} two-command FIFO scenarios, busy retries, shift/reset/no replay,full256 compaction,bit3 handshake,256-slot/truncation/mode3 negatives; UI/copy/packet-callback endpoints controlled,no game proof')

for side in (0, 1):
    for count in (0, 1, 4):
        reset(4)
        policy, busy, global_busy = 3, 0, 0
        hands = [0x10E60C + player * 0xFAC for player in (0, 1)]
        values = [descriptors(side ^ player)[:4] for player in (0, 1)]
        for player in (0, 1):
            put(0x10E4F8 + player * 0xFAC, count if player == side else 4)
            u.mem_write(hands[player], struct.pack('<4I', *values[player]))
        seed = 0x12345678
        decks_before = [deck(player) for player in (0, 1)]
        entry(0xCD700, (0x4E | side << 15, seed & 0xFFFF, seed >> 16, 0))
        for _ in range(12):
            if not entry(0xCE07C) and not word(0x10D8C8):
                break
        else:
            raise AssertionError('CMD 0x4E did not drain')
        shuffled = values[side].copy()
        for i in range(count - 1, 0, -1):
            seed = (seed * 0x343FD + 0x269EC3) & 0xFFFFFFFF
            j = ((i + 1) * ((seed >> 16) & 0x7FFF)) >> 15
            shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
        assert list(struct.unpack('<4I', u.mem_read(hands[side], 16))) == shuffled
        assert list(struct.unpack('<4I', u.mem_read(hands[side ^ 1], 16))) == values[side ^ 1]
        assert [deck(player) for player in (0, 1)] == decks_before
print('PASS 5G10.388: six native Hand shuffle cases through the FIFO')

assert word(0x10A21C + 4 * 4) == 0xCD93C
assert word(0xCD93C) == 0x0C03565D and word(0xCD940) == 0
for old_side in (0, 1):
    for packet_side in (0, 1):
        reset(4)
        put(0x111C60, old_side)
        put(0x111C64, 7)
        put(0x111C6C, 5)
        put(0x111C8C, 17)
        put(0x111C90, 18)
        entry(0xCD700, (4 | packet_side << 15, 0, 0, 0))
        assert word(0x111C60) == old_side and word(0x111C64) == 7
        for _ in range(12):
            if not entry(0xCE07C) and not word(0x10D8C8):
                break
        else:
            raise AssertionError('CMD 0x04 did not drain')
        assert word(0x111C60) == (old_side ^ 1)
        assert word(0x111C64) == 8
        assert word(0x111C6C) == 7
        assert word(0x111C8C) == word(0x111C90) == 0
print('PASS 5G10.390: four original turn transitions through the FIFO')

for first in (0, 1):
    for sizes in ((5, 5), (4, 6)):
        reset(8)
        put(0x10C090, first)
        put(0x111C60, first ^ 1)
        put(0x111C64, 0)
        for side, count in enumerate(sizes):
            put(0x10E4F8 + side * 0xFAC, count)
        u.reg_write(UC_MIPS_REG_SP,STACK)
        u.emu_start(0x46ED8,0x46F94,count=2000)
        assert u.reg_read(UC_MIPS_REG_PC) in (0x46F90,0x46F94)
        assert word(0x111C60)==first and word(0x111C64)==0
        expected_packets = [(0x55 | side << 15, 0, sizes[side], 0)
                            for side in (first, first ^ 1)]
        assert word(0x10D8C8)==2
        assert packet_observations==[struct.pack('<4H', *packet) for packet in expected_packets]
        assert word(0x10E4F8)==word(0x10F4A4)==0
print('PASS 5G10.392: four opening-duel side and initial draw batch cases')

for mode in (0, 3):
    for side in (0, 1):
        reset(5)
        put(0x111C78, mode)
        put(0x10C084, side)
        put(0x111C6C, 2)
        u.reg_write(UC_MIPS_REG_SP, STACK)
        u.emu_start(0x46F94, 0x47000, count=2000)
        assert u.reg_read(UC_MIPS_REG_PC) == 0x47000
        assert word(0x111C6C) == (7 if mode == 3 else 2)
        expected = [(13 | side << 15, 0, 0, 0), (0x66, 0, 5, 0)] if mode == 3 else []
        assert packet_observations == [struct.pack('<4H', *packet) for packet in expected]
        assert word(0x10D8C8) == len(expected)
print('PASS 5G10.394: four opening handoff mode contrasts')

assert word(0x10A21C + 0x66 * 4) == 0xCDF5C
for side in (0, 1):
    reset(5)
    put(0x10C084, side)
    put(0x111C60, side ^ 1)
    put(0x111C64, 11)
    put(0x111C6C, 7)
    u.mem_write(0x10D0C0, struct.pack('<4H', 0x66, 0, 5, 0))
    put(0x10D8CC, 1)
    put(0x10D8D0, 0)
    for step, busy in enumerate((1, 1, 0)):
        entry(0xD6694)
        expected = [(0x4589C, (side, 5))] if step == 0 else []
        assert [(pc, args[:2]) for pc, args in calls if pc == 0x4589C] == expected
        assert sum(pc == 0x45BFC for pc, _ in calls) == 1
        assert word(0x10D8CC) == busy
        assert (word(0x111C60), word(0x111C64), word(0x111C6C)) == (side ^ 1, 11, 7)
print('PASS 5G10.395: CMD 0x66 dispatches the opening UI request once per side')

for selector, mode in ((140, 1), (169, 2), (203, 2), (204, None)):
    reset(5)
    put(0x111C64, 11)
    put(0x111C6C, 7)
    u.mem_write(0x10D0C0, struct.pack('<4H', 0x66, 0, selector, 12))
    put(0x10D8CC, 1)
    put(0x10D8D0, 0)
    for step, busy in enumerate((1, 1, 0)):
        entry(0xD6694)
        notifications = [args for pc, args in calls if pc == 0xF7588]
        if step == 0 and mode is not None:
            assert len(notifications) == 1
            assert notifications[0][:2] == (0x31, mode)
            assert notifications[0][3] == (3 if mode == 2 else 0)
        else:
            assert not notifications
        assert [(pc, args[1]) for pc, args in calls if pc == 0x4589C] == (
            [(0x4589C, selector)] if step == 0 and mode is None else [])
        assert word(0x10D8CC) == busy
        assert (word(0x111C64), word(0x111C6C)) == (11, 7)
print('PASS CMD66: three message modes, range boundaries, busy and release')

assert word(0x10A21C + 0x0D * 4) == 0xCD9CC
for side in (0, 1):
    reset(5)
    put(0x111C78, 3)
    put(0x10C084, side)
    put(0x111C60, side ^ 1)
    put(0x111C64, 9)
    put(0x111C6C, 2)
    u.reg_write(UC_MIPS_REG_SP, STACK)
    u.emu_start(0x46F94, 0x47000, count=2000)
    assert word(0x111C6C) == 7 and word(0x10D8C8) == 2

    observed = []
    for _ in range(20):
        result = entry(0xCE07C)
        observed.extend((pc, args) for pc, args in calls if pc in (0xD95C8, 0x4589C))
        if not result and not word(0x10D8C8):
            break
    else:
        raise AssertionError('opening mode 3 tail did not drain')
    assert [pc for pc, _ in observed] == [0xD95C8, 0x4589C]
    assert observed[1][1][:2] == (side, 5)
    assert (word(0x111C60), word(0x111C64), word(0x111C6C)) == (side ^ 1, 9, 1)
print('PASS 5G10.396: mode 3 opening tail commits phase before its UI request')

for command, target_phase, site in ((0x0C, 0, 0xCD9BC), (0x0D, 1, 0xCD9CC), (0x0E, 2, 0xCD9DC), (0x0F, 3, 0xCD9EC), (0x10, 4, 0xCD9FC), (0x11, 5, 0xCDA0C)):
    assert word(0x10A21C + command * 4) == site
    for side in (0, 1):
        for previous_phase in (2, 3, 4, 5):
            reset(5)
            put(0x111C60, side)
            put(0x111C64, 4)
            put(0x111C6C, previous_phase)
            entry(0xCD700, (command | side << 15, 0, 0, 0))
            updates = []
            for _ in range(12):
                result = entry(0xCE07C)
                updates.extend(args for pc, args in calls if pc == 0xF7588)
                if not result and not word(0x10D8C8):
                    break
            else:
                raise AssertionError(f'CMD {command:#04x} did not drain')
            assert (word(0x111C60), word(0x111C64), word(0x111C6C)) == (side, 4, target_phase)
            assert updates == [(4, side, target_phase, 0), (36, 0, 0, 0)]
print('PASS 48 native phase commits across CMD 0x0C–0x11')

assert word(0x10AC9C + 4) == 0x4827C
for side in (0, 1):
    for phase, command in ((0, 0x0C), (1, 0x0D)):
        reset(5)
        busy = global_busy = 0
        put(0x111C60, side)
        put(0x111C6C, 7)
        put(0x111C7C, 0)
        put(0x111C88, 1)
        put(0x111C8C, phase + 1)
        put(0x111C90, 1)
        entry(0xCD700, (command | side << 15, 0, 0, 0))
        commits = []
        handle = u.hook_add(UC_HOOK_CODE, lambda uc, pc, size, data:
                            commits.append((word(0x111C8C), word(0x111C90))),
                            begin=0xD5A94, end=0xD5A94)
        for _ in range(12):
            entry(0x483C4)
            if any(pc == 0x4827C for pc, _ in calls):
                break
        else:
            raise AssertionError('outer phase callback did not resume')
        u.hook_del(handle)
        assert commits == [(phase + 1, 1)]
        assert word(0x111C6C) == phase
        assert word(0x10D8C8) == word(0x10D8CC) == 0
print('PASS 5G10.407: four outer-frame commits before phase callback')

# The original FIFO carries coordinates only. Replace the physical key after
# enqueue and check which record is marked by the unmodified consumer.
for side in (0, 1):
    for slot in (0, 4):
        for replace in (False, True):
            reset(5)
            busy = global_busy = 0
            record = 0x10E4EC + side * 0xFAC + slot * 20
            original = 6312 | (2 << 22)
            replacement = 6312 | (3 << 22)
            put(record + 0x30, original)
            put(record + 0x38, 1)
            put(record + 0x40, 0)
            entry(0xCD700, (0x20 | side << 15, slot, 0, 0))
            assert packet_observations == [struct.pack('<4H', 0x20 | side << 15, slot, 0, 0)]
            if replace:
                put(record + 0x30, replacement)
            for _ in range(12):
                entry(0xCE07C)
                if word(0x10D8C8) == word(0x10D8CC) == 0:
                    break
            else:
                raise AssertionError('CMD 0x20 did not drain')
            assert word(record + 0x30) == (replacement if replace else original)
            assert word(record + 0x40) == (1 << 21) | (1 << 22)
print('PASS 5G10.419: eight FIFO cases distinguish original and replacement physical keys')

for side in (0, 1):
    reset(5)
    busy = global_busy = 0
    enqueue_slots = []

    def capture_enqueue(uc, pc, size, data):
        enqueue_slots.append(uc.reg_read(UC_MIPS_REG_A0))

    # The delay slot has set a0 by the time the notification stub runs.
    handle = u.hook_add(UC_HOOK_CODE, capture_enqueue, begin=0xF7468, end=0xF7468)
    try:
        seed = 0x12345678
        enqueue(side, seed)
        enqueue(side, seed)
    finally:
        u.hook_del(handle)
    packet = struct.pack('<4H', 0x54 | (side << 15), 0x5678, 0x1234, 0)
    assert enqueue_slots == [0x10D0C8, 0x10D0D0]
    assert packet_observations == [packet, packet]

    dispatch_slots = []
    for _ in range(20):
        count = word(0x10D8C8)
        result = entry(0xCE07C)
        next_count = word(0x10D8C8)
        if next_count < count:
            assert next_count == count - 1
            active = bytes(u.mem_read(0x10D0C0, 8))
            dispatch_slots.append((next_count, active))
            if next_count:
                assert bytes(u.mem_read(0x10D0C8, 8)) == packet
        if not result and not next_count:
            break
    else:
        raise AssertionError('identical packets did not drain')
    assert dispatch_slots == [(1, packet), (0, packet)]
print('PASS 5G10.467: identical FIFO packets have distinct enqueue/dequeue positions')

for side in (0,1):
    for alternate_first in (False,True):
        reset(5)
        busy=0
        global_busy=1
        packet=(0x54|(side<<15),0x5678,0x1234,0)
        if alternate_first:
            entry(0xCD7D8,packet)
        entry(0xCD700,packet)
        if not alternate_first:
            entry(0xCD7D8,packet)
        assert word(0x10D8C8)==2
        assert packet_observations==[struct.pack('<4H',*packet)]
        assert bytes(u.mem_read(0x10D0C8,16))==struct.pack('<4H',*packet)*2
        copies=[]

        def observe_promotion(uc,pc,size,data):
            copies.append((word(0x10D8C8),uc.reg_read(UC_MIPS_REG_A0),uc.reg_read(UC_MIPS_REG_A1)))

        handle=u.hook_add(UC_HOOK_CODE,observe_promotion,begin=0xCE124,end=0xCE124)
        try:
            for _ in range(3):
                assert entry(0xCE07C)==1
                assert word(0x10D8C8)==2 and not copies
            global_busy=0
            for _ in range(20):
                result=entry(0xCE07C)
                if not result and not word(0x10D8C8):
                    break
            else:
                raise AssertionError('mixed insertion paths did not drain')
        finally:
            u.hook_del(handle)
        assert copies==[(2,0x10D0C0,0x10D0C8),(1,0x10D0C0,0x10D0C8)]
print('PASS four mixed insertion FIFO cases and busy promotion barriers')

text_section = next(s for s in sections if s[1] == 1 and s[2] & 4 and s[3] == 0)
text = binary[text_section[4]:text_section[4]+text_section[5]]
direct_count_stores = [
    (i * 4, opcode)
    for i, (opcode,) in enumerate(struct.iter_unpack('<I', text))
    if (opcode >> 26) in (40, 41, 43) and (opcode & 0xFFFF) == 0xD8C8
]
assert direct_count_stores == [(0xCD7C8,0xAC64D8C8),(0xCD864,0xAC64D8C8),(0xCE144,0xAC43D8C8)]
print('PASS bounded FIFO count-store inventory: two append increments and one promotion decrement')
