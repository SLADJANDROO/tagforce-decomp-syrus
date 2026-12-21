#!/usr/bin/env python3
"""Audit pristine EU secondary row identity, order and R_MIPS_32 relocations."""
import argparse
import csv
import hashlib
import json
import struct
from pathlib import Path
from audit_offfield_probe import EXPECTED_SHA256, parse_loads, parse_sections, va_to_file
from generate_secondary_map import BASES, COUNTS
ROOT = Path(__file__).resolve().parent.parent


def audit(prx):
    data = prx.read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f'Wrong original image SHA-256: {digest}')
    loads, sections = parse_loads(data), parse_sections(data)
    relocations = {}
    for name, h in sections.items():
        if not name.startswith('.rel.'):
            continue
        for off in range(h[4], h[4]+h[5], 8):
            address, info = struct.unpack_from('<II', data, off)
            relocations.setdefault(address, []).append(info & 255)
    with (ROOT / 'research/registration_records_tf1_eu.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = [r for r in csv.DictReader(f) if r['family'] == 'secondary']
    observed = [0]*8
    for r in rows:
        g, i = int(r['table_group']), int(r['table_index'])
        if i != observed[g]:
            raise ValueError('CSV order differs from original table indices')
        va = BASES[g]+8*i
        offset = va_to_file(loads, va)
        if offset != int(r['file_offset'], 0):
            raise ValueError('File offset mismatch')
        actual = struct.unpack_from('<II', data, offset)
        if actual != (int(r['card_id']), int(r['secondary_handler'], 0)):
            raise ValueError(f'Row mismatch at group {g} alternative index {i}')
        if relocations.get(va+4) != [2]:
            raise ValueError(f'Expected exactly one R_MIPS_32 at {va+4:X}')
        observed[g] += 1
    if tuple(observed) != COUNTS:
        raise ValueError('Secondary table count mismatch')
    span = max(va+mem for _, va, _, mem in loads)
    return {'sha256': digest, 'secondary_rows': len(rows), 'table_counts': observed,
            'handler_R_MIPS_32_sites': len(rows), 'mapped_image_span': span,
            'evidence': 'STATIC_BINARY_AUDIT_PASS; NOT LIVE PROVEN'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prx', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = audit(args.prx)
    content = json.dumps(result, indent=2)+'\n'
    if args.output:
        args.output.write_text(content)
    print(content, end='')


if __name__ == '__main__':
    main()
