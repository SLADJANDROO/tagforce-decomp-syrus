#!/usr/bin/env python3
"""Inventory mapped registrations of all kinds; this is not effect coverage."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def inventory(source):
    cards = defaultdict(list)
    with source.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            card_id = int(row["card_id"])
            if row["main_group"] and int(row["main_group"]) not in range(4):
                raise ValueError(f"Invalid main group for {card_id}")
            cards[card_id].append(row)
    result = []
    for card_id, rows in sorted(cards.items()):
        kinds = sorted({r["kind"] for r in rows if r["kind"]})
        if len(kinds) > 1:
            raise ValueError(f"Conflicting kinds for {card_id}: {kinds}")
        groups = sorted({int(r["main_group"]) for r in rows if r["main_group"]})
        secondary = sorted({int(g) for r in rows for g in r["secondary_groups"].split(";") if g})
        if any(g not in range(8) for g in secondary):
            raise ValueError(f"Invalid secondary group for {card_id}")
        result.append({
            "card_id": card_id, "name": next((r["name"] for r in rows if r["name"]), ""),
            "kind": kinds[0] if kinds else "UNKNOWN", "main_groups": groups,
            "secondary_groups": secondary, "mapped_rows": len(rows),
            "registrations": [{k: r[k] for k in ("main_group", "slot0", "slot1", "slot2", "slot3", "slot4", "secondary_groups", "secondary_handlers")} for r in rows],
            "evidence": "STATIC_MAP_ONLY", "semantic_coverage": "NOT_ASSESSED",
        })
    if not result:
        raise ValueError("Empty registration map")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "research/effect_map_tf1_eu.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "research/all_card_registration_inventory.json")
    args = parser.parse_args()
    cards = inventory(args.source)
    summary = {
        "mapped_card_ids": len(cards),
        "kinds": dict(sorted(Counter(c["kind"] for c in cards).items())),
        "multiple_main_groups": sum(len(c["main_groups"]) > 1 for c in cards),
        "no_main_group": sum(not c["main_groups"] for c in cards),
        "with_secondary": sum(bool(c["secondary_groups"]) for c in cards),
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps({"summary": summary, "cards": cards}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == "__main__":
    main()
