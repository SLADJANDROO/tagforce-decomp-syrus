#!/usr/bin/env python3
"""5G10.66: regression of PSP-relocated native-JAL validation and optional readiness.
Runs original-PRX signature check, full 5G10.65 C/Lua identity suite, and
source contract. Does not replace a real PSPDEV/PPSSPP test.
"""
import argparse, hashlib, struct
from pathlib import Path
from test_5g10_65_identity import ROOT, host
from test_5g10_50_multi import HASH


def validate_original(path):
    blob=Path(path).read_bytes()
    assert hashlib.sha256(blob).hexdigest()==HASH
    on_disk=struct.unpack_from('<I',blob,0x1E45C+0x60)[0]
    delay=struct.unpack_from('<I',blob,0x1E460+0x60)[0]
    assert on_disk==0x0C02E5FD and delay==0x00022F02
    assert (on_disk&0x03ffffff)<<2==0xB97F4
    print('PASS: EU disk JAL 0x0C02E5FD calls +B97F4 and delay slot unchanged')


def validate_contract():
    src=(ROOT/'src/tf1_normal_observe.c').read_text()
    main=(ROOT/'src/main.c').read_text()
    # 5G10.67 uses an audited installer shared across the three callsites.
    assert 'uint32_t tf1_onp_native_jal(uintptr_t base)' in src
    assert 'original_call=UINT32_C(0x0C000000)' in src
    assert 'site[0]!=original_call || site[1]!=delay' in src
    assert 'site[0]=original_call;' in src
    assert 'int all_ok=mtp_special_ok && mtp_normal_ok && mtp_flip_ok && mtp_standby_ok && mtp_end_ok;' in main
    assert 'tf1_mtp_set_ready(all_ok)' in main
    assert 'native_hooks_ready=%u other=%u' in main
    assert 'sceKernelPrintf("[TF1OBS] code=%u' in src
    print('PASS: native runtime relocation, rollback, observer hooks independent of broker readiness')


if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--original');args=ap.parse_args()
    if args.original:validate_original(args.original)
    validate_contract()
    host()
