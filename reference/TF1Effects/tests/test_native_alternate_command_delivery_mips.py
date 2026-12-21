#!/usr/bin/env python3
"""Original alternate action delivery and outgoing packet framing; controlled I/O."""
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
busy = 0
global_busy = 0
packet_observations = []
transport_packets = []
def hook(uc, pc, size, data):
    if pc == 0xF68AC:
        address, length = (uc.reg_read(r) for r in (UC_MIPS_REG_A0,UC_MIPS_REG_A1))
        assert length in (8,10)
        transport_packets.append(bytes(uc.mem_read(address,length)))
        uc.reg_write(UC_MIPS_REG_V0,0xA5A5)
        uc.reg_write(UC_MIPS_REG_PC,uc.reg_read(UC_MIPS_REG_RA));return
    if pc in (0xF7650, 0xF7468):
        args = tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))
        if pc == 0xF7650:
            assert args[2] in (6,8)
            uc.mem_write(args[0], bytes(uc.mem_read(args[1], args[2])))
        else:
            packet_observations.append(bytes(uc.mem_read(args[0], 8)))
        uc.reg_write(UC_MIPS_REG_V0, args[0])
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA)); return
    if pc == 0x478B8:
        calls.append((pc, tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))))
        return
    if pc in (0xF7588, 0xF75D0):
        args = tuple(uc.reg_read(r) for r in (UC_MIPS_REG_A0, UC_MIPS_REG_A1, UC_MIPS_REG_A2, UC_MIPS_REG_A3))
        calls.append((pc, args))
        value = (global_busy if args[0] == 0 else busy) if pc == 0xF75D0 else 0
        uc.reg_write(UC_MIPS_REG_V0, value)
        uc.reg_write(UC_MIPS_REG_PC, uc.reg_read(UC_MIPS_REG_RA))
    elif not (0xD5568 <= pc < 0xD5670 or 0xDF794 <= pc < 0xDF81C or 0xDE650 <= pc < 0xDE664 or 0x47884 <= pc < 0x478E8 or 0xCD700 <= pc < 0xCD7D8 or 0xCD870 <= pc < 0xCD8C4
              or 0xCD8C4 <= pc < 0xCDF90 or 0xCDF90 <= pc < 0xCE2D4 or 0xEF8DC <= pc < 0xEFB1C):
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
    u.reg_write(UC_MIPS_REG_S0,0x1234);u.reg_write(UC_MIPS_REG_S1,0x5678);u.reg_write(UC_MIPS_REG_S2,0x9ABC)
    calls.clear();u.emu_start(pc,STOP,count=30000)
    assert u.reg_read(UC_MIPS_REG_PC)==STOP and u.reg_read(UC_MIPS_REG_SP)==STACK
    assert u.reg_read(UC_MIPS_REG_S0)==0x1234 and u.reg_read(UC_MIPS_REG_S1)==0x5678 and u.reg_read(UC_MIPS_REG_S2)==0x9ABC
    return u.reg_read(UC_MIPS_REG_V0)
def reset(n):
    setup(0,n,0)
    put(0x10E4FC+0xFAC,n)
    for addr in (0x10D8C8,0x10D8CC,0x10D8D0,0x10D8D4,0x111CF4,0x111C7C,0x10C088):put(addr,0)
    put(0x10C9D0,0);packet_observations.clear();transport_packets.clear()
    u.mem_write(0x10C9DC,b'\0')
def enqueue(p,seed):entry(0xCD700,(0x54|(p<<15),seed&0xFFFF,seed>>16,0))
def expected(p,n,seed):
    result=descriptors(p);state=seed
    for i in range(n-1,-1,-1):
        state=(state*0x343FD+0x269EC3)&0xFFFFFFFF
        j=((i+1)*((state>>16)&0x7FFF))>>15
        result[i],result[j]=result[j],result[i]
    return result,state

def byte(a): return u.mem_read(a,1)[0]
def receive(p,seed):
    entry(0xCD870,(0x54|(p<<15),seed&0xFFFF,seed>>16,0))
    assert packet_observations[-1]==struct.pack('<4H',0x54|(p<<15),seed&0xFFFF,seed>>16,0)
    assert byte(0x10C9D0)&4 and byte(0x10C9DC)==0
scenarios=0
for p in (0,1):
    for n in (0,1,2,40,80):
        reset(n);put(0x111C7C,1);put(0x111CF4,0x99)
        # Pending local command must survive alternate delivery untouched.
        enqueue(1-p,0x11223344);queued=bytes(u.mem_read(0x10D0C8,8))
        seed=0xFEDCBA98;receive(p,seed)
        global_busy=1;assert entry(0xCE07C)==1
        assert byte(0x10C9DC)==0 and word(0x10D8C8)==1
        global_busy=0;assert entry(0xCE07C)==1
        assert word(0x111CF4)==0x99 and word(0x10D8C8)==1
        if n>=2:
            assert byte(0x10C9DC)==1 and word(0x10D8D0)==1
            busy=1
            for _ in range(3):
                entry(0xCE07C)
                assert not transport_packets and byte(0x10C9DC)==1
                assert deck(p)==descriptors(p)
            busy=0;assert entry(0xCE07C)==1
            want,state=expected(p,n,seed)
            assert deck(p)==want and word(0x111C58)==state
        else:assert deck(p)==descriptors(p)
        assert transport_packets==[struct.pack('<4H',8,0,0,0)]
        assert byte(0x10C9DC)==2 and not byte(0x10C9D0)&4
        assert word(0x111CF4)==0x99
        assert word(0x10D8C8)==1 and bytes(u.mem_read(0x10D0C8,8))==queued
        assert ((word(0x10C9D0)>>15)&15)==1 # header8 accounting via originalEF910
        final=deck(p)
        for _ in range(3):
            assert entry(0xCE07C)==0 and deck(p)==final
            assert not any(pc==0x478B8 or pc==0xF7588 for pc,_ in calls)
        assert len(transport_packets)==1
        scenarios+=1
# Outgoing local FIFO delivery uses header7+full8-byte action packet, then
# waits for external bit3 handshake; transport endpoint return is not receipt.
for p in (0,1):
    for n in (0,2,40):
        reset(n);put(0x111C7C,1)
        seed=0x12345678;enqueue(p,seed)
        assert entry(0xCE07C)==1
        assert transport_packets==[struct.pack('<5H',7,0x54|(p<<15),0x5678,0x1234,0)]
        assert word(0x10D8C8)==0 and not byte(0x10C9D0)&8
        if n>=2:
            assert word(0x111CF4)==1
            assert entry(0xCE07C)==1
            assert deck(p)==expected(p,n,seed)[0]
        assert word(0x111CF4)==2
        final=deck(p)
        for _ in range(3):
            assert entry(0xCE07C)==1 and word(0x111CF4)==2 and deck(p)==final
        u.mem_write(0x10C9D0,bytes([byte(0x10C9D0)|8]))
        assert entry(0xCE07C)==0 and word(0x111CF4)==0
        assert deck(p)==final and len(transport_packets)==1
        assert ((word(0x10C9D0)>>15)&15)==1
# Alternate mailbox is one slot, not FIFO. A second delivery before consumption
# overwrites packet and resets stage; prove physical routing follows final packet.
reset(40);put(0x111C7C,1);put(0x111CF4,0x99)
receive(0,0x12345678);receive(1,0xFEDCBA98)
entry(0xCE07C);entry(0xCE07C)
assert deck(0)==descriptors(0) and deck(1)==expected(1,40,0xFEDCBA98)[0]
assert len(transport_packets)==1
# Receive entry stores all four parameters as halfwords and preserves unrelated
# status bits; stage0 and bit2 are its only local scheduling changes here.
reset(2);put(0x10C9D0,0x123450A1);u.mem_write(0x10C9DC,b'\x02')
entry(0xCD870,(0xFFFF8054,0xAAAABBBB,0xCCCCDDDD,0xEEEEFFFF))
assert bytes(u.mem_read(0x10C9D4,8))==struct.pack('<4H',0x8054,0xBBBB,0xDDDD,0xFFFF)
assert word(0x10C9D0)==(0x123450A1|4) and byte(0x10C9DC)==0
# Original EF910 tracks selected packet types in a wrapping four-bit field.
counter_cases=0
for kind in (7,8,1):
    for initial in range(16):
        for increment in (0,1):
            status=(0xA5A000AD & ~(15<<15)) | (initial<<15)
            put(0x10C9D0,status)
            entry(0xEF910,(kind,increment))
            wanted=(initial+(1 if increment else -1))&15 if kind in (7,8) else initial
            assert word(0x10C9D0)==((status&~(15<<15))|(wanted<<15))
            counter_cases+=1
assert counter_cases==96
print(f'PASS alternate action mailbox: {scenarios} received shuffle cases,6 outgoing header7/ack-wait cases,header8 framing/counter,no replay,local FIFO preserved,mailbox overwrite/truncation,96 four-bit counter cases; original dispatch/RNG/swap/framing,UI/copy/F68AC controlled,no network/game proof')
