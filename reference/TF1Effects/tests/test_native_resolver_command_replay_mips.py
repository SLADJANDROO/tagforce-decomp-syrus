#!/usr/bin/env python3
"""Original deferred completion producer/envelope/consumer; backend is controlled.

Executes 2F7B8 state2, EFA80, EF910, EFB1C and command19/F0328 unchanged.
F7650 memcpy and F68AC/F69F8 transport endpoints are explicit controlled imports.
No real transport, admission, other command cases or game runtime is claimed.
"""
from pathlib import Path
import hashlib, struct, sys
from unicorn import Uc, UC_ARCH_MIPS, UC_MODE_MIPS32, UC_MODE_LITTLE_ENDIAN, UC_HOOK_CODE
from unicorn.mips_const import (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2,
    UC_MIPS_REG_RA, UC_MIPS_REG_SP, UC_MIPS_REG_PC, UC_MIPS_REG_V0,
    UC_MIPS_REG_S1, UC_MIPS_REG_S5)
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
u.mem_write(0x10A5D0, table)
STOP = 0x203000
sent, copies, local_dispatches, outer_calls = [], [], [], []
fifo_busy = 0
received = b''
receive_length = 0
send_result = 1

def word(a, v): u.mem_write(a, struct.pack('<I', v & 0xffffffff))
def read(a): return struct.unpack('<I', u.mem_read(a, 4))[0]
def hook(uc, pc, size, data):
    a, b, c = [uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2)]
    if pc == 0xF7650:
        copies.append((a, b, c)); uc.mem_write(a, bytes(uc.mem_read(b, c)))
        uc.reg_write(UC_MIPS_REG_V0, a)
    elif pc == 0xF68AC:
        sent.append(bytes(uc.mem_read(a, b)))
        uc.reg_write(UC_MIPS_REG_V0, send_result)
    elif pc == 0xF69F8:
        assert a == 0x10C6D0
        # Explicit stale bytes following a short controlled read, not transport proof.
        uc.mem_write(a, received + b'\xA5' * (64 - len(received)))
        uc.reg_write(UC_MIPS_REG_V0, receive_length)
    elif pc in (0x4827C, 0xCE07C):
        outer_calls.append((pc, read(0x10CF88), bytes(uc.mem_read(0x10CCE0, 24))))
        uc.reg_write(UC_MIPS_REG_V0, fifo_busy if pc == 0xCE07C else 0)
    elif pc == 0x49744:
        local_dispatches.append((a, b))
        uc.reg_write(UC_MIPS_REG_V0, 0)
    elif not any(lo <= pc < hi for lo, hi in (
        (0x483C4, 0x48510), (0x2F7B8, 0x2F8B0), (0xEF910, 0xEFBCC), (0xEFBCC, 0xEFBD4),
        (0x49B6C, 0x49BB0), (0x4D1EC, 0x4D240), (0xF0328, 0xF03C4), (0xF0458, 0xF0468))):
        raise AssertionError(f'Unexpected original branch {pc:#x}')
    else: return
    uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
u.hook_add(UC_HOOK_CODE, hook)

def call(entry):
    u.reg_write(UC_MIPS_REG_RA, STOP); u.reg_write(UC_MIPS_REG_SP, 0x208000)
    u.emu_start(entry, STOP, count=3000)
    assert u.reg_read(UC_MIPS_REG_PC) == STOP and u.reg_read(UC_MIPS_REG_SP) == 0x208000
    return u.reg_read(UC_MIPS_REG_V0)

# Natural state2 -> actual envelope -> actual read/dispatch -> native frame restore.
for depth in (1, 2, 4):
    for initial_counter in (0, 7, 15):
        sent.clear(); copies.clear()
        initial = bytes(range(120)); u.mem_write(0x10CCE0, initial)
        current = 0x10CCE0 + 24 * (depth - 1)
        start = current - 24 if depth > 1 else current
        payload_length = 48 if depth > 1 else 24
        payload = bytes(u.mem_read(start, payload_length))
        word(0x10CE64, depth - 1); word(0x10CE60, depth)
        u.mem_write(0x10C9DF, b'\x02')
        # Low noncounter bits stay intact and do not set the consumer block bit.
        flags = 0x2468 | initial_counter << 15
        word(0x10C9D0, flags)
        send_result = 1
        assert call(0x2F7B8) == 1 and sent == [struct.pack('<H', 0x19) + payload]
        assert read(0x10C9D0) == ((flags & ~0x78000) | (((initial_counter + 1) & 15) << 15))
        u.mem_write(0x10CCE0, b'\xB6' * 120)
        word(0x10CF88, 0x7E); word(0x10CF84, 6)
        received = sent[0]; receive_length = len(received)
        copies.clear()
        assert call(0xEFB1C) == 1
        assert read(0x10CF88) == 0 and read(0x10CF84) == 6
        assert read(0x10C9D0) == flags  # four-bit accounting roundtrip incl wrap
        assert copies == [(start, 0x10C6D2, payload_length)]
        result = bytearray(b'\xB6' * 120)
        result[start - 0x10CCE0:start - 0x10CCE0 + payload_length] = payload
        assert bytes(u.mem_read(0x10CCE0, 120)) == result

# The producer returns1 even if the controlled submission endpoint returns0.
send_result = 0; sent.clear()
assert call(0x2F7B8) == 1 and len(sent) == 1
send_result = 1

# Native consumer's sole size guard is TOTAL receive length>=24, then count picks
# 24/48 copy. Controlled mismatches demonstrate preconditions, not valid packets.
for depth in (1, 2):
    for length in (2, 23, 24, 25, 26, 49, 50):
        received = struct.pack('<H', 0x19) + bytes(range(max(0, length - 2)))
        receive_length = length
        word(0x10CE60, depth); word(0x10C9D0, 0)
        word(0x10CF88, 0x80); u.mem_write(0x10CCE0, b'\xB6' * 72); copies.clear()
        assert call(0xEFB1C) == 1 and read(0x10CF88) == 0
        if length < 24:
            assert not copies and bytes(u.mem_read(0x10CCE0, 72)) == b'\xB6' * 72
        else:
            amount = 48 if depth >= 2 else 24
            start = 0x10CCE0 + 24 * (depth - (2 if depth >= 2 else 1))
            assert copies == [(start, 0x10C6D2, amount)]
            assert bytes(u.mem_read(start, amount)) == (received[2:] + b'\xA5' * 48)[:amount]

# Command0 is a different no-op case: no frame restore or phase clear.
received = b'\0\0'; receive_length = 2; copies.clear()
word(0x10C9D0, 0); word(0x10CF88, 0x7E)
assert call(0xEFB1C) == 1 and read(0x10CF88) == 0x7E and not copies
# Native block bit avoids readback and the command handler entirely.
word(0x10C9D0, 1); copies.clear()
received = struct.pack('<H', 0x19) + b'\xCC' * 48; receive_length = 50
assert call(0xEFB1C) == 1 and read(0x10CF88) == 0x7E and not copies
print('PASS original command19 producer/envelope/accounting/read-dispatch/restore: 9 depth/counter roundtrips,24/48-byte frames,26/50-byte commands,phase clear not stage advance,submission0 ignored,14 mismatched-length cases,wrong-command/block negatives; backend/memcpy controlled,no game or native transport proof')

# A rejection can advance the deferred frame with no record copy. A short
# completion can reach memcpy because the native minimum is only 24 bytes.
for depth in (1, 2):
    for payload in ('absent', 'short', 'complete'):
        current = 0x10CCE0 + 24 * (depth - 1)
        frame_size = 24 * depth
        frame = bytearray(frame_size)
        frame[-22] = 1
        size = {'absent': 0, 'short': frame_size - 2, 'complete': frame_size}[payload]
        received = struct.pack('<H', 0x19) + frame[:size]
        receive_length = len(received)
        word(0x10C9D0, 0)
        word(0x10CE60, depth)
        word(0x10CF84, 6)
        word(0x10CF88, 0x80)
        word(0x111C7C, 1)
        word(0x10C084, 0)
        u.mem_write(0x10CCE0, bytes(frame))
        copies.clear()
        assert call(0xEFB1C) == 1
        assert read(0x10CF88) == 0
        if payload == 'absent':
            assert not copies
        else:
            assert copies == [(0x10CCE0, 0x10C6D2, frame_size)]
            tail = b'\xA5\xA5' if payload == 'short' else b'\0\0'
            assert bytes(u.mem_read(current + 22, 2)) == tail

        local_dispatches.clear()
        u.reg_write(UC_MIPS_REG_A0, current)
        u.reg_write(UC_MIPS_REG_S5, current)
        u.emu_start(0x4D1EC, 0x4DE24, count=1000)
        assert u.reg_read(UC_MIPS_REG_PC) == 0x4DE24
        assert read(0x10CF84) == 7 and not local_dispatches
print('PASS 5G10.424: six deferred receiver rejection and frame-length contrasts')

# Same restored source under a local or deferred receiver route. Stage 6
# advances in both cases, but only the local route enters the hook callsite.
for depth in (1, 2):
    for side in (0, 1):
        for deferred in (False, True):
            current = 0x10CCE0 + 24 * (depth - 1)
            previous = current - 24 if depth > 1 else 0
            frame = bytearray(48 if depth > 1 else 24)
            frame[-22] = side
            received = struct.pack('<H', 0x19) + frame
            receive_length = len(received)
            word(0x10C9D0, 0)
            word(0x10CE60, depth)
            word(0x10CF84, 6)
            word(0x10CF88, 0x80)
            word(0x111C7C, 1)
            word(0x10C084, side ^ int(deferred))
            assert call(0xEFB1C) == 1
            assert read(0x10CF84) == 6 and read(0x10CF88) == 0
            local_dispatches.clear()
            for reg, value in ((UC_MIPS_REG_A0, current), (UC_MIPS_REG_S5, current),
                               (UC_MIPS_REG_S1, previous), (UC_MIPS_REG_SP, 0x208000)):
                u.reg_write(reg, value)
            u.emu_start(0x4D1EC, 0x4DE24, count=1000)
            assert u.reg_read(UC_MIPS_REG_PC) == 0x4DE24
            assert read(0x10CF84) == 7
            assert local_dispatches == ([] if deferred else [(current, previous)])
print('PASS 5G10.423: eight original completion receiver and stage-six route cases')

# The outer update reads the protocol before running the command pump and
# current frame callback. A busy pump can defer that callback to another tick.
for fifo_busy in (0, 1):
    for with_frame in (False, True):
        frame = b'\x59' * 24
        before = b'\xB6' * 24
        received = struct.pack('<H', 0x19) + (frame if with_frame else b'')
        receive_length = len(received)
        word(0x10AC9C + 4, 0x4827C)
        word(0x111C88, 1)
        word(0x111C7C, 1)
        word(0x10C9D0, 0)
        word(0x10CE60, 1)
        word(0x10CF88, 0x80)
        u.mem_write(0x10CCE0, before)
        outer_calls.clear()
        call(0x483C4)
        expected = [(0xCE07C, 0, frame if with_frame else before)]
        if not fifo_busy:
            expected.append((0x4827C, 0, frame if with_frame else before))
        assert outer_calls == expected
print('PASS 5G10.425: four original outer update ordering and FIFO busy cases')
