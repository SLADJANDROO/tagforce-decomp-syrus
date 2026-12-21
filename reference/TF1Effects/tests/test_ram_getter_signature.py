#!/usr/bin/env python3
"""Pin the 4L RAM index getter signature to the verified EU EBOOT."""
from pathlib import Path
import hashlib
import struct
import sys

path = Path(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] else None
if path is None:
    print('RAM getter signature: SKIP (supply EBOOT_ORIGINAL=/path/to/verified.elf)')
    raise SystemExit(0)
data = path.read_bytes()
expected = '3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5'
assert hashlib.sha256(data).hexdigest() == expected, 'wrong original EBOOT hash'
# In the verified ELF, .text file offset is 0x60, VMA 0.
words = struct.unpack_from('<4I', data, 0x60 + 0x4E2E0)
assert words == (0x8C8200C8, 0x00441021, 0x03E00008, 0x244200AC), words
print('RAM getter signature: PASS (unaltered EU EBOOT)')
