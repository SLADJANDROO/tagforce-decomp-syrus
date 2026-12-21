#!/usr/bin/env python3
from pathlib import Path
import subprocess,tempfile
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='tf1-shuffle-sdk-') as tmp:
 binary=tmp+'/sdk'
 subprocess.run(['cc','-std=gnu99','-Wall','-Wextra','-Werror','-ffunction-sections','-fdata-sections','-Wl,--gc-sections',
                 '-DTF1_HOST_TEST','-Iinclude','tests/test_selected_shuffle_sdk.c','src/tf1_deck_tools.c','-o',binary],cwd=ROOT,check=True,timeout=60)
 subprocess.run([binary],check=True,timeout=20)
print('PASS actual selected shuffle SDK:Hand index/GY-Banished identities, both players,reindex,missing/invalid,failed move stops shuffle,partial dispatch retained')
