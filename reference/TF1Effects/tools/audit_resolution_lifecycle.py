#!/usr/bin/env python3
"""Audit original resolve wrapper, ordinary scheduler and direct proxy callers."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from audit_offfield_probe import parse_loads, parse_sections, va_to_file


def audit(prx):
    ledger = json.loads((Path(__file__).resolve().parent.parent /
        'research/resolution_lifecycle_abi.json').read_text())
    data = Path(prx).read_bytes()
    if hashlib.sha256(data).hexdigest() != ledger['original_sha256']:
        raise ValueError('Wrong original module SHA-256')
    loads = parse_loads(data)
    for address, expected in ledger['anchors'].items():
        actual = struct.unpack_from('<I', data, va_to_file(loads, int(address, 0)))[0]
        if actual != int(expected, 0):
            raise ValueError(f'Instruction mismatch at {address}')
    text = parse_sections(data)['.text']
    callers = []
    for offset in range(text[4], text[4] + text[5], 4):
        if struct.unpack_from('<I', data, offset)[0] == 0x0C0125D1:
            callers.append(hex(text[3] + offset - text[4]))
    if callers != ledger['direct_callers']:
        raise ValueError(f'Direct resolve-wrapper caller inventory differs: {callers}')
    return {'instruction_anchors': len(ledger['anchors']), 'direct_callers': callers,
        'evidence': 'STATIC_AUDIT_PASS; INDIRECT CALLERS AND LIVE LIFECYCLE NOT PROVEN'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prx', type=Path)
    args = parser.parse_args()
    print(json.dumps(audit(args.prx), indent=2))
