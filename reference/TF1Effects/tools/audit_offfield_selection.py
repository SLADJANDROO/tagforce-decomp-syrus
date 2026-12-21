#!/usr/bin/env python3
"""Exact EU off-field selector/identity proof, separate from runtime validation."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from audit_offfield_probe import EXPECTED_SHA256, parse_loads, va_to_file

ANCHORS = {
    # A3118: inline addressing then 128-entry overflow ring; no count guard.
    0xA3118: 0x28A10005, 0xA3124: 0x00051040, 0xA3130: 0x24420008,
    0xA3134: 0x00451021, 0xA3138: 0x2443FFFB, 0xA3140: 0x3062007F,
    0xA3164: 0x94420000, 0xA3168: 0x00021480, 0xA3170: 0x000215C2,
    # Native append uses source player, zone and physical serial, not card ID.
    0xA3024: 0x90830006, 0xA302C: 0x00A09021, 0xA3034: 0x00C08821,
    0xA303C: 0x00E08021, 0xA307C: 0x0C031172, 0xA308C: 0xA2630006,
    # Native selector topology: no field accept callback is called here.
    0xA4628: 0x0C0290E5, 0xA4634: 0x8C64CF98,
    0xA4654: 0xA2600006, 0xA4660: 0xA2600007,
    0xA466C: 0x0C02E30A, 0xA4674: 0x5440000A,
    0xA4690: 0x24020001, 0xA4694: 0x2402FFFF,
    0xA46CC: 0x0C011C3C, 0xA46D0: 0x24050006,
    0xA46F0: 0x0C011CCD, 0xA4700: 0x0C011CDB,
    0xA4720: 0x94420002, 0xA4738: 0x02023821,
    0xA473C: 0x0C028C03, 0xA4744: 0x24020001,
    # Candidate zone routing and original callback dispatch.
    0xB88B4: 0x2407000B, 0xB88CC: 0x2407000E,
    0xB88D0: 0x50A70039, 0xB89CC: 0x24A5EBFC,
    0xB89F4: 0xE4600000, 0xB8A14: 0xA4670000,
    0xB8A8C: 0x24A5E60C, 0xB8AB4: 0xE4600000,
    0xB8AD4: 0xA4670000, 0xB8B60: 0x2407016C,
    0xB8B68: 0x24A5B018, 0xB8BF8: 0x2442B01C,
    0xB8C0C: 0x0040F809, 0xB8C70: 0x0040F809,
    # Monster Reborn: both Graveyards, native card + summon legality.
    0xADC20: 0x0C03F054, 0xADC38: 0x0C03A6A2,
    0xADC4C: 0x2405000E, 0xADC50: 0x0C02E22D,
    0xADC70: 0x2A430002, 0xADC74: 0x5460FFDF,
    # Physical resolver searches live collections and returns zone/index.
    0xDEA78: 0x14820007, 0xDEAD8: 0x8CC90014,
    0xDEB08: 0x54870008, 0xDEB14: 0x34420E00,
    0xDEB20: 0x00021400, 0xDEB28: 0x00621025,
    0xDEBD4: 0x34420D00, 0xDEC34: 0x34420C00,
    0xDEC88: 0x8CC5000C, 0xDECC4: 0x34420B00,
    0xDED98: 0x24021000,
}


def audit(prx):
    data=Path(prx).read_bytes()
    if hashlib.sha256(data).hexdigest()!=EXPECTED_SHA256:
        raise ValueError("Wrong original EU SHA-256")
    loads=parse_loads(data)
    for address, expected in ANCHORS.items():
        if struct.unpack_from("<I",data,va_to_file(loads,address))[0]!=expected:
            raise ValueError(f"Instruction mismatch {address:#x}")
    # Actual native resolver/candidate registrations; file vs VA kept distinct.
    if struct.unpack_from("<6I",data,0x10119C)!=(4842,0x804F8,0,0x68F08,0,0xA45F8):
        raise ValueError("Monster Reborn callback topology mismatch")
    if struct.unpack_from("<2I",data,va_to_file(loads,0x10B0B0))!=(4842,0xADBCC):
        raise ValueError("Monster Reborn candidate registry mismatch")
    if struct.unpack_from("<6I",data,0x10161C)!=(4900,0x8199C,0,0x68B88,0x5C3F8,0xA4958):
        raise ValueError("Confiscation distinct selector topology mismatch")
    return {"evidence_type":"static-only","anchors":len(ANCHORS),"registrations":3,
            "inline_operands":5,"overflow_ring_slots":128,
            "safe_unique_operand_capacity":133}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("original",type=Path)
    args=parser.parse_args()
    try:
        print(json.dumps(audit(args.original),indent=2))
    except (OSError,ValueError,struct.error) as exc:
        parser.exit(1,f"ERROR: {exc}\n")
