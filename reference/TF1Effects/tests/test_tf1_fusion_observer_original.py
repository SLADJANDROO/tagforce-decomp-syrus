#!/usr/bin/env python3
"""Check 5G10.3 observed *direct JAL* xrefs against original TF1 EU module.
Usage: python3 tests/test_tf1_fusion_observer_original.py /path/to/gmodule/libduel_eng.prx
The source bundle does not include the original copyrighted PRX.
"""
import hashlib
import pathlib
import re
import struct
import sys

p=pathlib.Path(sys.argv[1]); data=p.read_bytes()
EXPECTED='6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91'
assert hashlib.sha256(data).hexdigest()==EXPECTED,'Unsupported original PRX / version'
ROOT=pathlib.Path(__file__).resolve().parents[1]
source=(ROOT/'src/tf1_fusion_observer.c').read_text()
embedded=[(int(a,16),int(b,16),int(c,16),int(d))
    for a,b,c,d in re.findall(
    r'\{0x([A-F0-9]{8})u,0x([A-F0-9]{8})u,0x([A-F0-9]{8})u,([1-5])u\}', source)]
targets={0x21BE4:1,0x219D8:2,0x49E40:3,0x49BB0:4,0x4DE54:5}
observed=[]
for off in range(0,0xFE1B4-8,4):
    instruction,delay=struct.unpack_from('<II',data,0x60+off)
    if instruction>>26!=3: continue
    callee=(instruction&0x03FFFFFF)<<2
    if callee in targets: observed.append((off,callee,delay,targets[callee]))
assert embedded==observed, 'Static table diverges from original PRX callsite scan'
assert len(observed)==259
counts=[sum(stage==j for *_,stage in observed) for j in range(1,6)]
assert counts==[72,31,146,9,1]
print('PASS original EU PRX SHA-256: 259 JAL callsites, exact 32-bit delays, group counts',counts)
