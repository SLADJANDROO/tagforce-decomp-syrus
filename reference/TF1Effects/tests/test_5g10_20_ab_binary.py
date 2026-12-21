#!/usr/bin/env python3
"""5G10.20: fail-closed validation for the native A/B predicate entrypoints."""
from pathlib import Path
import argparse
import hashlib
import re
import struct

p = argparse.ArgumentParser(description=__doc__)
p.add_argument('--original', type=Path, help='Original EU libduel_eng.prx (optional for source-only test)')
a=p.parse_args()
root=Path(__file__).resolve().parents[1]
c=(root/'src/tf1_fusion_trigger_probe.c').read_text()
asm=(root/'src/tf1_fusion_trigger_probe_bridge.S').read_text()
h=(root/'include/tf1_fusion_trigger_probe.h').read_text()
make=(root/'Makefile.psp').read_text()
assert 'TF1_FTP_AB_VARIANT ? 0' not in c # C macro is #define with fallback
assert 'TF1_FTP_ALT_PREDICATE_OFFSET=0x1FE9Cu' in h
assert 'TF1_FTP_MATCH_OFFSET=0x1FEFCu' in h
assert 'g_tf1_ftp_match_pc=(uint32_t)(base+tf1_ftp_ab_target_offset())' in c
assert 'TF1_FTP_AB_VARIANT=$(FUSION_AB_VARIANT)' in make
assert 'addiu $a0, $zero, 0x19ef' in asm and 'beq   $v0, $a0, 1f' in asm
assert 'g_tf1_ftp_fallthrough_pc' in asm and 'g_tf1_ftp_match_pc' in asm
print('PASS AB source routing: native Electrum preserved, custom-only target selected')
if a.original:
    data=a.original.read_bytes()
    want='6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91'
    assert hashlib.sha256(data).hexdigest() == want, 'Not the original EU PRX'
    def u32(off): return struct.unpack_from('<I',data,0x60+off)[0]
    assert [u32(x) for x in (0x1FD74,0x1FD78,0x1FD7C)] == [0x240419ef,0x10440060,0]
    # B uses the native positive path, which sets v1=1 then jumps to common gate +1ff1c
    assert [u32(x) for x in (0x1FE9C,0x1FEA0,0x1FEA4)] == [0x24030001,0x1000001e,0]
    # A uses the original bit gate
    assert [u32(x) for x in (0x1FEFC,0x1FF00,0x1FF04)] == [0x3c020011,0x9442d0a8,0x30420001]
    # Conditional rejection at common gate; no skip of shared native checks
    assert u32(0x1FF1C)==0x10600062
    print('PASS native EU original verified (SHA256, branch, A/B predicates, shared gate)')
else:
    print('NOTE original EU PRX not provided: native instruction checks skipped')
