#!/usr/bin/env python3
"""Exact-EU static counterexample to interpreting native code 0x1E as GY-only.

The small payload model is limited to original helper +0xC39D4. It is not a
universal decoder for code 0x1E and is not used by the runtime plugin.
"""
import argparse
import json
import struct
from pathlib import Path
from inventory_native_queue import inventory

ANCHORS = {
    0xBF8E0:0x27BDFFC0, 0xBF918:0x94E40000,
    0xBF9F8:0x24030004, 0xBFA08:0x02761026,
    0xBFA24:0x12800003, 0xBFA2C:0x10000002,
    0xBFA30:0x2402000F, 0xBFA34:0x2402000E,
    0xC0158:0x0C02A7A5, 0xC015C:0x2404001E,
    0xC01E4:0x0C02FE38, 0xC0240:0x0C02FE38,
    0x7F260:0x0C030E75, 0x7F264:0x24060081,
    0x96694:0x0C030E75, 0x96698:0x24450120,
    0xC39D4:0x27BDFFE0, 0xC39F8:0x94A20002, 0xC39FC:0x90A30001,
    0xC3A1C:0x304301FF, 0xC3A30:0x30820001, 0xC3A68:0x30C20001,
    0xC3A70:0x00821026, 0xC3A84:0x240300F0,
    0xC3AE8:0x0C0335C0, 0xC3AEC:0x2405000B,
    0xC3AF0:0x8FA5001C, 0xC3AF4:0x0C02A7A5, 0xC3AF8:0x2404001E,
}


def hand_banish_payload(serial, player, flags):
    """Construction observed only on C39D4, with its native input ranges."""
    if not 0 <= serial <= 511 or player not in (0,1) or not 0 <= flags <= 0xFFFF:
        raise ValueError('invalid native path input')
    return serial | (player << 9) | ((player ^ (flags & 1)) << 11) | 0xF000


def audit(blob):
    verified=inventory(blob,0xC39D4)
    for address,word in ANCHORS.items():
        got=struct.unpack_from('<I',blob,address+0x60)[0]
        if got != word:
            raise ValueError(f'signature mismatch at {address:#x}: {got:#x}')
    return {
        'evidence':'static original instruction proof and path-specific payload construction',
        'sha256':verified['sha256'], 'notification_code':'0x1E',
        'helper':'0xC39D4', 'native_command':'0x33', 'command_source_zone':'0x0B',
        'payload_destination_nibble':'0x0F',
        'original_examples':[
            {'card_id':4808,'registration_group':0,'resolver':'0x7F12C','callsite':'0x7F260','flags':'0x81'},
            {'card_id':5843,'registration_group':0,'resolver':'0x964F8','callsite':'0x96694','flags':'1'}],
        'direct_callers':[r['address'] for r in verified['calls']],
        'field_path':{'helper':'0xBF8E0',
                      'direct_callers':[r['address'] for r in inventory(blob,0xBF8E0)['calls']],
                      'notification_site':'0xC0158','destination_nibbles':[14,15],
                      'payload_path_flag_bit':10},
        'anchors':{f'0x{a:X}':f'0x{w:08X}' for a,w in ANCHORS.items()},
        'limitations':[
            'The notification code is not by itself a Graveyard semantic predicate.',
            'The payload model applies only to this verified helper, not every 0x1E producer.',
            'Serial/player describe the moved card; the Lua effect owner is not supplied as a generic payload field.',
            'No G1 collector, subscription or new Lua alias is introduced.',
            'No runtime result or command completion is established.']}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',type=Path,required=True);a=p.parse_args()
    try:r=audit(a.original.read_bytes())
    except (OSError,ValueError,struct.error) as exc:p.exit(1,f'ERROR: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':main()
