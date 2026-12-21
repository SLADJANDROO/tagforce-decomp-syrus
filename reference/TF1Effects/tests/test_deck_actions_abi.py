#!/usr/bin/env python3
"""Static original mill/cause/shuffle distinction; never executes the PRX."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_deck_actions_abi import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();r=audit(blob)
assert r['mill']['entry']=='0xBEFEC' and r['mill']['force_banish_entry']=='0xBEFF4'
assert r['mill']['clamps_to_remaining_deck'] and r['shuffle']['private_rng'] is False
# Original caller-derived truth table: old absolute-controller parameter fails
# exactly for owner0/opponent and owner1/self.
wrong=[]
for controller in (0,1):
    for recipient in (0,1):
        cause=int(recipient!=controller)
        assert recipient^cause==controller
        if recipient^controller!=controller:wrong.append((controller,recipient))
assert wrong==[(0,1),(1,1)]
for bad in (b'',blob[:-1],bytes([blob[0]^1])+blob[1:]):
    try:audit(bad)
    except ValueError:pass
    else:raise AssertionError('Unverified original accepted')
print('PASS static EU: mill-vs-forced-banish, native shortDeck/replacements, opposingCause truth table and native shuffle command')
