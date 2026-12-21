#!/usr/bin/env python3
"""Fail closed if the original EU binary no longer matches the probe site."""
from pathlib import Path
import struct, sys, hashlib
if len(sys.argv)!=2:
    sys.exit('usage: python3 tests/test_tf1_fusion_trigger_probe_binary.py /path/to/libduel_eng.prx')
path=Path(sys.argv[1]); data=path.read_bytes()
expected='6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91'
assert hashlib.sha256(data).hexdigest()==expected, 'Wrong EU PRX'
assert data[0x60+0x1fd74:0x60+0x1fd80] == struct.pack('<III',0x240419ef,0x10440060,0), 'original Electrum branch mismatch'
# Decode original branch destination for the no-op group1 candidate.
word, = struct.unpack_from('<I',data,0x60+0x1fd78)
offset=((word & 0xffff) ^ 0x8000)-0x8000
assert 0x1fd78+4+(offset<<2)==0x1fefc
# Check the test path re-enters untouched native code at 0x1FEFC.
assert data[0x60+0x1fefc:0x60+0x1ff04] == struct.pack('<II',0x3c020011,0x9442d0a8)
print('PASS 5G10.4 native branch verified: Electro 6639 / fallback / original summon bit check')
