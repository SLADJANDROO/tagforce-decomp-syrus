#!/usr/bin/env python3
"""Verify original EU native resolution input and field role anchors."""
import argparse
import hashlib
import json
import struct
import re
from pathlib import Path
from audit_offfield_probe import parse_loads, va_to_file


def audit(prx):
    ledger = json.loads((Path(__file__).resolve().parent.parent /
        'research/resolution_inputs_abi.json').read_text())
    data = Path(prx).read_bytes()
    if hashlib.sha256(data).hexdigest() != ledger['original_sha256']:
        raise ValueError('Wrong original module SHA-256')
    loads = parse_loads(data)
    for address, expected in ledger['anchors'].items():
        word = struct.unpack_from('<I', data, va_to_file(loads, int(address, 0)))[0]
        if word != int(expected, 0):
            raise ValueError(f'Instruction mismatch at {address}')
    return len(ledger['anchors'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prx', type=Path)
    args = parser.parse_args()
    print(f'Resolution inputs/roles/Deck exchange static audit: OK ({audit(args.prx)} anchors; live pending)')
