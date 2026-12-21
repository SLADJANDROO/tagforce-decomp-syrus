"""Normalized implementation contracts; evidence rows never determine the count."""
import json
import re
from collections import Counter

STATES = {'PRESENT': 'Disponibile nel contratto dichiarato',
          'PARTIAL': 'Esistente, da completare', 'ABSENT': 'Assente'}


def validate(data, evidence, root):
    def require(ok, message):
        if not ok:
            raise ValueError(message)
    require(data['schema_version'] == 1, 'Unsupported primitive schema')
    require(set(data['states']) == set(STATES), 'Invalid primitive states')
    primitives = data['primitives']
    ids = [p['id'] for p in primitives]
    require(len(ids) == len(set(ids)), 'Duplicate primitive ID')
    evidence_ids = {c['id'] for c in evidence['capabilities']}
    for p in primitives:
        require(re.fullmatch(r'[a-z][a-z0-9_]*', p['id']), 'Invalid primitive ID')
        require(p['implementation'] in STATES, 'Unknown primitive state')
        require(p['label'] and p['contract'] and p['available_today'], 'Missing primitive contract')
        require(bool(p['missing_to_close']) == (p['implementation'] != 'PRESENT'),
                'Primitive status must match missing implementation work')
        require(set(p['evidence_ids']) <= evidence_ids, 'Unknown primitive evidence')
        require(all((root / ref).is_file() for ref in p['source_refs']), 'Missing primitive source')
        require(p['source_refs'] or p['implementation'] == 'ABSENT', 'Implemented primitive needs source')
    mapping = {}
    for item in evidence['current_batch']['cards']:
        matches = [p['id'] for p in primitives if item['capability_id'] in p['evidence_ids']]
        require(len(matches) == 1, 'Current probe must map to one normalized primitive')
        mapping[str(item['card_id'])] = matches[0]
    return mapping


def generate(data, evidence, root):
    mapping = validate(data, evidence, root)
    primitives = data['primitives']
    counts = Counter(p['implementation'] for p in primitives)
    remaining = counts['ABSENT'] + counts['PARTIAL']
    esc = lambda s: str(s).replace('|', '\\|').replace('\n', ' ')
    intro = [f"> Generato da `coverage/primitives.json`; perimetro `{data['taxonomy_version']}`.", '',
             f"**{len(primitives)} primitive censite: {counts['ABSENT']} assenti, {counts['PARTIAL']} da completare, {counts['PRESENT']} disponibili nel contratto dichiarato.**",
             f"Restano **{remaining} voci da chiudere** nell’implementazione: non sono {remaining} primitive interamente assenti.", '',
             data['scope'], '',
             'Il numero conta contratti operativi, non carte, effetti originali, callback o test. '
             'Pescare 1 e pescare 3 sono una sola primitiva `draw(N, giocatore)`. '
             'Una composizione di operazioni non aggiunge una nuova primitiva per ogni carta.', '',
             '**Implementazione e verifica nel gioco sono due assi separati.** '
             'Una prova riuscita su un ramo non chiude tutte le estensioni del contratto; '
             'un contratto disponibile non implica una conferma live. Per esempio il danno da effetto '
             'ha verifiche locali, senza conferma live attribuita. '
             'Le evidenze e i loro limiti restano nel [registro storico](COVERAGE_REGISTER.md).', '']
    all_rows = ['# Primitive universali: catalogo operativo', ''] + intro
    all_rows += ['## Regole di conteggio', ''] + ['- '+r for r in data['counting_rules']]
    all_rows += ['', '## Contratti', '', '| ID | Primitiva | Implementazione | Parametri |', '|---|---|---|---|']
    for p in primitives:
        all_rows.append(f"| [{p['id']}](#{p['id']}) | {esc(p['label'])} | {STATES[p['implementation']]} | {esc(', '.join(p['parameters']))} |")
    defect_count = sum(c['reason']=='KNOWN_DEFECT' for c in evidence['current_batch']['cards'])
    extension_count = len(evidence['current_batch']['cards']) - defect_count
    all_rows += ['', '## Bundle corrente: conteggio normalizzato', '',
                 f"Le 13 carte esercitano **{len(set(mapping.values()))} primitive distinte**. "
                 f'{extension_count} percorsi verificano estensioni implementate; {defect_count} mantengono difetti aperti. '
                 'Il numero di slot non è il numero di primitive introdotte da zero.', '', '| Carta portante | Primitiva |', '|---|---|']
    all_rows += [f'| {card} | `{pid}` |' for card, pid in mapping.items()]
    all_rows += ['', '[Risultati attesi del bundle](CURRENT_TEST_BATCH.md). Nessuna ricompilazione causata dal catalogo.', '']
    for p in primitives:
        all_rows += [f"<a id=\"{p['id']}\"></a>", f"### {p['label']} (`{p['id']}`)", '',
                     f"**{STATES[p['implementation']]}**. {p['contract']}", '',
                     '**Disponibile:** '+p['available_today'], '',
                     '**Da implementare/completare:** '+(p['missing_to_close'] or 'Nessuna estensione richiesta dal contratto attuale.'), '',
                     '**Fonti:** '+(', '.join(f'[{r}](../{r})' for r in p['source_refs']) or 'Adapter autonomo assente.'), '',
                     '**Evidenze / requisiti collegati:** '+(', '.join('`'+e+'`' for e in p['evidence_ids']) or 'Nessuna conferma live attribuita nel registro.'), '']
    missing = ['# Primitive mancanti e incomplete', ''] + intro
    for state in ('ABSENT', 'PARTIAL'):
        missing += [f"## {STATES[state]}: {counts[state]}", '', '| Primitiva | Lavoro necessario |', '|---|---|']
        missing += [f"| [{esc(p['label'])}](UNIVERSAL_PRIMITIVES.md#{p['id']}) | {esc(p['missing_to_close'])} |"
                    for p in primitives if p['implementation'] == state]
        missing.append('')
    missing += ['Una variante di quantità/filtro o un caso già riuscito non diventa un nuovo test. '
                'I prossimi bundle devono indicare quale lacuna concreta chiudono, mantenendo solo i difetti ancora aperti.', '']
    summary = {'taxonomy_version': data['taxonomy_version'], 'total': len(primitives),
               'implementation_counts': dict(counts), 'remaining_implementation': remaining,
               'current_batch_primitive_count': len(set(mapping.values())), 'current_batch_mapping': mapping,
               'validation': 'Independent evidence in coverage/registry.json; no live status inferred.'}
    return {'docs/UNIVERSAL_PRIMITIVES.md': '\n'.join(all_rows),
            'docs/MISSING_PRIMITIVES.md': '\n'.join(missing),
            'coverage/primitive_summary.json': json.dumps(summary, ensure_ascii=False, indent=2)+'\n'}
