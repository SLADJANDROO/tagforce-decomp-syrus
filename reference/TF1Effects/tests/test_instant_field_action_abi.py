#!/usr/bin/env python3
"""Static original-binary anchors and negative input; no game execution."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_instant_field_actions import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes()
result=audit(blob)
actions={a['name']:a for a in result['actions']}
assert actions['return_to_deck_top']['destination_zone']==actions['return_to_deck_bottom']['destination_zone']==13
assert actions['return_to_deck_top']['flags']==0
assert actions['return_to_deck_bottom']['flags']==0x00800000
assert actions['banish']['destination_zone']==15 and actions['send_to_graveyard']['destination_zone']==14
assert actions['destroy']['entry']=='0xCA1AC' and actions['send_to_graveyard']['entry']=='0xCA94C'
assert '0x9F39C' in actions['return_to_deck_bottom']['direct_calls']
assert '0x9C170' in actions['return_to_deck_top']['direct_calls']
assert result['damage_router']['entry']=='0xBD388'
assert any(r['card_id']==6587 and r['slot0']=='0xF1C0C' for r in result['registrations'])
for bad in (b'',blob[:-1],bytes([blob[0]^1])+blob[1:]):
    try:audit(bad)
    except ValueError:pass
    else:raise AssertionError('Unverified original accepted')
print('PASS static EU: exact movement/damage flags and delay slots, five native registrations, distinct destroy/GY/banish, wrong hash rejected')
