#!/usr/bin/env python3
"""Actual SDK/field readers/source identity; native mass endpoints are x86 mocks."""
from pathlib import Path
import platform,subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
if platform.machine() not in ('x86_64','amd64'):raise SystemExit('SKIP: x86-64 ABI fixture unavailable')
with tempfile.TemporaryDirectory(prefix='tf1-mass-st-') as tmp:
 binary=tmp+'/sdk'
 subprocess.run(['cc','-std=gnu99','-Wall','-Wextra','-Werror','-ffunction-sections','-fdata-sections','-Wl,--gc-sections',
 '-Iinclude','tests/test_mass_spells_traps_sdk.c','src/tf1_api.c','src/tf1_relations.c','src/tf1_extended_tools.c','-o',binary],cwd=ROOT,check=True,timeout=60)
 subprocess.run([binary],check=True,timeout=20)
print('PASS actual mass Spell/Trap SDK:24 requests,real field/source identity,both owners and policies,Monster/Spell/Field/offfield source,same-ID replacement,empty/null/engine guards;native endpoints controlled')
