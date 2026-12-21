#!/usr/bin/env python3
"""Exact EU native position/counter contract and negative input regression."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_position_counter_abi import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();r=audit(blob)
assert r['reveal']['mode']==1 and r['reveal']['manual_flip_summon'] is False
assert r['battle_position']['face_xor']==0 and r['battle_position']['notification']==1
assert r['battle_position']['defense_field_offset']!=r['battle_position']['face_field_offset']
assert r['counters']['delta_min']==-32768 and r['counters']['delta_max']==32767
assert r['counters']['channel']==0
for bad in (b'',blob[:-1],bytes([blob[0]^1])+blob[1:]):
    try:audit(bad)
    except ValueError:pass
    else:raise AssertionError('Unverified original accepted')
print('PASS static EU: position/reveal native callers, CMD34 face XOR distinction, signed channel0 counter queue/consumer and wrong-hash rejection')
