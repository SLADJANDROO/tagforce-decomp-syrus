#!/usr/bin/env python3
"""Verify 5G10.67 Codex handoff content without PSPDEV, network or a game ISO."""
import hashlib, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
repo=ROOT/'originals'
manifest=json.loads((repo/'ORIGINAL_MODULE_SHA256.json').read_text())
assert len([x for x in manifest if x.endswith('.prx')])==22
for rel,data in manifest.items():
    path=repo/rel
    assert path.is_file(), f'missing reference: {path}'
    assert path.stat().st_size==data['size'], f'wrong size: {path}'
    assert hashlib.sha256(path.read_bytes()).hexdigest()==data['sha256'],f'hash mismatch: {path}'
expected='6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91'
assert manifest['gmodule/libduel_eng.prx']['sha256']==expected
assert (ROOT/'Makefile').is_file() and (ROOT/'Makefile.psp').is_file()
assert (ROOT/'AGENTS.md').is_file()
for name in ('hero-avian','hero-burstinatrix','hero-clayman','hero-sparkman','hero-wildheart'):
    here=ROOT/'examples/5G10_67_scoped_observers/cards'/name
    for filename in ('card.toml','effect.lua'):
        assert (here/filename).is_file(),f'missing {here/filename}'
assert (ROOT/'tests/test_5g10_67_scoped.py').is_file()
archive=repo/'USER_SUPPLIED_ORIGINAL_SELECTION.zip'
if archive.exists():
    meta=json.loads((repo/'ORIGINAL_SOURCE_INFO.json').read_text())
    with archive.open('rb') as handle:
        actual=hashlib.file_digest(handle,'sha256').hexdigest()
    assert actual==meta['original_zip_sha256'], 'corrupt or changed original full archive'
    print('PASS: complete private original archive SHA256')
else:
    print('INFO: lighter DEV handoff; full original archive not bundled (22 PRX present)')
print(f'PASS Codex handoff: {len(manifest)} original PRX+database resources, 5 HERO fixtures, Makefile root and docs')
