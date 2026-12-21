#!/usr/bin/env python3
"""Emit the exact list of opt-in new-card modules; no implicit card activation."""
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
ids = sys.argv[1:]
if len(ids) != len(set(ids)):
    sys.exit("Duplicate new Card ID")
for value in ids:
    if not re.fullmatch(r"[0-9]+", value) or not 4007 <= int(value) <= 6957:
        sys.exit(f"Invalid new Card ID {value}: first milestone is 4007..6957")
    path = root / f"src/new_cards/card_{value}.c"
    if not path.is_file():
        sys.exit(f"Missing new card source: {path}")
    text = path.read_text(encoding="utf-8")
    # Fail closed on accidental ID mistakes, even when source compiles.
    if not re.search(r"\bTF1_NEW_CARD\s*\(\s*" + value + r"\s*,", text):
        sys.exit(f"New card {value} must contain TF1_NEW_CARD({value}, ...) registration")
(root / "build").mkdir(exist_ok=True)
(root / "build/tf1_new_cards.inc").write_text("".join(f"TF1_NEW_CARD_ID({x})\n" for x in ids))
print(f"new-card metadata: {len(ids)} opt-in cards")
