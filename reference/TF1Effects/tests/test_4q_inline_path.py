#!/usr/bin/env python3
"""Check direct in-memory record branch shape in verified EU ULES00600 EBOOT."""
import argparse
import hashlib
import struct
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument('eboot')
a = p.parse_args()
assert a.eboot, 'Set EBOOT_ORIGINAL to the verified EU original ELF'
data=Path(a.eboot).read_bytes()
assert hashlib.sha256(data).hexdigest() == '3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5', 'EBOOT digest mismatch'
# ELF section .text has sh_offset=0x60, sh_addr=0, and no ELF relocation
# applied here. Native JAL relocation is already guarded at runtime.
signatures={
  0x4DC2C: 0x8CA40000,  # request lookup: first word
  0x4DC40: 0x00831024,  # first word & 0x80000000
  0x4DC80: 0x8CA20004,  # inline second word
  0x4DC84: 0x2C410011,  # inline pointer vs state byte codes 0..16
  0x4DC90: 0x1000001D,  # already in-memory -> no async I/O
  0x4DDD8: 0x8CC40000,  # result lookup: first word
  0x4DDF0: 0x00831024,  # sector vs in-memory branch
  0x4DE34: 0x2C610011,  # if second word >= 17, decode immediately
  0x4DE40: 0x52400004,  # optional completion-state pointer
  0x4DE50: 0x8CC60004,  # inline source pointer into $a2
  0x4DE58: 0x0C01393F,  # EBOOT+4E4FC: native image unpacker
  0x4E4FC: 0x27BDFFF0,  # decoder entry
}
for vaddr, expected in signatures.items():
    actual,=struct.unpack_from('<I', data, vaddr+0x60)
    assert actual == expected, f'{vaddr:#x}: {actual:#x} != {expected:#x}'
print(f'4Q original EBOOT in-memory archive pointer path: PASS ({len(signatures)} instructions)')
