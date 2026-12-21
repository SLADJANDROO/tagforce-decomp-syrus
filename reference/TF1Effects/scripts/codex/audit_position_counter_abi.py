#!/usr/bin/env python3
"""Exact original EU position/reveal/counter ABI checks; never runs game code."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from inventory_native_queue import EU_SHA256,text_section

ANCHORS={
 0x8CFEC:0x0C030A84,0x8CFF0:0x02203021,
 0x8F4E0:0x0C03080E,0x8F4E4:0x24070001,
 0xC2038:0x90820002,0xC204C:0x00C02821,0xC2050:0x00E03021,0xC2058:0x08030818,
 0xC2500:0x00E08821,0xC2504:0x01008021,0xC2510:0x0C039FF6,
 0xC2544:0x0C03095B,0xC2548:0x0009482B,
 0xC2A6C:0x0C03F058,0xC2A7C:0x0C0383C1,0xC2A80:0x2404135D,
 0xC2A94:0x0C039FF6,0xC2AF0:0x0C03080E,
 0xD1048:0x96230006,0xD1050:0x38630001,0xD1054:0xA6230006,
 0xD1058:0x96230008,0xD105C:0x02831826,0xD1060:0xA6230008,
 0xCD724:0x2C610100,0xCD728:0x10200028,
 0xCD740:0xA4440000,0xCD75C:0xA4650000,0xCD778:0xA4660000,0xCD798:0xA4670000,
 0xC501C:0x3442003C,0xC5030:0x0C0335C0,
 0xD193C:0x9443D0C0,0xD1944:0x9454D0C2,0xD1948:0x30628000,
 0xD1954:0x8453D0C4,0xD1960:0x9452D0C6,0xD1998:0x16400024,
 0xD19A0:0x0C03F07E,0xD19D8:0x00931821,0xD19DC:0x0062082A,
}
REGISTRATIONS=((0x1027BC,5432,0x8CF70),(0x1027A4,5431,0x8F420))

def audit(blob):
    digest=hashlib.sha256(blob).hexdigest()
    if digest!=EU_SHA256:raise ValueError('Original EU SHA256 mismatch')
    address,file_offset,size=text_section(blob)
    for site,expected in ANCHORS.items():
        if not address<=site<address+size:raise ValueError('Anchor outside .text')
        actual=struct.unpack_from('<I',blob,file_offset+site-address)[0]
        if actual!=expected:raise ValueError(f'Instruction mismatch at {site:#x}')
    for offset,card,slot0 in REGISTRATIONS:
        if struct.unpack_from('<II',blob,offset)!=(card,slot0):raise ValueError('Registration mismatch')
    return dict(evidence='static original instruction and native-registration checks',sha256=digest,
        mapping=dict(module_address=address,file_offset=file_offset,size=size),
        anchors={f'0x{a:X}':f'0x{w:08X}' for a,w in ANCHORS.items()},
        set_facedown=dict(entry='0xC2A10',native_resolver='0x8CF70',applicability_gate='0xE7FD8'),
        reveal=dict(entry='0xC2038',native_resolver='0x8F420',mode=1,manual_flip_summon=False),
        battle_position=dict(entry='0xC24E4',face_xor=0,notification=1,defense_field_offset=6,face_field_offset=8),
        counters=dict(queue='0xCD700',consumer='0xD1914',command=0x3C,player_bit=15,channel=0,delta_min=-32768,delta_max=32767),
        limitations=['Static/native command dispatch is not proof of successful game-state mutation.',
          'Reveal does not label a manual Flip Summon or prove event admission.',
          'Native CMD34 toggles battle position and separately XORs face state; adapter preserves face.',
          'Native counter capacity/prevention and queue capacity remain authoritative; no arbitrary counter type or applied-count receipt.'])

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--original',type=Path,required=True);args=parser.parse_args()
    try:result=audit(args.original.read_bytes())
    except (OSError,ValueError,struct.error) as exc:parser.exit(1,f'ERROR: {exc}\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
