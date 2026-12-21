#!/usr/bin/env python3
"""Host-only, no PSP image or edits required."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
from validate_existing_spell_ids import validate

assert validate() == 7
for file in ["card_4022.c", "card_999999.c", "card_invalid.c", "card_4310.c", "card_4832.c"]:
    try:
        validate(files=[Path(file)])
    except ValueError:
        pass
    else:
        raise AssertionError(f"Gate unexpectedly accepted {file}")
print("existing-spell ID gate tests: OK")
