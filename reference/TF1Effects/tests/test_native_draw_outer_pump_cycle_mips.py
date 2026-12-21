#!/usr/bin/env python3
"""Actual outer pump selects promotion/selector/frame throughout bounded cycle."""
from native_draw_completion_fixture import run_cases
if __name__ == "__main__":
    count = run_cases("complete", outer_pump=True)
    print(f"PASS original4E0A0 outer-pump cycle:{count} cases,pending promotion->selector->all retained frames->pop/cleanup->idle0;physical keys/payload/order/reindex/exact request count,no phase/cursor arrangements;query/UI/constructor/command/barrier/snapshot endpoints controlled,no game or universal scheduler proof")
