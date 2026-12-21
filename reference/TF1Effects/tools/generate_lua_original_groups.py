#!/usr/bin/env python3
"""Unique existing TF1 EU main-effect group IDs; never guess ambiguous cards."""
from pathlib import Path
from audit_all_card_registrations import inventory
root = Path(__file__).resolve().parents[1]
entries=[]
for row in inventory(root/'research/effect_map_tf1_eu.csv'):
    if row['kind'] == 'UNKNOWN' or len(row['main_groups']) != 1: continue
    cid=int(row['card_id']); group=int(row['main_groups'][0])
    if not 0 < cid <= 65535 or not 0 <= group <= 3: continue
    entries.append((cid,group))
entries.sort()
out = root/'build/tf1_lua_original_groups.inc'
content='/* 5G3 generated unique ORIGINAL groups (no semantic guarantee). */\n' + ''.join('    {%du, %du},\n'%e for e in entries)
if not out.exists() or out.read_text()!=content: out.write_text(content)
print('5G3 original unique native groups:',len(entries))
