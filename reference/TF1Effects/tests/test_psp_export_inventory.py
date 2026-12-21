#!/usr/bin/env python3
from pathlib import Path
import struct
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/codex'))
from inventory_psp_exports import inventory
files=list((ROOT/'originals/gmodule').glob('*.prx'))
assert len(files)==22
for f in files:
    result=inventory(f.read_bytes())
    assert 'libehsys' not in result['exported_libraries']
for bad in (b'',b'\x7fELF'+b'\0'*48):
    try:inventory(bad)
    except ValueError:pass
    else:raise AssertionError('Bad ELF accepted')
# Generic parser checks are independent from the hash-gated instruction audit.
b=bytearray((ROOT/'originals/gmodule/libduel_eng.prx').read_bytes())
sh=struct.unpack_from('<I',b,32)[0];idx=struct.unpack_from('<H',b,50)[0]
s=struct.unpack_from('<10I',b,sh+idx*40);names=b[s[4]:s[4]+s[5]]
for i in range(struct.unpack_from('<H',b,48)[0]):
    s=struct.unpack_from('<10I',b,sh+40*i)
    if names[s[0]:].split(b'\0')[0]==b'.lib.ent':b[s[4]+8]=0;break
try:inventory(b)
except ValueError:pass
else:raise AssertionError('Zero-length export descriptor accepted')
print('PASS PSP export inventory:22 local modules, no libehsys provider; malformed ELF/descriptors rejected')
