#!/usr/bin/env python3
"""Actual API and physical getter, disposable x86-64 ABI stubs; no MIPS execution."""
from pathlib import Path
import platform,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
if platform.machine() not in ('x86_64','amd64'):raise SystemExit('SKIP: x86-64 ABI fixture unavailable')
with tempfile.TemporaryDirectory(prefix='tf1-deck-banish-') as tmp:
 binary=tmp+'/sdk'
 subprocess.run(['cc','-std=gnu99','-Wall','-Wextra','-Werror','-ffunction-sections','-fdata-sections','-Wl,--gc-sections',
                 '-Iinclude','tests/test_selected_reveal_sdk.c','src/tf1_api.c','src/tf1_authoring_protocols.c','-o',binary],cwd=ROOT,check=True,timeout=60)
 subprocess.run([binary],check=True,timeout=20)
print('PASS actual selected reveal SDK/checked getter:four zones,both players,physical reindex,same-ID mismatch,counts/reference/engine,command2B physical key;imports controlled')
