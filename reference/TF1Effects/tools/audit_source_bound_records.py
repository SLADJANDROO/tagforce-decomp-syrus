#!/usr/bin/env python3
"""Verify original source-bound record decoding; no runtime coverage claim."""
import argparse
import hashlib
import json
import struct
from pathlib import Path
from audit_offfield_probe import parse_loads, va_to_file


def audit(prx):
    ledger = json.loads((Path(__file__).resolve().parent.parent /
        'research/source_bound_record_abi.json').read_text())
    data = Path(prx).read_bytes()
    if hashlib.sha256(data).hexdigest() != ledger['original_sha256']:
        raise ValueError('Wrong original module SHA-256')
    loads = parse_loads(data)
    for address, word in ledger['anchors'].items():
        actual = struct.unpack_from('<I', data, va_to_file(loads, int(address, 0)))[0]
        if actual != int(word, 0):
            raise ValueError(f'Instruction mismatch at {address}: {actual:08X}')
    for index, target in ledger['class_dispatch_table'].items():
        address = 0x10A578 + int(index) * 4
        actual = struct.unpack_from('<I', data, va_to_file(loads, address))[0]
        if actual != int(target, 0):
            raise ValueError(f'Stat class {index} dispatch mismatch: {actual:08X}')
    return len(ledger['anchors'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original_prx', type=Path)
    args = parser.parse_args()
    print(f'Source-bound record static audit: OK ({audit(args.original_prx)} anchors; 14 class targets)')
