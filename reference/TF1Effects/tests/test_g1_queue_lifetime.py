#!/usr/bin/env python3
"""Original copy/lifetime anchors and rejection of unverified binaries."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts/codex'))
from audit_g1_queue_lifetime import audit
blob = (ROOT / 'originals/gmodule/libduel_eng.prx').read_bytes()
r = audit(blob)
assert r['deferred_command']['bytes'] == 12
assert r['stride'] == 24 and r['promotion_limit'] == 16
assert int(r['active'], 16) - int(r['pending'], 16) == 0x300
for bad in (b'', blob[:-1], bytes([blob[0] ^ 1]) + blob[1:]):
    try:
        audit(bad)
    except ValueError:
        pass
    else:
        raise AssertionError('Unverified original accepted')
print('PASS G1 queue:54 exact EU anchors; admission boolean, copied/compacted24-byte entries; no stable-address assumption')
