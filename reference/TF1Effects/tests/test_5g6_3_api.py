#!/usr/bin/env python3
"""Compatibility test runner for the 5G6.3-era host integration."""
from pathlib import Path
import subprocess
import sys
root = Path(__file__).resolve().parents[1]
subprocess.run([sys.executable, 'tests/test_5g6_4_api.py'], cwd=root, check=True, timeout=180)
