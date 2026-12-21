#!/usr/bin/env python3
"""Static verification of the targeted 5D.3/5G.9 startup ordering fix.

This does not simulate PPSSPP allocation or duel startup: live test required.
"""
from pathlib import Path
root = Path(__file__).resolve().parents[1]
s = (root / "src/main.c").read_text()
start = s.index("static int duel_worker(")
end = s.index("int MainInit(", start)
worker = s[start:end]
assert "if (s_tf1_ownership_guard_ready && tf1_dynamic_count() != 0u)" in worker
assert "tf1_try_install_card_db();" in worker
assert worker.index("5G9.1 pre-Lua CardInfo first") < worker.index("tf1_lua_start()")
assert worker.index("tf1_try_install_card_db();") < worker.index("tf1_lua_start()")
assert "attempts < 500u" in worker
assert "s_tf1_db_state == 1" in worker
assert "sceKernelDelayThread(10000)" in worker
assert "5G9.1 WARNING CardInfo not published before Lua" in worker
assert "sceKernelMaxFreeMemSize()" in worker
assert "tf1_lua_native_scan_originals" in worker
assert "tf1_report_startup" in worker
assert "tf1_try_install_card_db();" in worker[worker.index("tf1_lua_start()"):]
print("5G9.1 pre-Lua CardInfo structural gate: PASS (runtime requires PPSSPP)")
