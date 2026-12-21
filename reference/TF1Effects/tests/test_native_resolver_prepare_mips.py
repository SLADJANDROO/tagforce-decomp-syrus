#!/usr/bin/env python3
"""Original command18 frame preparation and 65BF0 admission; imports controlled.

Executes EFB1C command18/F01FC, 65BF0 and 49808 unchanged.
F7650/F69F8, row lookup, classification and setup imports are controlled.
No real transport, complete admission coverage or game runtime is claimed.
"""
from pathlib import Path
import hashlib, struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3,
    UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_PC, UC_MIPS_REG_V0)
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/codex'))
from inventory_native_queue import EU_SHA256, text_section
blob = (ROOT / 'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(blob).hexdigest() == EU_SHA256
address, offset, size = text_section(blob)
u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
u.mem_map(0, 0x120000); u.mem_map(0x200000, 0x10000)
u.mem_write(address, blob[offset:offset + size])
# Hash-gated original switch-table bytes mapped via ELF section addresses.
shoff = struct.unpack_from('<I', blob, 32)[0]
entsize, count = struct.unpack_from('<HH', blob, 46)
for i in range(count):
    sec = struct.unpack_from('<10I', blob, shoff + i * entsize)
    if sec[1] != 8 and sec[3] <= 0x10A5D0 and 0x10A650 <= sec[3] + sec[5]:
        table = blob[sec[4] + 0x10A5D0 - sec[3]:sec[4] + 0x10A650 - sec[3]]
        break
else: raise AssertionError('Missing original dispatch table')
assert struct.unpack_from('<I', table, 0x19 * 4)[0] == 0xF0328
assert struct.unpack_from('<I', table, 0x18 * 4)[0] == 0xF01FC
u.mem_write(0x10A5D0, table)
STOP = 0x203000
copies = []
received = b''
receive_length = 0
row_present = True
category = 0
preparations, rejections, categories = [], [], []

def word(a, v): u.mem_write(a, struct.pack('<I', v & 0xffffffff))
def read(a): return struct.unpack('<I', u.mem_read(a, 4))[0]
def hook(uc, pc, size, data):
    a, b, c = [uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2)]
    if pc == 0x48D74:
        uc.reg_write(UC_MIPS_REG_V0, 0x201000 if row_present else 0)
    elif pc == 0xFC108:
        categories.append(a); uc.reg_write(UC_MIPS_REG_V0, category)
    elif pc == 0xFC150:
        uc.reg_write(UC_MIPS_REG_V0, 1)  # skip separate per-object marking branch
    elif pc == 0x486FC:
        preparations.append((a, b)); uc.reg_write(UC_MIPS_REG_V0, 0)
    elif pc == 0xEF8DC:
        rejections.append((a, b, c, uc.reg_read(UC_MIPS_REG_A3)))
        uc.reg_write(UC_MIPS_REG_V0, 1)
    elif pc == 0xF7650:
        copies.append((a, b, c)); uc.mem_write(a, bytes(uc.mem_read(b, c)))
        uc.reg_write(UC_MIPS_REG_V0, a)
    elif pc == 0xF69F8:
        assert a == 0x10C6D0
        # Explicit stale bytes following a short controlled read, not transport proof.
        uc.mem_write(a, received + b'\xA5' * (64 - len(received)))
        uc.reg_write(UC_MIPS_REG_V0, receive_length)
    elif not any(lo <= pc < hi for lo, hi in (
        (0xEF910, 0xEFBCC),
        (0xF01FC, 0xF0328), (0xF0458, 0xF0468),
        (0x49808, 0x4983C), (0x65BF0, 0x65EE4))):
        raise AssertionError(f'Unexpected original branch {pc:#x}')
    else: return
    uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
u.hook_add(UC_HOOK_CODE, hook)

def call(entry):
    u.reg_write(UC_MIPS_REG_RA, STOP); u.reg_write(UC_MIPS_REG_SP, 0x208000)
    u.emu_start(entry, STOP, count=3000)
    assert u.reg_read(UC_MIPS_REG_PC) == STOP and u.reg_read(UC_MIPS_REG_SP) == 0x208000
    return u.reg_read(UC_MIPS_REG_V0)

# Row existence/callback gate is native49808; pointer is not executed here.
word(0x201004, 0x202000)

def scenario(index, player, position, *, flags=0, card=4348, cat=0,
             present=True, matches=True, group_bits=0, expected=True, serial=18):
    global received, receive_length, row_present, category
    row_present, category = present, cat
    preparations.clear(); rejections.clear(); categories.clear(); copies.clear()
    ctx = bytearray(24)
    struct.pack_into('<H', ctx, 0, card)
    ctx[2] = player | (position << 1)
    ctx[3] = group_bits << 4
    struct.pack_into('<H', ctx, 4, (serial << 6) | flags)
    current = 0x10CCE0 + index * 24
    u.mem_write(0x10CCE0, b'\xB6' * 120)
    received = struct.pack('<HH', 0x18, index) + ctx
    receive_length = len(received)
    word(0x10C9D0, 0x2000)  # no block bit; preserve unrelated flags
    u.mem_write(0x10C9D1, b'\xA0')  # accounting1 ->0 leaves unrelated bit5
    u.mem_write(0x10C9DF, b'\x07')
    word(0x10CF88, 0x66)
    field = 0x10E4EC + player * 0xFAC + position * 20
    physical = serial if matches else serial ^ 2
    u.mem_write(field + 0x31, bytes([(physical & 1) << 5]))
    u.mem_write(field + 0x32, struct.pack('<H', (physical >> 1) << 6))
    assert call(0xEFB1C) == 1
    assert read(0x10CE64) == index and read(0x10CF88) == 0x66
    assert bytes(u.mem_read(current, 24)) == ctx
    assert copies == [(current, 0x10C6D4, 24)]
    assert preparations == ([] if flags & 2 else [(current, index)])
    assert categories == ([] if flags & 2 or not present or read(0x201004) == 0 else [card])
    assert bytes(u.mem_read(0x10C9D1, 1))[0] == (0x60 if expected else 0x20)
    assert bytes(u.mem_read(0x10C9DF, 1))[0] == (0 if expected else 7)
    assert rejections == ([] if expected else [(0x19, 0, 0, 0)])

for index in (0, 1, 3):
    for player in (0, 1):
        for position in (0, 4):
            scenario(index, player, position)
            scenario(index, player, position, cat=2, matches=True)
            scenario(index, player, position, cat=2, matches=False, expected=False)

scenario(1, 0, 2, flags=2, expected=False)  # native byte4bit1 rejection
scenario(1, 0, 2, present=False, expected=False)
word(0x201004, 0)
scenario(1, 0, 2, expected=False)  # missing slot0
word(0x201004, 0x202000)
scenario(1, 0, 2, flags=4, expected=False)  # unlisted card in flagged branch
scenario(1, 0, 2, cat=2, matches=False, group_bits=2)  # native bypass branch
scenario(1, 0, 2, cat=2, matches=False, card=6616)  # native ID exception
for serial in (130, 255, 510, 511):
    scenario(1, 1, 4, cat=2, serial=serial)
    scenario(1, 1, 4, cat=2, serial=serial, matches=False, expected=False)
print('PASS original command18 +65BF0 +49808:36 side/position/index scenarios and14 flag/row/callback/exception/high9-bit signature cases;24-byte context copy,index,phase preservation,protocol reset/workbit or empty command19; category/setup/lookup/transport controlled,no game admission proof')
