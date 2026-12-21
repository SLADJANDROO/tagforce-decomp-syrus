#!/usr/bin/env python3
"""Read-only validation of the EU EBOOT and donor entries used by image probe.

No game archive is modified. This is a static check, not a PPSSPP result.
"""
import argparse
import hashlib
import struct
from pathlib import Path

EU_EBOOT_SHA256 = '3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5'
SITE_OFFSETS = (0x4DB7C, 0x4DD24)
PROLOGUE = (0x27BDFFE0, 0xAFBF001C)
ELF_FILE_BIAS = 0x60
TARGET = 4348
DONOR = 4349

def audit_eboot(path):
    data = Path(path).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EU_EBOOT_SHA256:
        raise ValueError(f'EBOOT hash mismatch: {digest} (expected EU original)')
    for site in SITE_OFFSETS:
        if site + ELF_FILE_BIAS + 8 > len(data):
            raise ValueError(f'EBOOT truncated at {site:#x}')
        words = struct.unpack_from('<II', data, site + ELF_FILE_BIAS)
        if words != PROLOGUE:
            raise ValueError(f'EBOOT instruction mismatch at {site:#x}: {words}')
        print(f'EBOOT entry {site:#08x}: verified original prologue')
    print(f'EU EBOOT SHA-256: {digest}')

def audit_cip(path):
    data = Path(path).read_bytes()
    if len(data) < 0x40 or data[:4] not in (b'CIP\x1a', b'CPM\x1a'):
        raise ValueError(f'invalid CIP/CPM archive: {path}')
    min_id, max_id, index_base = struct.unpack_from('<III', data, 0x14)
    if not (min_id <= TARGET <= max_id and min_id <= DONOR <= max_id):
        raise ValueError('vanilla target/donor out of this CIP index range')
    for id_ in (TARGET, DONOR):
        offset = index_base + (id_ - min_id) * 8
        if offset + 8 > len(data):
            raise ValueError('CIP index out of bounds')
        words = struct.unpack_from('<II', data, offset)
        if not any(words):
            raise ValueError(f'card {id_} has no image entry in {path}')
        print(f'{Path(path).name}: card {id_} index {offset:#x} entry=({words[0]:#x},{words[1]:#x})')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--eboot', required=True)
    p.add_argument('--cardh')
    p.add_argument('--cardm')
    a = p.parse_args()
    audit_eboot(a.eboot)
    if a.cardh: audit_cip(a.cardh)
    if a.cardm: audit_cip(a.cardm)
    print('PASS: original EU image hook sites and available artwork')
