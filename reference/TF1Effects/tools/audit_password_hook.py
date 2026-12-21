#!/usr/bin/env python3
"""Read-only native EU Tag Force 1 audit of the password lookup hook.

No game files are modified or repackaged by this script. It tests the exact
binary version, imported NID, callsite and prologue assumed by the PSP hook.
"""
import argparse
import hashlib
import struct
from pathlib import Path

EXPECTED_EBOOT_SHA = '3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5'
SITE = 0x475E8
LIBPASSWORD_CALL = 0x27C4
LIBPASSWORD_STUB_BASE = 0x38D0
LIBPASSWORD_TARGET_STUB = 0x5908
EXPECTED_NID = 0x184577B1


def word(blob, offset):
    return struct.unpack_from('<I', blob, offset)[0]


def verify(eboot, password_prx):
    assert hashlib.sha256(eboot).hexdigest() == EXPECTED_EBOOT_SHA, 'EBOOT version/hash mismatch'
    # In this verified, decrypted ELF both module .text sections are at file +0x60.
    assert word(eboot, SITE+0x60) == 0x27BDFFF0
    assert word(eboot, SITE+0x64) == 0xAFBF000C
    assert word(eboot, 0x475B4+0x60) == 0x27BDFFF0, 'CARD_Pass accessor changed'
    call = word(password_prx, LIBPASSWORD_CALL+0x60)
    assert call == (0x0C000000 | LIBPASSWORD_TARGET_STUB//4), f'callsite changed: {call:08x}'
    assert (LIBPASSWORD_TARGET_STUB-LIBPASSWORD_STUB_BASE) % 8 == 0
    idx = (LIBPASSWORD_TARGET_STUB-LIBPASSWORD_STUB_BASE)//8
    imported_nid = word(password_prx, 0x60D4 + idx*4)
    assert imported_nid == EXPECTED_NID, f'libpassword import changed: {imported_nid:08x}'
    # EBOOT libehsys exports 1246 funcs and 2 variables in resident tables.
    resident_vma = 0x696A0
    n_funcs = 0x4DE
    n_vars = 2
    nids = [word(eboot, resident_vma+0x60+4*i) for i in range(n_funcs)]
    addresses = [word(eboot, resident_vma+0x60+4*(n_funcs+n_vars+i)) for i in range(n_funcs)]
    assert dict(zip(nids, addresses)).get(imported_nid) == SITE, 'EBOOT export target mismatch'
    # Password UI computes decimal number from 8 digit bytes (base 0x7687).
    assert word(password_prx, 0x270C+0x60) == 0x00022040, 'decimal folding changed'
    print(f'PASS: libpassword:0x{LIBPASSWORD_CALL:X} -> stub 0x{LIBPASSWORD_TARGET_STUB:X}'
          f' NID=0x{imported_nid:08X} -> EBOOT:0x{SITE:X}')
    print('PASS: eight decimal digits, vanilla CARD_Pass getter 0x475B4, entry prologue')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--eboot', type=Path, required=True)
    p.add_argument('--password-prx', type=Path, required=True)
    args = p.parse_args()
    verify(args.eboot.read_bytes(), args.password_prx.read_bytes())


if __name__ == '__main__':
    main()
