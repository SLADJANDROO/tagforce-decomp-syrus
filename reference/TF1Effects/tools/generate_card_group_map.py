#!/usr/bin/env python3
"""Generate original group masks for existing mapped cards of known kind."""
from pathlib import Path
from audit_all_card_registrations import inventory
ROOT = Path(__file__).resolve().parent.parent

def generate():
    cards = inventory(ROOT / "research/effect_map_tf1_eu.csv")
    lines = ["/* Generated from EU effect registration map; not semantic coverage. */",
             "#ifndef TF1_CARD_GROUPS_INC", "#define TF1_CARD_GROUPS_INC"]
    count = 0
    for card in cards:
        if card["kind"] == "UNKNOWN" or not card["main_groups"]:
            continue
        cid = card["card_id"]
        mask = sum(1 << g for g in card["main_groups"])
        lines.append(f"#define TF1_CARD_ORIGINAL_GROUP_MASK_{cid} {mask}u")
        if len(card["main_groups"]) == 1:
            lines.append(f"#define TF1_CARD_ORIGINAL_GROUP_{cid} {card['main_groups'][0]}")
        count += 1
    lines += ["#endif", ""]
    dst = ROOT / "build/tf1_card_groups.inc"
    dst.parent.mkdir(exist_ok=True)
    content = "\n".join(lines)
    if not dst.exists() or dst.read_text() != content:
        dst.write_text(content)
    print(f"Original all-card group masks: {count}")

if __name__ == "__main__":
    generate()
