#!/usr/bin/env python3
"""Fail closed if a PSP card_XXXX.c would patch an unverified existing Spell.

The supplied research CSV inventories only known effect-bearing cards. IDs not
in that reference must be reviewed manually rather than silently treated as
existing cards. This is a source gate, NOT evidence of full runtime coverage.
"""
import csv
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "research/effect_map_tf1_eu.csv"
SOURCES = ROOT / "src/cards"


def validate(files=None):
    known_spell_ids = set()
    known_non_spell_ids = set()
    original_groups = defaultdict(set)
    with MAP.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            try:
                cid = int(row["card_id"])
            except (ValueError, TypeError):
                continue
            (known_spell_ids if row["kind"] == "13" else known_non_spell_ids).add(cid)
            if row["kind"] == "13" and row["main_group"].strip():
                original_groups[cid].add(int(row["main_group"]))
    if known_spell_ids & known_non_spell_ids:
        raise ValueError("Source map has conflicting card kinds")
    if files is None:
        files = sorted(SOURCES.glob("card_*.c"))
    n = 0
    for path in files:
        name = Path(path).name
        value = name.removeprefix("card_").removesuffix(".c")
        if not name.startswith("card_") or not name.endswith(".c") or not value.isdigit():
            raise ValueError(f"Not a valid card-ID source: {path}")
        cid = int(value)
        if cid not in known_spell_ids:
            raise ValueError(f"{name}: ID is not a verified existing Spell in the research map")
        if len(original_groups[cid]) != 1:
            raise ValueError(f"{name}: original Spell main group is missing/ambiguous; "
                             "single-group four-phase binding cannot safely replace it")
        n += 1
    if n == 0:
        raise ValueError("No existing Spell card sources to compile")
    return n


if __name__ == "__main__":
    try:
        count = validate()
    except (OSError, ValueError) as exc:
        print(f"Existing-Spell-only gate FAILED: {exc}", file=sys.stderr)
        sys.exit(1)
    print(f"Existing-Spell-only gate OK: {count} verified Spell source IDs")
