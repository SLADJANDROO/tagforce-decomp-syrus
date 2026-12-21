#!/usr/bin/env python3
"""Validate original 4O probe target against exact unmodified EU EBOOT."""
import hashlib, struct, sys
from pathlib import Path
src=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(src).hexdigest() == '3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5'
for pc,expected in {
 0x4DE50: 0x8CC60004,
 0x4DE54: 0x02A02021,
 0x4DE58: 0x0C01393F,
 0x4DE5C: 0x02202821,
 0x4DE60: 0x1000001D,
 0x4E4FC: 0x27BDFFF0,
}.items():
 word,=struct.unpack_from('<I',src,0x60+pc)
 assert word==expected,(hex(pc),hex(word),hex(expected))
# Loader applies R_MIPS_26 relocation, so native JAL is not the on-disk JAL.
rel=src[0xEBAAC:0xEBAAC+0x1CD00]
assert any(offset==0x4DE58 and typ==4 for offset,typ in struct.iter_unpack('<II',rel))
print('4O original EU EBOOT callsite + R_MIPS_26 relocation: OK')
