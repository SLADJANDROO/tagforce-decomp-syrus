#!/usr/bin/env python3
"""Pin pristine EU instructions and temporary bridge site geometry."""
import sys,json,hashlib,struct
from pathlib import Path
from audit_offfield_probe import parse_loads,va_to_file
r=Path(__file__).resolve().parent.parent
d=json.loads((r/'research/advanced_backend_abi.json').read_text());b=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(b).hexdigest()==d['original_sha256']
current=json.loads((r/'research/advanced_battle_templates.json').read_text())
assert current['templates']==d['templates']
assert current['historical_source_sha256']==d['historical_source_sha256']
loads=parse_loads(b)
for a,w in d['anchors'].items():assert struct.unpack_from('<I',b,va_to_file(loads,int(a,16)))[0]==int(w,16),a
sites=set()
for t in d['templates']:
 site=t['site'];assert site not in sites and site+4 not in sites;sites|={site,site+4}
 assert struct.unpack_from('<II',b,va_to_file(loads,site))==tuple(t['expected'])
 for offset,kind in t['relocations']:
  w=t['words'][offset//4]
  assert (kind==4 and w>>26 in (2,3)) or (kind==5 and w>>26==15) or (kind==6 and w>>26 in (9,35))
print(f'Advanced backend original EU audit PASS: {len(d["anchors"])} anchors,15 nonoverlapping temporary-only sites; NO passive installer; LIVE PENDING')
