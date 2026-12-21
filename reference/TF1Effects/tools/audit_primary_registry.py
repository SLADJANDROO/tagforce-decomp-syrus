#!/usr/bin/env python3
"""Audit all original EU primary rows and the authoring effect-map projection."""
import argparse
import csv
import hashlib
import json
import struct
from pathlib import Path
from audit_offfield_probe import EXPECTED_SHA256, parse_loads, parse_sections, va_to_file

ROOT = Path(__file__).resolve().parent.parent
BASES = (0x100644, 0x104DFC, 0x1078A4, 0x108924)
COUNTS = (765, 455, 176, 214)


def audit(prx):
    data = Path(prx).read_bytes()
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError('Wrong original EU module SHA-256')
    loads = parse_loads(data)
    relocations = {}
    for name, header in parse_sections(data).items():
        if name.startswith('.rel.'):
            for offset in range(header[4], header[4] + header[5], 8):
                address, info = struct.unpack_from('<II', data, offset)
                relocations.setdefault(address, []).append(info & 255)
    with (ROOT / 'research/registration_records_tf1_eu.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = [row for row in csv.DictReader(f) if row['family'] == 'main']
    seen = [0] * 4
    native = {}
    pointer_count = 0
    for row in rows:
        group, index = int(row['table_group']), int(row['table_index'])
        if not 0 <= group < 4 or index != seen[group] or index >= COUNTS[group]:
            raise ValueError('Invalid original primary table index/order')
        address = BASES[group] + index * 24
        offset = va_to_file(loads, address)
        if offset != int(row['file_offset'], 0):
            raise ValueError('Primary row file/virtual address mismatch')
        expected = (int(row['card_id']), *(int(row[f'slot{i}'], 0) for i in range(5)))
        if struct.unpack_from('<6I', data, offset) != expected:
            raise ValueError(f'Primary row differs from binary: group {group}, index {index}')
        key = (expected[0], group)
        if key in native:
            raise ValueError(f'Duplicate original card/group: {key}')
        native[key] = expected[1:]
        for slot, pointer in enumerate(expected[1:]):
            site = address + 4 + slot * 4
            if pointer:
                if relocations.get(site) != [2]:
                    raise ValueError(f'Expected single R_MIPS_32 at {site:X}')
                va_to_file(loads, pointer)
                pointer_count += 1
            elif relocations.get(site):
                raise ValueError(f'Unexpected relocation for null slot at {site:X}')
        seen[group] += 1
    if tuple(seen) != COUNTS:
        raise ValueError('Missing original primary rows')
    projected = {}
    with (ROOT / 'research/effect_map_tf1_eu.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            if not row['main_group'].isdigit():
                continue
            key = (int(row['card_id']), int(row['main_group']))
            slots = tuple(int(row[f'slot{i}'], 0) for i in range(5))
            if key in projected and projected[key] != slots:
                raise ValueError(f'Conflicting effect-map projection: {key}')
            projected[key] = slots
    if projected != native:
        raise ValueError('Authoring effect map does not match original primary tables')
    return {'sha256': digest, 'primary_rows': len(rows), 'table_counts': seen,
        'callback_R_MIPS_32_sites': pointer_count, 'effect_map_projection': 'EXACT_MATCH',
        'evidence': 'STATIC_BINARY_AUDIT_PASS; DOES NOT PROVE ACTIVATION OR EFFECT SEMANTICS'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prx', type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    result = json.dumps(audit(args.prx), indent=2) + '\n'
    if args.output:
        args.output.write_text(result)
    print(result, end='')
