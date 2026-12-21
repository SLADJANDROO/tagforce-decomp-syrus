#!/usr/bin/env python3
from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='tf1-gy-sdk-') as tmp:
 binary=tmp+'/gy-sdk'
 subprocess.run(['cc','-std=gnu99','-Wall','-Wextra','-Werror','-ffunction-sections','-fdata-sections','-Wl,--gc-sections',
                 '-DTF1_HOST_TEST','-Iinclude','tests/test_selected_gy_banish_sdk.c','src/tf1_deck_tools.c','-o',binary],cwd=ROOT,check=True,timeout=60)
 subprocess.run([binary],check=True,timeout=20)
print('PASS actual selected GY banish SDK:both controllers/relative cause/pointer/reindex; missing/moved/bounded/unavailable rejected')
