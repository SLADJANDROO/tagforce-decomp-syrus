#!/usr/bin/env python3
"""Validate the frozen donor-index assumption against all original EU CIP/CPM archives."""
import argparse
import struct
import zipfile

p = argparse.ArgumentParser()
p.add_argument('archive')
a = p.parse_args()
count = 0
with zipfile.ZipFile(a.archive) as z:
    for name in z.namelist():
        if not (name.startswith('card/cardh_') or name.startswith('card/cardm_')) or not name.endswith('.cip'):
            continue
        with z.open(name) as f:
            header = f.read(0x14a8)
        assert header[:4] in (b'CIP\x1a', b'CPM\x1a'), name
        assert struct.unpack_from('<III', header, 0x10)[0] == 24344, name
        assert struct.unpack_from('<I', header, 0x14)[0] == 4007, name
        assert struct.unpack_from('<I', header, 0x1c)[0] == 48, name
        assert header[0x30:0x38] == bytes.fromhex('685c008000000000'), name
        assert header[0x14a0:0x14a8] == bytes(8), name
        count += 1
assert count == 10, f'expected 10 original language/type archives, got {count}'
print(f'original CIP/CPM headers verified: {count}/10')
