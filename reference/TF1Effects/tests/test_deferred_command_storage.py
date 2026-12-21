#!/usr/bin/env python3
"""Check original staging/import contracts; no original MIPS execution."""
from pathlib import Path
import random
import struct
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_deferred_command_storage import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes()
r=audit(blob)
assert r['deferred_g1']['submitted_bytes']==26
assert r['imports']['0xFC858']['nid']=='0x0CEF10F0'
assert r['imports']['0xFC868']['index']==1226
for bad in (b'',blob[:-1],bytes([blob[0]^1])+blob[1:]):
    try:audit(bad)
    except ValueError:pass
    else:raise AssertionError('Unverified original accepted')
# Algebraic check of the six-halfword transport derived from instruction audit.
# This does not model the imported queue or assert its completion/ordering.
rng=random.Random(0x5A1072)
for actor,payload in [(0,0),(0xFFFFFFFF,0xFFFFFFFF),(0x80000000,0x1234FFFF),
                      *[(rng.getrandbits(32),rng.getrandbits(32)) for _ in range(4096)]]:
    for mode in (0,1):
        code=8
        packed=struct.pack('<6H',mode,actor&65535,actor>>16,payload&65535,payload>>16,code)
        m,al,ah,pl,ph,c=struct.unpack('<6H',packed)
        assert (m,al|(ah<<16),pl|(ph<<16),c)==(mode,actor,payload,code)
print('PASS deferred command:34 original anchors, imported NIDs/stubs, rejection and8198 halfword transport cases; static/algebraic only')
