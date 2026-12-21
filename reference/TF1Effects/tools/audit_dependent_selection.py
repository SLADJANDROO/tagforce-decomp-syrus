#!/usr/bin/env python3
"""Audit pristine EU lowering used by the authoring protocol adapters."""
import hashlib,json,struct,sys
from pathlib import Path
from audit_offfield_probe import parse_loads,va_to_file
root=Path(__file__).resolve().parent.parent
spec=json.loads((root/'research/dependent_selection_abi.json').read_text())
raw=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(raw).hexdigest()==spec['original_sha256']
loads=parse_loads(raw)
for address,word in spec['anchors'].items():
 assert struct.unpack_from('<I',raw,va_to_file(loads,int(address,16)))[0]==int(word,16),address
print(f"Dependent selection existing EU reader/selector audit PASS: {len(spec['anchors'])} pinned words; LIVE PENDING")
