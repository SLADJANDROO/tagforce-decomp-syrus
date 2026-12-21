#!/usr/bin/env python3
"""Verify the local REA reader's isolation/quoting without a container."""
from pathlib import Path
import json, os, subprocess, tempfile
ROOT=Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory(prefix='tf1-reader-test-') as td:
    temp=Path(td);fake=temp/'docker';out=temp/'argv.json'
    fake.write_text('#!/usr/bin/python3\nimport os,sys,json\nif sys.argv[1:]==["version"]:sys.exit(0)\nopen(os.environ["TF1_READER_RECORD"],"w").write(json.dumps(sys.argv[1:]))\n')
    fake.chmod(0o755)
    env=dict(os.environ,PATH=str(temp)+os.pathsep+os.environ['PATH'],TF1_READER_RECORD=str(out),TF1_OBJDUMP_START='0xC2038',TF1_OBJDUMP_STOP='0xC2B50')
    args=['-d','a file with spaces $(must-stay-literal).prx']
    subprocess.run(['bash',str(ROOT/'scripts/codex/psp_objdump_readonly.sh'),*args],env=env,check=True)
    record=json.loads(out.read_text());assert record[:2]==['run','--rm']
    assert record[record.index('--network')+1]=='none' and '--read-only' in record
    assert record[record.index('--volume')+1]==f'{ROOT}:{ROOT}:ro'
    i=record.index('psp-objdump');assert record[i+1:i+3]==args
    assert record[-2:]==['--start-address=0xC2038','--stop-address=0xC2B50']
    out.unlink();env['TF1_OBJDUMP_START']='0x10;echo bad'
    result=subprocess.run(['bash',str(ROOT/'scripts/codex/psp_objdump_readonly.sh'),'-f','ignored'],env=env,capture_output=True)
    assert result.returncode==2 and not out.exists()
print('PASS REA reader: read-only local mount, no network, literal args, invalid range rejected')
