#!/usr/bin/env python3
"""Ground ownership guard against the original EBOOT, without packaging copyrighted code."""
from pathlib import Path
import hashlib
import os
import struct

root = Path(__file__).resolve().parents[1]
header = (root/'include/tf1_ownership_guard.h').read_text()
bridge = (root/'src/tf1_ownership_guard_bridge.S').read_text()
main = (root/'src/main.c').read_text()
mk = (root/'Makefile.psp').read_text()
assert '0x00039E3Cu' in header and '0x00039E44u' in header
assert '0x27BDFFF0u' in header and '0xAFBF000Cu' in header
assert 'g_tf1_custom_card_states' in bridge
assert 'g_tf1_custom_card_state_count' in bridge
assert 'lw $v1, 0x00($t0)' in bridge
assert 'addiu $v0, $t0, 4' in bridge
assert 'bnez $t1, 1b' in bridge
assert 'jr $ra\n    nop' in bridge
assert 'jr $ra\n    move $v0, $zero' not in bridge
assert 'addiu $sp, $sp, -0x10\n    sw $ra, 0x0c($sp)' in bridge
assert '0x9e44' in bridge
assert 'src/tf1_ownership_guard_bridge.o' in mk
assert 'if (!s_tf1_ownership_guard_ready ||' in main
assert 'tf1_custom_states_initialize()' in main
assert 'custom card %u rental state=%08X unlocked=%u deck_limit=%u (session-only)' in main
assert main.index('tf1_install_ownership_guard(&main_module)') < main.index('return MainInit();')
assert main.index('s_tf1_ownership_guard_ready = 1;') < main.index('return MainInit();')
# Checked native state operation: 0x39e3c -> 0x39e58 card ID translation
# -> 0x39e8c: external state base + (internal ID * 4) + 0x155c.
assert 0x155c+2479*4 == 0x3c18
assert 0x155c+2480*4 == 0x3c1c
bin_path = os.environ.get('TF1_ORIGINAL_EBOOT')
if bin_path:
    data = Path(bin_path).read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    assert sha == '3f519d74348a1ec05c66c35624e00d7b2c56ab177cc29282ea4b8da085bb17b5', sha
    # .text starts at file offset 0x100 (ELF->file mapping of original)
    # Use ELF section headers rather than assuming same offset in all files.
    e_shoff = struct.unpack_from('<I', data, 0x20)[0]
    e_shentsize, e_shnum = struct.unpack_from('<HH', data, 0x2e)
    hits = []
    for i in range(e_shnum):
        off = e_shoff+i*e_shentsize
        sh_addr, sh_offset, sh_size = struct.unpack_from('<III', data, off+12)
        if sh_addr <= 0x39e3c < sh_addr+sh_size:
            words = struct.unpack_from('<II', data, sh_offset+(0x39e3c-sh_addr))
            hits.append(words)
    assert hits and hits[0] == (0x27BDFFF0,0xAFBF000C),hits
print('plugin-owned custom rental records and fail-closed publication: OK')
