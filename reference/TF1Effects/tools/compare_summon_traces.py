#!/usr/bin/env python3
"""Compare separate PPSSPP diagnostic runs without guessing summon semantics.

Usage: python3 tools/compare_summon_traces.py fusion.log reborn.log
Extract each run's rendered [TF1EVT] lines first (not combined across sessions).
"""
import re
import sys
from collections import Counter
from pathlib import Path

FIELDS = {
    'head': re.compile(r'seq=(\d+) stage=(\d+)'),
    'card': re.compile(r'card=(\d+) code=(\d+)'),
    'flags': re.compile(r'source=(0x[0-9a-fA-F]+|[0-9]+) flags=(0x[0-9a-fA-F]+|[0-9]+)'),
    'payload': re.compile(r'payload=(0x[0-9a-fA-F]+|[0-9]+) parameter=(-?\d+)'),
    'operands': re.compile(r'operands=(\d+) refs=(\d+)'),
    'result': re.compile(r'operand0=(0x[0-9a-fA-F]+|[0-9]+) result=(-?\d+)'),
}

def parse(path):
    records, current = [], None
    for line in path.read_text(errors='replace').splitlines():
        if '[TF1EVT]' not in line:
            continue
        m = FIELDS['head'].search(line)
        if m:
            if current and {'card','flags','payload','operands','result'} <= current.keys():
                records.append(current)
            current = {'seq': int(m.group(1)), 'stage': int(m.group(2))}
            continue
        if current is None:
            continue
        for field, regex in FIELDS.items():
            if field != 'head' and (m := regex.search(line)):
                hex_indexes = {"flags": {0, 1}, "payload": {0}, "result": {0}}
                current[field] = tuple(int(v, 16 if i in hex_indexes.get(field, set()) and v.startswith('0x') else 10)
                                       for i, v in enumerate(m.groups()))
                break
    if current and {'card','flags','payload','operands','result'} <= current.keys():
        records.append(current)
    return records

def summary(records):
    print(f'  complete samples: {len(records)}')
    stages=Counter(r['stage'] for r in records)
    print(f'  stage 1 check / 2 dispatched / 3 rejected: {stages[1]} / {stages[2]} / {stages[3]}')
    print('  observed raw contexts (card, code, source, runtime_flags, stage):')
    signatures=Counter((r['card'][0], r['card'][1], r['flags'][0],r['flags'][1],r['stage'])
                       for r in records)
    for (card, code, source, runtime, stage), count in sorted(signatures.items()):
        print(f'    card={card} code={code} source=0x{source:04X} flags=0x{runtime:04X} stage={stage}: {count}')
    print('  Values above are uninterpreted native fields, NOT proven summon-method IDs.')

if __name__ == '__main__':
    if len(sys.argv) < 3:
        sys.exit('Usage: python3 tools/compare_summon_traces.py fusion.log reborn.log [more logs...]')
    for filename in sys.argv[1:]:
        path=Path(filename)
        print(f'[{path.name}]')
        summary(parse(path))
