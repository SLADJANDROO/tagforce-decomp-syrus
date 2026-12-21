#!/usr/bin/env python3
"""Exact-EU local native pending-notification producers, without runtime claims."""
import argparse
import json
import struct
from pathlib import Path
from inventory_native_events import analyze

NOTIFY=0xA9E94


def notifications(blob):
    source=analyze(blob,NOTIFY)
    rows=[]
    for call in source['calls']:
        value=int(call['request']['known_value'],0);mask=int(call['request']['known_mask'],0)
        rows.append({'callsite':call['callsite'],'block_start':call['block_start'],
                     'notification_code':value&255 if mask&255==255 else None,
                     'code_argument':call['request'],'opaque_payload':call['serial'],
                     'words':call['words']})
    return {'evidence':'local static notification-call construction; no execution',
            'sha256':source['sha256'],'target':f'0x{NOTIFY:X}',
            'direct_calls':len(rows),
            'known_notification_codes':sorted({r['notification_code'] for r in rows if r['notification_code'] is not None}),
            'calls':rows,
            'limitations':['Native A9E94 buffers or defers code/payload under its own lifecycle gates.',
                           'a1 is an event-specific opaque payload, not a generic card ID or owner.',
                           'Notification existence does not establish G1 admission or a custom observer callback.',
                           *source['limitations'][:3]]}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',type=Path,required=True);a=p.parse_args()
    try:r=notifications(a.original.read_bytes())
    except (OSError,ValueError,struct.error) as exc:p.exit(1,f'ERROR: {exc}\n')
    print(json.dumps(r,indent=2))

if __name__=='__main__':main()
