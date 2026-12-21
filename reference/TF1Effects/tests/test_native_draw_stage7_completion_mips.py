#!/usr/bin/env python3
"""Original natural first-frame stage7 ->100, with explicit helper boundaries."""
from native_draw_completion_fixture import run_cases
if __name__ == "__main__":
    count = run_cases("stage7")
    print(f"PASS native stage7->100: {count} natural selector/first-frame cases; group2,zero targets,FC108=0 controlled; original phase transition,physical request/payload preserved; no100+ or game proof")
