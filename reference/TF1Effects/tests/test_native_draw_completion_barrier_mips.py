#!/usr/bin/env python3
"""Natural stage100 barrier ->101; original47D40, snapshot reads controlled."""
from native_draw_completion_fixture import run_cases
if __name__ == "__main__":
    count = run_cases("barrier")
    print(f"PASS native completion barrier: {count} natural cases;100 holds twice without replay,then101 with entries/count/phase intact; original47D40 local zero-snapshot path; barrier/snapshots/other imports controlled,no pop101 or game proof")
