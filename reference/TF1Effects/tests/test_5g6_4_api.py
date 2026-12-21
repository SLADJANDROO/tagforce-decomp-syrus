#!/usr/bin/env python3
"""5G6.4 checks the embedded generic API and the PPSSPP batch example."""
from pathlib import Path
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, 'tools/embed_lua_collections.py', '--check'], cwd=root, check=True, timeout=60)
subprocess.run([sys.executable, 'tests/test_5g6_1_monsters.py'], cwd=root, check=True, timeout=120)
print('5G6.4 minimal API and batch example PASS (host only; PPSSPP pending)')
