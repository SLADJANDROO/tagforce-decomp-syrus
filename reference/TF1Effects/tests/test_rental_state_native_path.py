#!/usr/bin/env python3
"""Verified EU TF1 native password->rental unlock path; no original binaries shipped."""
from pathlib import Path
import os, struct

ROOT = Path(__file__).resolve().parents[1]
BRIDGE = (ROOT/'src/tf1_ownership_guard_bridge.S').read_text()
MAIN = (ROOT/'src/main.c').read_text()
assert 'g_tf1_custom_card_states' in BRIDGE
assert 'tf1_custom_states_initialize()' in MAIN
assert 's_tf1_db_state != 1' in MAIN
assert 'tf1_log_custom_card_states();' in MAIN
assert 'move $v0, $zero' not in BRIDGE

class Elf:
    def __init__(self, path):
        data = Path(path).read_bytes()
        assert data[:4] == b'\x7fELF' and data[4] == 1 and data[5] == 1
        self.data = data
        shoff = struct.unpack_from('<I', data, 32)[0]
        entsize, n, names_i = struct.unpack_from('<HHH', data, 46)
        sh = [struct.unpack_from('<IIIIIIIIII', data, shoff+i*entsize) for i in range(n)]
        names_off, names_size = sh[names_i][4:6]
        names = data[names_off:names_off+names_size]
        self.sec = {}
        for s in sh:
            start = s[0]
            name = names[start:names.find(b'\x00', start)].decode()
            self.sec[name] = s
    def get(self, addr, size):
        for sec in self.sec.values():
            if sec[3] <= addr and addr+size <= sec[3]+sec[5] and sec[1] == 1:
                pos=sec[4]+addr-sec[3]
                return self.data[pos:pos+size]
        raise ValueError(f'unmapped ELF memory address {addr:x}')
    def u32(self, addr): return struct.unpack('<I', self.get(addr,4))[0]
    def name(self, addr):
        try:
            return b''.join(self.get(addr+i,1) for i in range(64)).split(b'\x00')[0].decode()
        except: return '?'
    def imports(self):
        s = self.sec['.lib.stub']; offset = s[3]; end = offset+s[5]
        while offset < end:
            lib, _, meta, nids, stubs = struct.unpack('<IIIII', self.get(offset,20))
            size=meta&255; nfunc=(meta>>16)&65535
            if not size: break
            yield self.name(lib), nids, stubs, nfunc
            offset += size*4
    def exports(self):
        s = self.sec['.lib.ent']; offset=s[3];end=offset+s[5]
        while offset < end:
            lib, _, meta, addresses = struct.unpack('<IIII', self.get(offset,16))
            size = meta&255; nvar=(meta>>8)&255; nfunc=(meta>>16)&65535
            if not size:break
            yield self.name(lib), addresses, nvar, nfunc
            offset += size*4

def find_import(elf, site):
    for lib, nids, stubs, nfunc in elf.imports():
        if stubs <= site < stubs + nfunc*8 and (site-stubs)%8 == 0:
            return lib, elf.u32(nids+(site-stubs)//2)
    raise AssertionError(f'unresolved stub {site:x}')

def find_export(elf, lib, nid):
    for name, addr, nvar, nfunc in elf.exports():
        if name!=lib: continue
        for j in range(nfunc):
            if elf.u32(addr+4*j)==nid:
                return elf.u32(addr+4*(nfunc+nvar+j))
    raise AssertionError(f'export missing {lib} {nid:x}')

def jal(target): return 0x0c000000 | ((target>>2)&0x03ffffff)

base = Path(os.environ.get('TF1_NATIVE_BIN_DIR', '/nonexistent'))
eboot_path = os.environ.get('TF1_ORIGINAL_EBOOT', str(base/'TF1_EBOOT_ORIGINAL_VERIFIED.elf'))
password_path = str(base/'libpassword.prx'); select_path = str(base/'libselect_card.prx')
if Path(eboot_path).is_file() and Path(password_path).is_file() and Path(select_path).is_file():
    eboot = Elf(eboot_path); password = Elf(password_path); select = Elf(select_path)
    # Password is verified at +0x27c4, then after the success animation the
    # game sets the bit0 "unlocked by password" flag via EBOOT +0x3a1f8.
    assert password.u32(0x2bb4)==jal(0x51a0)
    assert find_import(password, 0x51a0)==('libehsys',0xACE47DFD)
    assert find_export(eboot,'libehsys',0xACE47DFD)==0x3a1f8
    # The native rentable-card list enumerates every Card ID and reads bit 0.
    assert select.u32(0x5fec)==jal(0x147fc)
    assert find_import(select,0x147fc)==('libehsys',0x50DC296B)
    assert find_export(eboot,'libehsys',0x50DC296B)==0x3a234
    # Both routines use EBOOT +0x39e3c as the 4-byte state record resolver.
    assert eboot.u32(0x3a200)==jal(0x39e3c)
    assert eboot.u32(0x3a23c)==jal(0x39e3c)
    assert eboot.u32(0x3a224)==0xA0430000  # sb $v1, 0($v0)
    assert eboot.u32(0x3a24c)==0x90420000  # lbu $v0, 0($v0)
    assert eboot.u32(0x3a250)==0x30420001  # andi $v0, 1
    print('original EU password unlock -> rental-list bit0 route: OK')
else:
    print('rental integration source contract: OK (set TF1_NATIVE_BIN_DIR / TF1_ORIGINAL_EBOOT to verify binary addresses)')
