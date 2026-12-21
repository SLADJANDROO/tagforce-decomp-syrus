#!/usr/bin/env python3
"""Hash-gated original EU mill/shuffle ABI and opposing-cause evidence."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from inventory_native_queue import EU_SHA256,text_section
ANCHORS={
 0x7C8E0:0x92030002,0x7C8E8:0x24060001,0x7C8F0:0x0C02FBFB,0x7C8F4:0x00C22023,
 0x844D8:0x92020002,0x844DC:0x30420001,0x844E0:0x00823026,
 0x844E4:0x0C02FBFB,0x844E8:0x0006302B,
 0xF0B40:0x92220002,0xF0B48:0x30420001,0xF0B4C:0x00823026,0xF0B50:0x0C02FBFB,0xF0B54:0x0006302B,
 0xBEC50:0x8C510000,0xBEC54:0x00C0B021,0xBEC58:0x00B1082B,0xBEC5C:0x10200002,
 0xBEC60:0x00E0B821,0xBEC64:0x00A08821,
 0xBEC74:0x0C0361C0,0xBEC7C:0x02E21025,0xBEC90:0x0C0335C0,0xBEC94:0x32C7FFFF,
 0xBECAC:0x02B61026,0xBECF0:0x2412000E,0xBECEC:0x2412000F,
 0xBED18:0x0C0361EE,0xBED28:0x2412000F,
 0xBEFEC:0x0802FB01,0xBEFF0:0x00003821,0xBEFF4:0x0802FB01,0xBEFF8:0x24070001,
 0x5E030:0x0C02FBFD,0x5E034:0x30440001,
 0x7B378:0x0C03017E,0x7B37C:0x30440001,
 0xC0600:0x8C431C58,0xC0610:0x34420054,0xC0618:0x3065FFFF,
 0xC061C:0x7C667C00,0xC0620:0x080335C0,0xC0624:0x00003821,
 0xD5594:0x9465D0C4,0xD55A0:0x00051C00,0xD55A4:0x00C38825,
 0xD55DC:0x8C630000,0xD55E0:0x2C610002,
 0xD5634:0xAC511C58,0xD5638:0x0C037DE5,0xD563C:0x02002021,
}
REGISTRATIONS=((0x1050FC,4568,0x7C894),(0x104F04,4168,0x7B36C))
def audit(blob):
    digest=hashlib.sha256(blob).hexdigest()
    if digest!=EU_SHA256:raise ValueError('Original EU SHA256 mismatch')
    address,offset,size=text_section(blob)
    for site,expected in ANCHORS.items():
        if not address<=site<address+size:raise ValueError('Anchor outside .text')
        if struct.unpack_from('<I',blob,offset+site-address)[0]!=expected:raise ValueError(f'Instruction mismatch at {site:#x}')
    for f,cid,slot in REGISTRATIONS:
        if struct.unpack_from('<II',blob,f)!=(cid,slot):raise ValueError('Native registration mismatch')
    return dict(evidence='static original instruction and registration checks',sha256=digest,
      mapping=dict(module_address=address,file_offset=offset,size=size),
      anchors={f'0x{a:X}':f'0x{w:08X}' for a,w in ANCHORS.items()},
      mill=dict(entry='0xBEFEC',core='0xBEC04',third_argument='opposingCause = recipient != controller',
                source_reconstruction='recipient XOR opposingCause',clamps_to_remaining_deck=True,
                native_destination_gate='0xD87B8',force_banish_entry='0xBEFF4',force_banish_flag=1),
      shuffle=dict(entry='0xC05F8',command=0x54,queue='0xCD700',consumer='0xD5568',
                   native_state_word='0x111C58',private_rng=False),
      limitations=['No game execution or final card-destination/shuffle-order receipt.',
                   'Effect mill accepts short/empty Deck and preserves native clamping/replacements; exact costs preflight separately.',
                   'BEFF4 forces banish; not substituted for ordinary effect mill.',
                   'Dispatch success is not proof native commands were admitted or applied.'])
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',type=Path,required=True);a=p.parse_args()
    try:r=audit(a.original.read_bytes())
    except (OSError,ValueError,struct.error) as exc:p.exit(1,f'ERROR: {exc}\n')
    print(json.dumps(r,indent=2))
if __name__=='__main__':main()
