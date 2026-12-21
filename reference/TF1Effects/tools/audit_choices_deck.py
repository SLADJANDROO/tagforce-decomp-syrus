#!/usr/bin/env python3
"""Verify original EU mode choice, Deck operations and control exchange anchors."""
import argparse
import hashlib
import json
import struct
import re
from pathlib import Path
from audit_offfield_probe import parse_loads, va_to_file


def audit(prx):
    ledger = json.loads((Path(__file__).resolve().parent.parent /
        'research/choices_deck_abi.json').read_text())
    data = Path(prx).read_bytes()
    if hashlib.sha256(data).hexdigest() != ledger['original_sha256']:
        raise ValueError('Wrong original module SHA-256')
    loads = parse_loads(data)
    for address, expected in ledger['anchors'].items():
        word = struct.unpack_from('<I', data, va_to_file(loads, int(address, 0)))[0]
        if word != int(expected, 0):
            raise ValueError(f'Instruction mismatch at {address}')
    header=(Path(__file__).resolve().parent.parent/'include/tf1_modes.h').read_text()
    for name,site in [('TF1_MODE_CHANGE_POSITION',0x5C200),('TF1_MODE_RELEASE_TAKE_CONTROL',0x5C1F8)]:
        declared=int(re.search(name+r'=([0-9a-fA-FxX]+)',header).group(1),0)
        native=struct.unpack_from('<I',data,va_to_file(loads,site))[0]&65535
        if declared!=native: raise ValueError(f'Native modal label mismatch: {name}')
    return len(ledger['anchors'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('prx', type=Path)
    args = parser.parse_args()
    print(f'Choices/Deck/exchange static audit: OK ({audit(args.prx)} anchors; live pending)')
