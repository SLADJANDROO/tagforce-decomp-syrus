#!/usr/bin/env python3
"""Actual API and physical getter, disposable x86-64 ABI stubs; no MIPS execution."""
from pathlib import Path
import platform,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
if platform.machine() not in ('x86_64','amd64'):raise SystemExit('SKIP: x86-64 ABI fixture unavailable')
with tempfile.TemporaryDirectory(prefix='tf1-deck-banish-') as tmp:
 binary=tmp+'/sdk'
 subprocess.run(['cc','-std=gnu99','-Wall','-Wextra','-Werror','-ffunction-sections','-fdata-sections','-Wl,--gc-sections',
                 '-Iinclude','tests/test_selected_special_faceup_sdk.c','src/tf1_api.c','-o',binary],cwd=ROOT,check=True,timeout=60)
 subprocess.run([binary],check=True,timeout=20)
print('PASS actual Special-faceup SDK:four zones,both players,capacity/permission/zone gates,pre-call reindex,stale descriptors and nine gate-mutation cases,wrapper args face1/flags0,legacy C ignore-policy preserved;return is request-only,imports controlled')
