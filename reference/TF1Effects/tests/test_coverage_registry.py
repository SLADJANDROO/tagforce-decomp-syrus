#!/usr/bin/env python3
"""Protect accepted tests and native annotations against accidental data loss."""
import copy
import csv
import importlib.util
import io
import json
import tempfile
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
spec=importlib.util.spec_from_file_location('coverage_registry',ROOT/'tools/update_coverage.py')
m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
data=json.loads((ROOT/'coverage/registry.json').read_text())
for mutation in ('duplicate','repeat_live','unknown_capability','unsupported_live_claim','redundant_type_probe'):
    bad=copy.deepcopy(data)
    if mutation=='duplicate':bad['capabilities'].append(copy.deepcopy(bad['capabilities'][0]))
    elif mutation=='repeat_live':bad['current_batch']['cards'][0]['capability_id']='source_attribute_choice'
    elif mutation=='unknown_capability':bad['current_batch']['cards'][0]['capability_id']='does_not_exist'
    elif mutation=='redundant_type_probe':
        bad['current_batch']['cards'][0].update(capability_id='arbitrary_type',reason='NEW_BACKEND_OPERATION')
    else:
        item=bad['current_batch']['cards'][0]
        item.update(live_state='PASSED',user_report='No actual evidence')
        cap=next(c for c in bad['capabilities'] if c['id']==item['capability_id'])
        cap['evidence']=[e for e in cap['evidence'] if e['prx_sha256']!=bad['current_batch']['prx_sha256']]
    try:m.validate(bad)
    except ValueError:pass
    else:raise AssertionError('Invalid ledger accepted: '+mutation)
assert m.generate(data)==m.generate(data), 'Non-deterministic generated views'
with tempfile.TemporaryDirectory(prefix='tf1-coverage-') as tmp:
    root=Path(tmp)
    for dirname in ('release','docs','research','src','include','probes'):(root/dirname).symlink_to(ROOT/dirname,target_is_directory=True)
    (root/'coverage').mkdir()
    rows=list(csv.DictReader((ROOT/'coverage/native_registration_review.csv').open(newline='')))
    annotation='TEST ONLY: comma, newline\nUnicode: capacità; no real semantic claim'
    rows[0].update(semantic_status='DESCRIBED',effect_summary=annotation,notes='Preserve this exact annotation')
    (root/'coverage/native_registration_review.csv').write_text(m.csv_text(m.REG_FIELDS,rows))
    m.ROOT=root
    try:outputs=m.generate(data)
    finally:m.ROOT=ROOT
    regenerated=list(csv.DictReader(io.StringIO(outputs['coverage/native_registration_review.csv'])))
    assert regenerated[0]['effect_summary']==annotation
    assert regenerated[0]['notes']=='Preserve this exact annotation'
    assert len(regenerated)==2551
print('Coverage safeguards PASS: duplicate IDs, repeat of accepted path, unknown references, unsubstantiated live result, deterministic output and annotation preservation.')

# The primitive count depends on contracts, never the number of evidence cases.
import sys
sys.path.insert(0, str(ROOT/'tools'))
import primitive_coverage as primitives
catalog=json.loads((ROOT/'coverage/primitives.json').read_text())
mapping=primitives.validate(catalog,data,ROOT)
assert len(mapping)==13
batch_manifest=json.loads((ROOT/data["current_batch"]["manifest"]).read_text())
assert len(set(mapping.values()))==batch_manifest["primitive_count"]
for mutation in ('duplicate','state','evidence','source','contract','unmapped_probe'):
    bad=copy.deepcopy(catalog)
    if mutation=='duplicate':bad['primitives'].append(copy.deepcopy(bad['primitives'][0]))
    elif mutation=='state':bad['primitives'][0]['implementation']='LIVE_REPORTED'
    elif mutation=='evidence':bad['primitives'][0]['evidence_ids'].append('not_an_evidence')
    elif mutation=='source':bad['primitives'][0]['source_refs'].append('missing_source.h')
    elif mutation=='contract':bad['primitives'][0]['implementation']='PARTIAL'
    else:
        for p in bad['primitives']:
            p['evidence_ids']=[e for e in p['evidence_ids'] if e!=data['current_batch']['cards'][0]['capability_id']]
    try:primitives.validate(bad,data,ROOT)
    except ValueError:pass
    else:raise AssertionError('Invalid primitive catalog accepted: '+mutation)
views=primitives.generate(catalog,data,ROOT)
summary=json.loads(views['coverage/primitive_summary.json'])
extra_evidence=copy.deepcopy(data)
extra=copy.deepcopy(extra_evidence['capabilities'][0]);extra['id']='draw_another_quantity'
extra_evidence['capabilities'].append(extra)
extra_catalog=copy.deepcopy(catalog)
next(p for p in extra_catalog['primitives'] if p['id']=='draw')['evidence_ids'].append(extra['id'])
extra_summary=json.loads(primitives.generate(extra_catalog,extra_evidence,ROOT)['coverage/primitive_summary.json'])
assert summary==extra_summary, 'A quantity/evidence variant changed the primitive count'
assert 'live status inferred' in summary['validation']
assert primitives.generate(catalog,data,ROOT)==views
print('Primitive safeguards PASS: contracts, references, batch mapping, separate validation axis and count independent of evidence variants.')
