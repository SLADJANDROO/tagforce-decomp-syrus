#!/usr/bin/env python3
"""Verify original EU monster policies, banish gate and exchange fix anchors."""
import argparse
import hashlib
import json
import struct
import re
from pathlib import Path
from audit_offfield_probe import parse_loads, va_to_file


def audit(prx):
    ledger = json.loads((Path(__file__).resolve().parent.parent /
        'research/monster_rules_abi.json').read_text())
    data = Path(prx).read_bytes()
    if hashlib.sha256(data).hexdigest() != ledger['original_sha256']:
        raise ValueError('Wrong original module SHA-256')
    loads = parse_loads(data)
    for address, expected in ledger['anchors'].items():
        word = struct.unpack_from('<I', data, va_to_file(loads, int(address, 0)))[0]
        if word != int(expected, 0):
            raise ValueError(f'Instruction mismatch at {address}')
    source=(Path(__file__).resolve().parent.parent/'src/tf1_exchange.c').read_text()
    policy=int(re.search(r'#define EXCHANGE_POLICY ([0-9]+)u',source).group(1))
    native=struct.unpack_from('<I',data,va_to_file(loads,0xE7754))[0]&65535
    if policy!=native: raise ValueError('Exchange policy is not the native recognized key')
    return len(ledger['anchors'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prx', type=Path)
    args = parser.parse_args()
    print(f'Monster policies/exchange fix static audit: OK ({audit(args.prx)} anchors; live pending)')
