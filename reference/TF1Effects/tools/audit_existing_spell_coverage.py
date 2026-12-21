#!/usr/bin/env python3
"""Inventory of known TF1 EU Spell effect registrations (no completeness claim).

Uses the original card effect map from project research, not an emulator or
unsupported inference of the card's printed subtype/effect text.
"""
import argparse
import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=ROOT / "research/effect_map_tf1_eu.csv")
    parser.add_argument("--output", type=Path, default=ROOT / "research/existing_spell_inventory.csv")
    args = parser.parse_args()

    grouped = defaultdict(list)
    with args.source.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if row["kind"].strip() == "13":
                if not row["card_id"].strip().isdigit():
                    raise ValueError("Spell row with invalid Card ID")
                grouped[int(row["card_id"])].append(row)

    if not grouped:
        raise ValueError("No Spell entries found; check the source map format")

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        w = csv.writer(handle)
        w.writerow(["card_id", "name", "main_groups", "has_secondary_registry",
                    "secondary_group_codes", "main_rows", "source_override_present",
                    "review_note"])
        for card_id, group_rows in sorted(grouped.items()):
            main = sorted(set(x["main_group"] for x in group_rows if x["main_group"]), key=int)
            secondary = sorted(set(g for x in group_rows for g in x["secondary_groups"].split(";") if g), key=int)
            source = ROOT / "src/cards" / f"card_{card_id}.c"
            review = "Inspect additional main/secondary registration behavior" if (
                len(main) > 1 or secondary
            ) else "Review main resolver/conditions against original behavior"
            w.writerow([card_id, next((x["name"] for x in group_rows if x["name"]), ""),
                        ";".join(main), int(bool(secondary)), ";".join(secondary),
                        len(group_rows), int(source.is_file()), review])

    unique = len(grouped)
    rows = sum(map(len, grouped.values()))
    multi = sum(len(set(x["main_group"] for x in rr if x["main_group"])) > 1 for rr in grouped.values())
    second = sum(any(x["secondary_groups"] for x in rr) for rr in grouped.values())
    print(f"Mapped Spell IDs: {unique}; main rows: {rows}; multiple main groups: {multi}; "
          f"secondary registrations: {second}")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
