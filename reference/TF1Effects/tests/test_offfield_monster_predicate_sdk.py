#!/usr/bin/env python3
"""Real API predicate/enumerator; only import/insert stubs are host ABI mocks."""
from pathlib import Path
import platform,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
if platform.machine() not in ('x86_64','amd64'):raise SystemExit('SKIP: x86-64 ABI fixture unavailable')
with tempfile.TemporaryDirectory(prefix='tf1-kind-sdk-') as tmp:
 binary=tmp+'/sdk'
 subprocess.run(['cc','-std=gnu99','-Wall','-Wextra','-Werror','-ffunction-sections','-fdata-sections','-Wl,--gc-sections',
                 '-Iinclude','tests/test_offfield_monster_predicate_sdk.c','src/tf1_api.c','-o',binary],cwd=ROOT,check=True,timeout=60)
 subprocess.run([binary],check=True,timeout=20)
print('PASS actual card-kind/subtype predicate SDK:Hand/GY/Deck,both players,mixed/empty IDs; no-filter legacy behavior; missing engine/id0 fail closed')
