#!/usr/bin/env python3
"""Generate ordered original secondary rows, preserving duplicate alternatives."""
import csv
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
BASES = (0xFE1C0, 0xFE9C8, 0xFEC78, 0xFEE60, 0xFF410, 0xFF430, 0xFF458, 0xFFC70)
COUNTS = (257, 86, 61, 182, 4, 5, 259, 87)


def generate():
    groups = [[] for _ in BASES]
    with (ROOT / 'research/registration_records_tf1_eu.csv').open(encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f):
            if r['family'] != 'secondary':
                continue
            g = int(r['table_group'])
            if g not in range(8):
                raise ValueError('Invalid secondary group')
            groups[g].append(r)
    lines = ['/* Generated ordered EU secondary registrations. */']
    for g, rows in enumerate(groups):
        rows.sort(key=lambda r: int(r['table_index']))
        if len(rows) != COUNTS[g] or [int(r['table_index']) for r in rows] != list(range(COUNTS[g])):
            raise ValueError(f'Incomplete/duplicate table indices: group {g}')
        for i, r in enumerate(rows):
            cid, handler = int(r['card_id']), int(r['secondary_handler'], 0)
            if not 0 < cid <= 65535 or handler <= 0:
                raise ValueError('Invalid secondary identity/handler')
            lines.append(f'TF1_SECONDARY_ROW({g}, {i}, 0x{BASES[g]+8*i:X}u, {cid}, 0x{handler:X}u)')
    dst = ROOT / 'build/tf1_secondary_rows.inc'
    dst.parent.mkdir(exist_ok=True)
    content = '\n'.join(lines) + '\n'
    if not dst.exists() or dst.read_text() != content:
        dst.write_text(content)
    print('Ordered secondary rows: 941, across 8 original tables')

if __name__ == '__main__':
    generate()
