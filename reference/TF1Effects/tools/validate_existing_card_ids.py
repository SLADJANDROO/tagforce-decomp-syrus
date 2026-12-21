#!/usr/bin/env python3
"""Validate literal authoring registrations against original EU main groups.

This verifies identity and dispatch metadata, not native semantic coverage.
The legacy Spell macro retains its stricter single-group Spell-only contract.
"""
import argparse
import re
from pathlib import Path
from audit_all_card_registrations import inventory
from validate_existing_spell_ids import validate as validate_spells

ROOT = Path(__file__).resolve().parent.parent


def validate(files=None, source=None):
    mapping = {c['card_id']: c for c in inventory(source or ROOT / 'research/effect_map_tf1_eu.csv')}
    files = list(files if files is not None else sorted((ROOT / 'src/cards').glob('card_*.c')))
    if not files:
        raise ValueError('No card sources')
    for path in files:
        path = Path(path)
        match = re.fullmatch(r'card_([0-9]+)\.c', path.name)
        if not match:
            raise ValueError(f'Invalid source name: {path.name}')
        cid = int(match[1])
        card = mapping.get(cid)
        if card is None or card['kind'] == 'UNKNOWN' or not card['main_groups']:
            raise ValueError(f'{path.name}: unknown identity/kind or missing original main groups')
        text = path.read_text()
        text = re.sub(r'/\*.*?\*/|//[^\n]*', '', text, flags=re.S)
        if re.search(r'\bTF1_SPELL_REGISTER\s*\(', text):
            validate_spells([path])
            ids = re.findall(r'\bTF1_SPELL_REGISTER\s*\(\s*(\d+)\s*,', text)
            if ids != [str(cid)]:
                raise ValueError(f'{path.name}: registration ID mismatch or duplicate')
            continue
        regs = re.findall(r'\bTF1_CARD_REGISTER_PROGRAMS(?:_WITH_ROUTES)?\s*\(\s*(\d+)\s*,', text)
        programs = re.findall(r'\bTF1_CARD_PROGRAM\s*\(\s*(\d+)\s*,\s*([A-Za-z_]\w*)\s*,\s*([A-Za-z_]\w*|\d+)\s*,', text)
        calls = len(re.findall(r'\bTF1_CARD_PROGRAM\s*\(', text))
        if regs != [str(cid)] or not programs or calls != len(programs):
            raise ValueError(f'{path.name}: use one registration and literal original ID/groups')
        if re.search(r'\bTF1_CARD_TARGETS_OFFFIELD\s*\(', text) and not re.search(
                r'\bTF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES\s*\(', text):
            raise ValueError(f'{path.name}: off-field programs require contextual routes')
        groups = set()
        for program_id, key, group in programs:
            if group == f'TF1_CARD_ORIGINAL_GROUP_{cid}' and len(card['main_groups']) == 1:
                group = card['main_groups'][0]
            elif group.isdigit():
                group = int(group)
            else:
                raise ValueError(f'{path.name}: group must be literal or unique original-group constant')
            if int(program_id) != cid or group not in card['main_groups'] or group in groups:
                raise ValueError(f'{path.name}: mismatched ID, absent or duplicate original group ({key})')
            groups.add(group)
    return len(files)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files', nargs='*', type=Path)
    args = parser.parse_args()
    try:
        count = validate(args.files or None)
    except (OSError, ValueError) as exc:
        parser.exit(1, f'Existing-card registration gate FAILED: {exc}\n')
    print(f'Existing-card registration gate OK: {count} sources')


if __name__ == '__main__':
    main()
