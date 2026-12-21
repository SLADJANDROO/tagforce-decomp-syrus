#!/usr/bin/env python3
"""Emit unique original main-effect group macros for known existing Spells.

There is deliberately NO default for IDs with multiple/unknown groups: their
native effect routing is not safely expressible by one four-phase registration.
"""
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "research/effect_map_tf1_eu.csv"
DST = ROOT / "build/tf1_spell_groups.inc"

def generate():
    groups = defaultdict(set)
    known = set()
    with SRC.open(encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if row["kind"] != "13":
                continue
            cid = int(row["card_id"])
            known.add(cid)
            if row["main_group"].strip():
                group = int(row["main_group"])
                if group not in (0, 1, 2, 3):
                    raise ValueError(f"Unsupported native main group {group}: Card {cid}")
                groups[cid].add(group)
    ready = {cid: next(iter(x)) for cid, x in groups.items() if len(x) == 1}
    lines = ["/* GENERATED from TF1 EU original-effect research map. Do not edit. */",
             "#ifndef TF1_SPELL_GROUPS_GENERATED_H",
             "#define TF1_SPELL_GROUPS_GENERATED_H"]
    for cid, group in sorted(ready.items()):
        lines.append(f"#define TF1_SPELL_ORIGINAL_GROUP_{cid} {group}")
    lines += ["#endif", ""]
    DST.parent.mkdir(exist_ok=True)
    content = "\n".join(lines)
    if not DST.exists() or DST.read_text() != content:
        DST.write_text(content)
    print(f"Original Spell group map: {len(ready)} unambiguous; "
          f"{sum(len(x)>1 for x in groups.values())} multiple; "
          f"{len(known)-len(groups)} no primary")
    return ready

if __name__ == "__main__":
    generate()
