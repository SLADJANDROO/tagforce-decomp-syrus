#!/usr/bin/env python3
"""Generate read-only guard against replacing vanilla G1 native callbacks."""
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
ids=sorted({int(r['card_id']) for r in csv.DictReader((ROOT/'coverage/native_registration_review.csv').open())
            if r['family']=='main' and r['table_group']=='1'})
assert len(ids)==455,(len(ids),'unexpected native G1 register count')
p=ROOT/'build/tf1_original_g1_ids.inc'
text='/* Original vanilla G1 IDs: generated, NEVER authored subscriptions. */\n'+''.join(f'    {id}u,\n' for id in ids)
if not p.exists() or p.read_text()!=text:p.write_text(text)
print(f'Native G1 guard: {len(ids)} original IDs')
