#!/usr/bin/env python3
"""Independently verify import stub index + NID manifest against EU PRX disk image."""
from pathlib import Path
import re,struct,sys
if len(sys.argv)!=2: raise SystemExit('usage: python3 tests/test_archetypes_prx_5d2.py /path/libduel_eng.prx')
p=Path(sys.argv[1]).read_bytes()
s=Path('src/tf1_archetypes.c').read_text().split('static const Tf1NativeArchetype s_native[25] = {',1)[1].split('};',1)[0]
rows=re.findall(r'\{(\d+),"[^"]+",(0x[\da-f]+),(0x[\da-f]+),(0x[\da-f]+)\}',s)
assert len(rows)==25
for id_,eboot,nid,stub in rows:
    stub=int(stub,16); nidx=(stub-0xFA218)//8
    assert 0<=nidx<0x4DE and (stub-0xFA218)%8==0
    found=struct.unpack_from('<I',p,0xFCE1C+4*nidx+0x60)[0]
    assert found==int(nid,16),(id_,hex(found),nid)
    assert struct.unpack_from('<II',p,stub+0x60)==(0x03e00008,0)
print('5D2 EU PRX: all 25 NID / 25 stub offsets / unresolved disk stubs PASS')
