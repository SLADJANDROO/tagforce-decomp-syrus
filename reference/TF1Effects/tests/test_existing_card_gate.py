#!/usr/bin/env python3
"""Exercise map-based all-card gate including missing/duplicate contexts."""
import sys
import tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
from validate_existing_card_ids import validate

assert validate() == 7
with tempfile.TemporaryDirectory() as directory:
    root = Path(directory)
    def check(cid, programs, accepted=True, registered=None):
        path = root / f'card_{cid}.c'
        path.write_text('\n'.join(f'TF1_CARD_PROGRAM({pid}, p{i}, {group}, selection, NULL, NULL, NULL, resolve);'
                                 for i, (pid, group) in enumerate(programs))
                        + f'\nTF1_CARD_REGISTER_PROGRAMS({registered or cid}, "fixture", programs);\n')
        try:
            validate([path])
        except ValueError:
            assert not accepted, path
        else:
            assert accepted, path
    check(4468, [(4468, 1), (4468, 2)])  # monster, two original contexts
    check(4335, [(4335, 0)])            # trap
    check(4310, [(4310, 0), (4310, 2)]) # multi-context spell
    check(4468, [(4468, 0)], False)
    check(4468, [(4468, 1), (4468, 1)], False)
    check(4468, [(4335, 0)], False)
    check(999999, [(999999, 0)], False)
    check(4468, [(4468, 1)], False, registered=4335)
    path = root / 'card_4468.c'
    path.write_text('TF1_CARD_TARGETS_OFFFIELD(sel, zone, NULL, NULL, 1, 0, auth);\n'
                    'TF1_CARD_PROGRAM(4468, p, 1, sel, NULL, NULL, NULL, resolve);\n'
                    'TF1_CARD_REGISTER_PROGRAMS(4468, "fixture", programs);\n')
    try:
        validate([path])
    except ValueError:
        pass
    else:
        raise AssertionError('Off-field routing omitted but source accepted')
print('all-card source gate tests: OK')
