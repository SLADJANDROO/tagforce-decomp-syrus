#!/usr/bin/env python3
"""Original 2F7B8 continuation/command19 producer. Replay consumer not executed."""
from pathlib import Path
import hashlib, struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2,
    UC_MIPS_REG_A3, UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_PC, UC_MIPS_REG_V0)
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/codex'))
from inventory_native_queue import EU_SHA256, text_section
blob = (ROOT / 'originals/gmodule/libduel_eng.prx').read_bytes()
assert hashlib.sha256(blob).hexdigest() == EU_SHA256
address, offset, size = text_section(blob)
u = Uc(UC_ARCH_MIPS, UC_MODE_MIPS32 | UC_MODE_LITTLE_ENDIAN)
u.mem_map(0, 0x120000); u.mem_map(0x200000, 0x10000)
u.mem_write(address, blob[offset:offset + size])
ROW, PROBE, STOP = 0x201000, 0x202000, 0x203000
callbacks, commands = [], []
row_present = True

def word(a, v): u.mem_write(a, struct.pack('<I', v))
def read(a): return struct.unpack('<I', u.mem_read(a, 4))[0]
def byte(a): return bytes(u.mem_read(a, 1))[0]
def setbyte(a, v): u.mem_write(a, bytes([v]))

def hook(uc, pc, size, data):
    if pc == 0x48D74:
        uc.reg_write(UC_MIPS_REG_V0, ROW if row_present else 0)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif pc == 0xEFA80:
        a, b, c, d = [uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3)]
        assert (a, b) == (0x19, 0xffffffff) and d in (24, 48)
        commands.append((c, d, bytes(uc.mem_read(c, d))))
        uc.reg_write(UC_MIPS_REG_V0, 1)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif pc == PROBE:
        callbacks.append((uc.reg_read(UC_MIPS_REG_A0), uc.reg_read(UC_MIPS_REG_A1),
            read(0x10CF88), read(0x10CF8C), read(0x10CF90)))
    elif not any(lo <= pc < hi for lo, hi in (
        (0x2F7B8, 0x2FA00), (0x49744, 0x49808), (PROBE, PROBE + 16))):
        raise AssertionError(f'Unexpected execution {pc:#x}')
u.hook_add(UC_HOOK_CODE, hook)

def probe(result):
    u.mem_write(PROBE, struct.pack('<4I', 0x3c020000 | (result >> 16),
        0x34420000 | (result & 0xffff), 0x03e00008, 0))
    u.ctl_remove_cache(PROBE, PROBE + 16)

def call(entry=0x2F7B8):
    u.reg_write(UC_MIPS_REG_RA, STOP); u.reg_write(UC_MIPS_REG_SP, 0x208000)
    u.emu_start(entry, STOP, count=500)
    assert u.reg_read(UC_MIPS_REG_PC) == STOP and u.reg_read(UC_MIPS_REG_SP) == 0x208000
    return u.reg_read(UC_MIPS_REG_V0)

for index in (0, 1, 3):
    callbacks.clear(); commands.clear()
    current = 0x10CCE0 + index * 24
    previous = current - 24 if index else 0
    u.mem_write(0x10CCE0, b'\0' * 120)
    u.mem_write(current, struct.pack('<H', 4348))
    if previous: u.mem_write(previous, struct.pack('<H', 6312))
    word(0x10CE64, index); word(ROW + 4, PROBE)
    setbyte(0x10C9DF, 0)
    word(0x10CF88, 0x55); word(0x10CF8C, 11); word(0x10CF90, 12)
    probe(0x7E)
    assert call() == 0
    assert callbacks == [(current, previous, 0x80, 0, 0)]
    assert byte(0x10C9DF) == 1 and read(0x10CF88) == 0x7E
    assert read(0x10CE6C) == current and not commands
    # A suspended reentry preserves phase/scratch rather than resetting them.
    word(0x10CF8C, 33); word(0x10CF90, 44); probe(0xffffffff)
    assert call() == 0
    assert callbacks[-1] == (current, previous, 0x7E, 33, 44)
    assert byte(0x10C9DF) == 1 and read(0x10CF88) == 0xffffffff
    probe(0)
    assert call() == 0
    assert callbacks[-1] == (current, previous, 0xffffffff, 33, 44)
    assert byte(0x10C9DF) == 2 and read(0x10CF88) == 0 and not commands
    # Completion is serialized on the NEXT invocation, current + previous if any.
    assert call() == 1 and len(callbacks) == 3
    start, length, payload = commands[-1]
    assert (start, length) == (previous or current, 48 if previous else 24)
    assert payload == bytes(u.mem_read(start, length))
    assert byte(0x10C9DF) == 2  # producer does not reset its own protocol state
    assert call() == 1 and commands[-1] == commands[-2]  # caller must own completion

# Same native absent-row completion fallback; protocol still waits one invocation.
row_present = False; callbacks.clear(); commands.clear(); setbyte(0x10C9DF, 0)
assert call() == 0 and read(0x10CF88) == 0 and byte(0x10C9DF) == 2
assert call() == 1 and len(commands) == 1 and not callbacks
print('PASS original 2F7B8 +49744: init/resume/complete/next-call command19, exact phase, indices0/1/3, previous-frame payload24/48, missing-row fallback, repeated-completion counterexample; lookup/serializer controlled, replay not executed')

# Execute full surrounding driver with only its bit6 work pending. Other priority
# branches are excluded explicitly by flag setup, not stubbed as successful.
row_present = True; callbacks.clear(); commands.clear()
setbyte(0x10C9D0, 0); setbyte(0x10C9D1, 0)
setbyte(0x10C9DF, 0); probe(0x7E)
assert call(0x2F8B0) == 0 and not commands and not callbacks
setbyte(0x10C9D1, 0x40)
assert call(0x2F8B0) == 1 and byte(0x10C9D1) == 0x40
assert byte(0x10C9DF) == 1 and len(callbacks) == 1 and not commands
probe(0)
assert call(0x2F8B0) == 1 and byte(0x10C9D1) == 0x40
assert byte(0x10C9DF) == 2 and len(callbacks) == 2 and not commands
assert call(0x2F8B0) == 1 and byte(0x10C9D1) == 0 and len(commands) == 1
assert call(0x2F8B0) == 0 and len(commands) == 1 and len(callbacks) == 2
print('PASS full original 2F8B0 bit6 path: no work, suspended work retained, zero phase waits, next invocation serializes and clears bit6, subsequent call does not duplicate; priority branches and replay excluded')
