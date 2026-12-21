#!/usr/bin/env python3
"""Validate the single coverage ledger and regenerate its human-readable views.

Native review annotations are preserved by registration ID. Main/secondary
registrations are NOT counted as semantic effects or certified by carrier tests.
"""
import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ANNOTATIONS = ['semantic_status', 'effect_summary', 'required_capability_ids', 'native_validation_evidence', 'notes']
REG_FIELDS = ['registration_id', 'family', 'table_group', 'table_index', 'card_id', 'name',
              'slot0', 'slot1', 'slot2', 'slot3', 'slot4', 'secondary_handler'] + ANNOTATIONS
STATE_LABEL = {'LIVE_REPORTED': 'Provato: percorso riportato', 'IMPLEMENTED_LIVE_PENDING': 'Implementato, live da verificare',
               'BUG_OPEN': 'Difetto aperto / fix live da verificare', 'OPEN': 'Requisito aperto', 'STATIC_AUDITED': 'Infrastruttura verificata staticamente'}
FAMILIES = {'stats':'Statistiche', 'characteristics':'Caratteristiche', 'movement':'Movimenti', 'deck':'Deck',
            'selection':'Selezioni', 'control':'Controllo', 'position':'Posizione', 'counters':'Segnalini',
            'cost':'Costi', 'quota':'Quote', 'relations':'Relazioni Equip/Union', 'continuous':'Effetti continui',
            'restrictions':'Restrizioni e protezioni', 'modes':'Modalità', 'inputs':'Informazioni e casualità',
            'hand':'Mano', 'combat':'Combattimento', 'tokens':'Segnamostro', 'timing':'Tempi e durate',
            'summon':'Evocazioni', 'composition':'Composizioni', 'lp':'LP', 'chain':'Catena e negazioni',
            'events':'Eventi', 'replacement':'Sostituzioni', 'rules':'Regole', 'catalog':'Audit semantico',
            'infrastructure':'Infrastruttura'}

def require(condition, message):
    if not condition:
        raise ValueError(message)

def nested_values(obj):
    if isinstance(obj, dict):
        for val in obj.values(): yield from nested_values(val)
    elif isinstance(obj, list):
        for val in obj: yield from nested_values(val)
    else:
        yield obj

def validate(data):
    require(data['schema_version'] == 1, 'Unsupported coverage schema')
    require(set(data['states']) == set(STATE_LABEL), 'State dictionary and renderer disagree')
    caps = data['capabilities']
    ids = [c['id'] for c in caps]
    require(len(ids) == len(set(ids)), 'Duplicate capability ID')
    by_id = {c['id']: c for c in caps}
    for cap in caps:
        require(re.fullmatch(r'[a-z][a-z0-9_]*', cap['id']), 'Invalid capability ID')
        require(cap['state'] in STATE_LABEL, f'Unknown state: {cap["id"]}')
        if cap['state'] == 'STATIC_AUDITED':
            require(cap['kind'] == 'infrastructure', 'Static infrastructure status cannot certify an effect')
        require(cap['family'] in FAMILIES, f'Unknown family: {cap["id"]}')
        require(cap['label'] and cap['scope_limit'], f'Missing scope: {cap["id"]}')
        require(cap['kind'] in ('operation', 'composition', 'requirement', 'infrastructure'), 'Invalid capability kind')
        if cap['state'] in ('LIVE_REPORTED', 'BUG_OPEN'):
            require(any(e['kind'] == 'user_report' for e in cap['evidence']), f'No user evidence: {cap["id"]}')
        for ref in cap['source_refs']:
            require((ROOT / ref).is_file(), f'Missing source: {ref}')
        for ev in cap['evidence']:
            require(re.fullmatch('[a-f0-9]{64}', ev['prx_sha256']), 'Invalid artifact SHA')
            require(ev['report'], f'Missing evidence scope: {cap["id"]}')
            m = ROOT / ev['manifest']
            require(m.is_file(), f'Missing manifest: {m}')
            require(ev['prx_sha256'] in set(v for v in nested_values(json.loads(m.read_text())) if isinstance(v, str)),
                    f'Evidence SHA absent from manifest: {cap["id"]}')
            require((ROOT / ev['test_instructions']).is_file(), 'Missing evidence instructions')
    batch = data['current_batch']
    require(len(batch['cards']) == 13, 'Current bundle must contain exactly13 cards')
    require(len({c['card_id'] for c in batch['cards']}) == 13, 'Duplicate carrier in bundle')
    manifest = json.loads((ROOT / batch['manifest']).read_text())
    require(manifest['profile'] == batch['profile'] and manifest['prx_sha256'] == batch['prx_sha256'], 'Stale current batch identity')
    require(set(manifest['main_override_ids']) == {c['card_id'] for c in batch['cards']}, 'Carrier/manifest mismatch')
    for item in batch['cards']:
        require(item['capability_id'] in by_id, 'Bundle refers to unknown capability')
        cap = by_id[item['capability_id']]
        require(item['live_state'] in ('PENDING', 'PASSED', 'FAILED', 'PARTIAL'), 'Unknown live result')
        require(item['reason'] in ('KNOWN_DEFECT', 'NEW_BACKEND_OPERATION', 'REGRESSION', 'UNTESTED_CARRY_FORWARD'), 'Unknown bundle reason')
        if cap.get('retest_rule') == 'NON_RIPROPORRE_VARIANTI_DI_TIPO_GIA_COPERTO':
            require(item['reason'] == 'REGRESSION' and item.get('regression_reason'), 'Redundant Type-value probe: capability already covered; needs a concrete regression')
        if item['live_state'] == 'PENDING':
            if cap['state'] == 'LIVE_REPORTED':
                require(item['reason'] == 'REGRESSION' and item.get('regression_reason'), f'Repeated accepted test without defect: {cap["id"]}')
            elif item['reason'] == 'UNTESTED_CARRY_FORWARD':
                require(cap['state'] == 'IMPLEMENTED_LIVE_PENDING', 'Untested carry-forward must remain implemented/pending')
            elif item['reason'] == 'KNOWN_DEFECT':
                require(cap['state'] == 'BUG_OPEN', 'Known-defect slot must point to open defect')
            elif item['reason'] == 'NEW_BACKEND_OPERATION':
                require(cap['state'] == 'IMPLEMENTED_LIVE_PENDING', 'New slot must identify an implemented pending operation')
        else:
            require(item.get('user_report'), 'Live result requires the actual user report')
            require(any(e['kind'] == 'user_report' and e['prx_sha256'] == batch['prx_sha256'] and item['card_id'] in e['carrier_ids'] for e in cap['evidence']), 'Live result needs evidence for this exact PRX/carrier')
            if item['live_state'] == 'PASSED':
                require(cap['state'] == 'LIVE_REPORTED', 'Passed path must be retained in accepted ledger')
            else:
                require(cap['state'] == 'BUG_OPEN', 'Failed/partial result must keep the defect open')
    return by_id

def csv_text(fields, rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fields, lineterminator='\n')
    writer.writeheader(); writer.writerows(rows)
    return out.getvalue()

def esc(text):
    return str(text).replace('|', '\\|').replace('\n', ' ')

def source_link(cap):
    if cap['evidence']:
        e = cap['evidence'][-1]
        return f'[{e["profile"]}, {e["prx_sha256"][:8]}](../{e["manifest"]})'
    return 'Roadmap; nessuna prova live attribuita'

def generate(data):
    by_id = validate(data)
    native = list(csv.DictReader((ROOT / data['native_sources']['registrations']).open(newline='')))
    cards = json.loads((ROOT / data['native_sources']['cards']).read_text())['cards']
    old_path = ROOT / 'coverage/native_registration_review.csv'
    old = {}
    if old_path.exists():
        for row in csv.DictReader(old_path.open(newline='')):
            require(row['registration_id'] not in old, 'Duplicate native review registration')
            old[row['registration_id']] = row
    review, per_card = [], {}
    for row in native:
        rid = f'native-{row["family"]}-g{row["table_group"]}-i{row["table_index"]}'
        item = {'registration_id': rid, **{k: row[k] for k in REG_FIELDS if k in row}}
        prior = old.pop(rid, None)
        if prior:
            for key in REG_FIELDS[:12]:
                require(prior[key] == item[key], f'Native metadata changed under annotation: {rid}/{key}')
        for key in ANNOTATIONS:
            item[key] = prior[key] if prior else ('NOT_ASSESSED' if key == 'semantic_status' else '')
        require(item['semantic_status'] in ('NOT_ASSESSED', 'DESCRIBED', 'MAPPED_TO_CAPABILITIES'), 'Invalid semantic review state')
        needed = [x.strip() for x in item['required_capability_ids'].split(';') if x.strip()]
        require(all(x in by_id for x in needed), f'Unknown capability in native review: {rid}')
        if item['semantic_status'] != 'NOT_ASSESSED':
            require(item['effect_summary'].strip(), f'Missing native effect description: {rid}')
        if item['semantic_status'] == 'MAPPED_TO_CAPABILITIES':
            require(needed, f'Missing semantic mapping: {rid}')
        review.append(item); per_card.setdefault(int(row['card_id']), []).append(item)
    require(not old, 'Orphan native review annotations: source rows removed')
    require(set(per_card) == {c['card_id'] for c in cards}, 'Card inventory and registration inventory disagree')
    card_rows = []
    for c in sorted(cards, key=lambda c: c['card_id']):
        rows = per_card[c['card_id']]
        assessed = sum(r['semantic_status'] != 'NOT_ASSESSED' for r in rows)
        card_rows.append({'card_id': c['card_id'], 'name': c['name'], 'kind': c['kind'],
                          'main_groups': ';'.join(map(str, c['main_groups'])),
                          'secondary_groups': ';'.join(map(str, c['secondary_groups'])),
                          'registration_count': len(rows), 'described_registration_count': assessed,
                          'native_effect_coverage': 'NOT_CERTIFIED'})
    outputs = {'coverage/native_registration_review.csv': csv_text(REG_FIELDS, review),
               'coverage/native_card_catalog.csv': csv_text(list(card_rows[0]), card_rows)}
    counts = Counter(c['state'] for c in data['capabilities'])
    head = ['# Registro di copertura degli effetti', '', '> Generato da `coverage/registry.json`: modificare il registro, poi `make coverage`.', '',
            '[Conteggio delle primitive universali](UNIVERSAL_PRIMITIVES.md) · [Primitive mancanti](MISSING_PRIMITIVES.md).',
            'Questo registro conserva evidenze, varianti e requisiti: le sue righe NON sono primitive universali.',
            'Conferma live = percorso riferito dall’utente sul relativo artifact; non prova di tutti i casi limite.',
            'Un probe custom su una carta NON certifica l’effetto originale di quella carta.', '',
            '| Stato | Voci registrate |', '|---|---:|']
    head += [f'| {STATE_LABEL[s]} | {counts[s]} |' for s in STATE_LABEL]
    head += ['', 'I conteggi mescolano operazioni, composizioni, infrastruttura e requisiti: **non sono una percentuale di completamento né un numero di primitive residue**.', '',
             '[Bundle corrente](CURRENT_TEST_BATCH.md) · [Lacune concrete](REMAINING_EFFECTS.md) · [Regole e catalogo nativo](../coverage/README.md)', '']
    for fam in sorted(FAMILIES, key=lambda x: FAMILIES[x]):
        subset = [c for c in data['capabilities'] if c['family'] == fam]
        if not subset: continue
        head += [f'## {FAMILIES[fam]}', '', '| ID stabile | Capacità | Tipo di voce | Stato | Evidenza | Limite della verifica |', '|---|---|---|---|---|---|']
        for cap in subset:
            head.append(f'| `{cap["id"]}` | {esc(cap["label"])} | {cap["kind"]} | {STATE_LABEL[cap["state"]]} | {source_link(cap)} | {esc(cap["scope_limit"])} |')
        head.append('')
    outputs['docs/COVERAGE_REGISTER.md'] = '\n'.join(head).rstrip()+'\n'
    remaining = ['# Lacune e verifiche ancora aperte', '', '> Vista generata dal registro; non riaprire automaticamente intere famiglie già provate.', '',
                 '## Difetti noti', '', '| Capacità | Stato preciso |', '|---|---|']
    remaining += [f'| {esc(c["label"])} | {esc(c["scope_limit"])} |' for c in data['capabilities'] if c['state']=='BUG_OPEN']
    remaining += ['', '## Implementato ma non confermato live', '', '| Capacità | Nota |', '|---|---|']
    remaining += [f'| {esc(c["label"])} | {esc(c["scope_limit"])} |' for c in data['capabilities'] if c['state']=='IMPLEMENTED_LIVE_PENDING']
    remaining += ['', '## Requisiti mancanti o da generalizzare', '', 'Ogni riga è un requisito, potenzialmente composto da più primitive. Non è un test pronto.', '', '| ID | Requisito |', '|---|---|']
    remaining += [f'| `{c["id"]}` | {esc(c["label"])} |' for c in data['capabilities'] if c['state']=='OPEN']
    remaining += ['', '## Inventario nativo accessorio (escluso dal conteggio delle primitive)', '',
                  f'{len(cards)} carte mappate, {len(review)} registrazioni native: {sum(r["semantic_status"]!="NOT_ASSESSED" for r in review)} descritte semanticamente.',
                  'Registrazioni e singoli effetti non sono in rapporto uno a uno. Il catalogo non comprende automaticamente ogni carta del database.',
                  'La revisione semantica è in [native_registration_review.csv](../coverage/native_registration_review.csv).', '']
    outputs['docs/REMAINING_EFFECTS.md'] = '\n'.join(remaining)
    batch = data['current_batch']; name = {c['card_id']: c['name'] for c in cards}
    current = ['# Bundle di test corrente', '', f'Profilo: `{batch["profile"]}`.', f'PRX SHA256: `{batch["prx_sha256"]}`.', '']
    if batch.get('work_status', '').startswith('FROZEN_BY_USER'):
        current += [f'**Risultati congelati al {batch.get("results_date", data["updated"])}. Lavoro in pausa: nessun nuovo probe o fix applicato.**', '']
    current += [f'[Istruzioni complete e risultati attesi](../{batch["instructions"]})', '']
    if batch.get('freeze_report'):
        current += [f'[Resoconto della sessione congelata](../{batch["freeze_report"]})', '']
    current += ['| Carta | Capacità del registro | Stato attuale | Risultato / punto aperto |', '|---|---|---|---|']
    result_labels = {'PENDING': 'Non testato', 'PASSED': 'Confermato', 'PARTIAL': 'Parziale / da chiarire', 'FAILED': 'Fallito'}
    for c in batch['cards']:
        cap = by_id[c['capability_id']]
        note = c.get('result_note', c.get('user_report', 'Nessun risultato riportato.'))
        current.append(f'| {c["card_id"]} — {esc(name[c["card_id"]])} | `{cap["id"]}` — {esc(cap["label"])} | **{result_labels[c["live_state"]]}** | {esc(note)} |')
    results = Counter(c['live_state'] for c in batch['cards'])
    current += ['', f'Tredici carte: **{results["PASSED"]} confermati, {results["PARTIAL"]} parziali, {results["FAILED"]} falliti, {results["PENDING"]} non testati**.',
                'Gli esiti si riferiscono ai percorsi riportati; nessuna conferma automatica dei rami negativi o delle durate non descritti.',
                'I motivi iniziali di inclusione e le parole originali dell’utente restano in coverage/registry.json; non sono lo stato attuale del test.',
                'Il cambio Tipo già verificato con Drago non deve essere riproposto con un altro Tipo. Nessun nuovo test LP.', '']
    outputs['docs/CURRENT_TEST_BATCH.md'] = '\n'.join(current)
    return outputs

def main():
    p = argparse.ArgumentParser(description=__doc__); p.add_argument('--check', action='store_true'); args = p.parse_args()
    data = json.loads((ROOT/'coverage/registry.json').read_text())
    outputs = generate(data)
    from primitive_coverage import generate as generate_primitives
    primitives = json.loads((ROOT/'coverage/primitives.json').read_text())
    outputs.update(generate_primitives(primitives, data, ROOT))
    stale=[]
    for path, content in outputs.items():
        target=ROOT/path
        if args.check:
            if not target.exists() or target.read_text()!=content: stale.append(path)
        else:
            tmp=target.with_name(target.name+'.tmp');tmp.write_text(content);tmp.replace(target)
    require(not stale, 'Stale coverage outputs: '+', '.join(stale))
    print(f'Coverage {"check" if args.check else "update"} OK: {len(data["capabilities"])} ledger entries;13 current carriers; native metadata and annotations validated.')

if __name__ == '__main__':
    try: main()
    except (ValueError, KeyError, json.JSONDecodeError) as e: raise SystemExit(str(e))
