#!/usr/bin/env python3
"""Hash-gated original EU movement-wrapper ABI evidence, without execution.

Addresses are module-relative; ELF .text provides the file mapping. This is
an exact static contract check, not a proof of successful runtime resolution.
"""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from inventory_native_queue import EU_SHA256, text_section, inventory

# Literal original instruction anchors: include calls AND their delay slots.
ANCHORS = {
 0xCA1CC:0x0C03A0A4,0xCA1D0:0x24070001,0xCA1F0:0x0C032830,
 0xCA398:0x0C032760,0xCA39C:0x2406000F,
 0xCA554:0x2406000B,0xCA558:0x0C032760,0xCA55C:0x00003821,
 0xCA628:0x2406000D,0xCA62C:0x0C032760,0xCA630:0x00003821,
 0xCA66C:0x2406000D,0xCA670:0x0C032760,0xCA674:0x3C070080,
 0xCA96C:0x2406000E,0xCA970:0x0C032760,0xCA974:0x00003821,
 0x7B60C:0x0C0328DE,0x7B610:0x00003821,
 0x9C170:0x0C032982,0x9C174:0x02003021,
 0x9F39C:0x0C032993,0x9F3A0:0x02003021,
 0x7E0DC:0x0C032A53,0x7E0E0:0x02203021,
 0xF1C18:0x90830002,0xF1C24:0x30630001,0xF1C28:0x240601F4,
 0xF1C2C:0x0C02F4E2,0xF1C30:0x00432823,
 0xBD390:0x90870004,0xBD3A4:0x94830018,
 0xBD47C:0x94870000,0xBD49C:0x00C02821,
 0xBD4A0:0x0C02F52D,0xBD4A4:0x00403021,
 0xBD55C:0x0221082A,0xBD568:0x3411FFFF,0xBD578:0x34420025,
}
# These registration records are independently checked in the original file.
REGISTRATIONS = ((0x104F7C,4262,0x7B548), (0x103CBC,6212,0x9C114),
                 (0x10434C,6442,0x9F338), (0x108AA4,4737,0x7DF2C),
                 (0x109B3C,6587,0xF1C0C))
ACTIONS = (
 ("destroy",0xCA1AC,None,None), ("banish",0xCA378,0x0F,"caller a3 (SDK passes 0)"),
 ("return_to_hand",0xCA534,0x0B,0), ("return_to_deck_top",0xCA608,0x0D,0),
 ("return_to_deck_bottom",0xCA64C,0x0D,0x00800000),
 ("send_to_graveyard",0xCA94C,0x0E,0),
)

def audit(blob):
    digest=hashlib.sha256(blob).hexdigest()
    if digest!=EU_SHA256:raise ValueError('Original EU SHA256 mismatch')
    address,offset,size=text_section(blob)
    for site,expected in ANCHORS.items():
        if not address<=site<address+size:raise ValueError('Anchor outside .text')
        actual=struct.unpack_from('<I',blob,offset+site-address)[0]
        if actual!=expected:raise ValueError(f'Instruction mismatch at {site:#x}')
    for file_offset,card_id,slot0 in REGISTRATIONS:
        if struct.unpack_from('<II',blob,file_offset)!=(card_id,slot0):
            raise ValueError(f'Registration mismatch at file offset {file_offset:#x}')
    actions=[]
    for name,target,zone,flags in ACTIONS:
        callers=inventory(blob,target)
        actions.append(dict(name=name,entry=f'0x{target:X}',destination_zone=zone,flags=flags,
                            direct_call_count=callers['direct_call_count'],
                            direct_calls=[c['address'] for c in callers['calls']]))
    return dict(evidence='static EU original instruction and registration checks',sha256=digest,
                mapping=dict(section='.text',module_address=address,file_offset=offset,size=size),
                anchors={f'0x{site:X}':f'0x{word:08X}' for site,word in ANCHORS.items()},
                actions=actions,damage_router=dict(entry='0xBD388',core='0xBD4B4',
                    original_caller='0xF1C2C',original_amount=500,recipient='opponent of context controller',
                    contract='actual native context, explicit recipient, positive amount; dispatch is not proof of applied damage'),
                registrations=[dict(file_offset=f'0x{off:X}',card_id=cid,slot0=f'0x{slot:X}') for off,cid,slot in REGISTRATIONS],
                limitations=['No runtime behavior is observed.',
                  'Direct JAL inventory does not prove reachability or enumerate indirect calls.',
                  'Wrapper flag/zone contracts are distinct; send-to-GY is not destruction.',
                  'Top-deck wrapper uses native default deck path; no shuffle/order guarantee added.',
                  'Only authentic native selected monster CardRefs are exposed by the Lua adapter.'])

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--original',required=True,type=Path);args=parser.parse_args()
    try:result=audit(args.original.read_bytes())
    except (OSError,ValueError,struct.error) as exc:parser.exit(1,f'ERROR: {exc}\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
