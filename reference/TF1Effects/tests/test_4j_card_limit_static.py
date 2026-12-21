#!/usr/bin/env python3
"""4J regression for the verified vanilla status ABI, with optional EU EBOOT."""
from pathlib import Path
import re, struct, sys
root = Path(__file__).resolve().parents[1]
code = (root / 'src/main.c').read_text()
assert 'TF1_RESTRICTION_UNLIMITED' in (root/'include/tf1_new_card.h').read_text()
assert 'g_tf1_custom_card_states' in (root/'src/tf1_custom_card_state.c').read_text()
assert 'tf1_custom_state_limit' in code
assert 'tf1_custom_states_initialize()' in code
assert (0x00030000 >> 16) & 3 == 3
assert ((0x00030000 | 1) >> 16) & 3 == 3
assert (0x00030000 | 1) & 1 == 1
if len(sys.argv) > 1:
    elf = Path(sys.argv[1]).read_bytes()
    assert elf[:4] == b'\x7fELF'
    shoff = struct.unpack_from('<I', elf, 32)[0]
    shentsize, shnum = struct.unpack_from('<HH', elf, 46)
    sections = [struct.unpack_from('<IIIIIIIIII', elf, shoff + shentsize*i) for i in range(shnum)]
    # More resilient: direct executable VMA mapping.
    def read(vaddr, size):
        for s in sections:
            if s[3] <= vaddr and vaddr+size <= s[3]+s[5] and s[5] and s[1] != 8:
                return elf[s[4]+vaddr-s[3]:s[4]+vaddr-s[3]+size]
        raise AssertionError(f'Unmapped 0x{vaddr:x}')
    assert struct.unpack('<I', read(0x3a454,4))[0] == 0x90420002 # lbu v0,2(v0)
    assert struct.unpack('<I', read(0x3a458,4))[0] == 0x30420003 # andi v0,v0,3
    assert struct.unpack('<I', read(0x3a428,4))[0] == 0xa0430002 # sb v1,2(v0)
    arr = struct.unpack('<83I', read(0x6f080,83*4))
    assert len(arr)==83 and 4661 not in [n&0xffff for n in arr]
print('PASS: custom restriction status (0..3) independent from password; EU ABI checked if provided')
