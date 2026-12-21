#!/usr/bin/env python3
"""Audit custom card IDs/passwords against original EU TF1 CardInfo EHP data.

Usage:
    python3 tools/check_vanilla_custom_ids.py /path/to/original_game_files.zip cards

The ZIP must contain duelsys/cardinfo_{eng,ita,fra,ger,spa,jpn}.ehp.
No original game data is modified or distributed by this script.
"""
import sys
import csv
import struct
import zipfile
from pathlib import Path
import tomllib

LANGUAGES = ('eng', 'ita', 'fra', 'ger', 'spa', 'jpn')
BASE_ID = 4000

def original_tables(blob: bytes):
    if blob[:4] != b'EHP\x03':
        raise ValueError('Not a TF1 EHP03 archive')
    n = struct.unpack_from('<I', blob, 12)[0]
    if n < 8 or n > 32:
        raise ValueError('Invalid EHP directory')
    result = {}
    for i in range(n):
        name_off, data_off = struct.unpack_from('<II', blob, 16 + i * 8)
        end = blob.find(b'\0', name_off)
        if end < 0 or data_off > len(blob):
            raise ValueError('Bad EHP entry')
        name = blob[name_off:end].decode('ascii')
        following = struct.unpack_from('<II', blob, 16 + (i + 1) * 8)[1] if i + 1 < n else len(blob)
        if following < data_off or following > len(blob):
            raise ValueError('Bad EHP payload boundaries')
        result[name] = blob[data_off:following]
    if len(result['CARD_IntID.bin']) < 2958 * 2 or len(result['CARD_Pass.bin']) < 2480 * 4:
        raise ValueError('Original CardInfo members are truncated')
    return result

def check(archive: Path, cards_dir: Path):
    # Derived from the native original registry, not a handwritten HERO list.
    group_csv = Path(__file__).resolve().parents[1] / 'coverage/native_registration_review.csv'
    with group_csv.open(newline='', encoding='utf-8') as f:
        g1 = {int(row['card_id']) for row in csv.DictReader(f)
              if row['family']=='main' and row['table_group']=='1'}
    if len(g1) != 455:
        raise ValueError('Original native G1 registry audit is missing or inconsistent')
    cards = []
    for file in sorted(cards_dir.glob('*/card.toml')):
        with file.open('rb') as fd:
            data = tomllib.load(fd)
        card_id = data['id']
        if type(card_id) is not int or not 4000 <= card_id <= 6957:
            raise ValueError(f'{file}: invalid id')
        if file.parent.name.isdecimal() and str(card_id)!=file.parent.name:
            raise ValueError(f'{file}: legacy numeric folder does not match TOML id')
        vanilla = data.get('mode')=='vanilla_effect'
        if vanilla:
            if set(data)!={'id','mode','schema_version'}:
                raise ValueError(f'{file}: vanilla mode cannot redefine card metadata')
            cards.append((card_id, None))
        else:
            password = data.get('password', '')
            if not isinstance(password, str) or len(password)!=8 or not password.isdecimal():
                raise ValueError(f'{file}: missing or invalid custom password')
            cards.append((card_id, int(password)))
    if not cards:
        raise ValueError('No cards/*/card.toml files found')
    errors=[]
    ids = [card[0] for card in cards]
    pwds=[card[1] for card in cards]
    if len(ids) != len(set(ids)) or len([p for p in pwds if p is not None]) != len(set(p for p in pwds if p is not None)):
        errors.append('Duplicate card ID/password')
    with zipfile.ZipFile(archive) as z:
        for lang in LANGUAGES:
            tables = original_tables(z.read(f'duelsys/cardinfo_{lang}.ehp'))
            raw_ids = tables['CARD_IntID.bin']; raw_pwds = tables['CARD_Pass.bin']
            existing_passwords = {struct.unpack_from('<I', raw_pwds, pos)[0] for pos in range(0, 2480*4, 4)}
            for id, password in cards:
                if not BASE_ID <= id < BASE_ID + 2958:
                    errors.append(f'{lang}: ID {id} outside native CardInfo map')
                    continue
                slot = struct.unpack_from('<H', raw_ids, (id - BASE_ID)*2)[0]
                if password is None:
                    if not slot:
                        errors.append(f'{lang}: original effect-only ID {id} does not exist')
                    else:
                        prop2=struct.unpack_from('<I',tables['CARD_Prop.bin'],slot*8+4)[0]
                        kind=prop2 & 15
                        if kind not in (0,1) or id in g1:
                            errors.append(f'{lang}: original effect-only ID {id} must be Normal/Effect with NO native G1')
                else:
                    if slot:
                        errors.append(f'{lang}: ID {id} ALREADY OCCUPIED (vanilla internal slot {slot})')
                    if password in existing_passwords:
                        errors.append(f'{lang}: password {password:08d} already used by vanilla')
    if errors:
        for error in errors:
            print('ERROR:', error, file=sys.stderr)
        return 1
    for id, password in cards:
        if password is None:
            print(f'OK: original ID {id} has no native G1 collision in all six original EU locales')
        else:
            print(f'OK: custom ID {id}, password {password:08d} free in all six original EU locales')
    return 0

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('Usage: python3 tools/check_vanilla_custom_ids.py original_game_files.zip cards_dir')
    try:
        sys.exit(check(Path(sys.argv[1]), Path(sys.argv[2])))
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as error:
        sys.exit(f'ERROR: {error}')
