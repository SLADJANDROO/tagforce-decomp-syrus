#!/usr/bin/env python3
from pathlib import Path
import tempfile,subprocess,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'tools'))
from compare_5g10_64_summon import samples,compare
with tempfile.TemporaryDirectory() as td:
    a=Path(td)/'a';b=Path(td)/'b';c=Path(td)/'c'
    a.write_text('[TF1SUM] id=6313 source=4609 flags=123 payload=0 op0=0\n')
    b.write_text('[TF1SUM] id=6313 source=4609 flags=124 payload=3 op0=0\n')
    c.write_text('[TF1SUM] id=6612 source=4609 flags=123 payload=0 op0=0\n')
    r=compare(samples(a),samples(b));assert r['fields']['flags']['different']
    assert not r['fields']['source']['different']
    assert 'warning' in compare(samples(a),samples(c))
    assert 'warning' in compare([],samples(b))
    assert not 'method' in str(r['fields'])
print('PASS TF1SUM comparison: raw value changes only, no speculative method inference')
