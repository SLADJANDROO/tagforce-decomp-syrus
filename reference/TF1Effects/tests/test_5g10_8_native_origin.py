#!/usr/bin/env python3
"""5G10.8 host-only assertions; runtime summon semantics still unknown."""
from pathlib import Path
import subprocess
import sys
import tempfile
root=Path(__file__).resolve().parents[1]
probe=(root/'src/tf1_fusion_trigger_probe.c').read_text()
assert 'tf1_ftp_trace_gate(id);' in probe
assert 'tf1_ftp_trace_record(1u,ctx,parameter,allowed)' in probe
assert 'tf1_ftp_trace_record(2u,ctx,0,result)' in probe
assert 'sample.stage=0u' in probe
assert 'source=%u flags=%u' in probe
assert 'payload=%u parameter=%d' in probe
assert 'event.method' not in probe
# Gate + callbacks tests, and regression without tracing.
subprocess.run([sys.executable,'tests/test_5g10_7_native_summon_trace.py'],cwd=root,check=True)
with tempfile.TemporaryDirectory() as tmp:
    b,f,r=[Path(tmp)/x for x in ('before','fusion','reborn')]
    b.write_text('\n'.join(['): "[TF1TRIG] group-1 Lua plans=1"','']))
    f.write_text(b.read_text()+ '\n'.join([
        '): "[TF1ORIGIN] seq=1 candidate=6830"',
        '): "[TF1EVT] seq=2 stage=1"',
        '): "[TF1EVT] card=6830 code=8"',
        '): "[TF1EVT] source=4612 flags=6528"',
        '): "[TF1EVT] seq=3 stage=2"', '']))
    r.write_text(f.read_text()+'\n'.join([
        '): "[TF1ORIGIN] seq=4 candidate=6830"',
        '): "[TF1TRIG] checks=4 custom_pass=2"','']))
    got=subprocess.check_output([sys.executable,'tools/compare_summon_origin.py',
                                 str(b),str(f),str(r)],cwd=root,text=True)
    assert 'Fusion window: native candidate matches=1; Group1 checks=1; dispatched=1' in got,got
    assert 'Reborn window: native candidate matches=1; Group1 checks=0; dispatched=0' in got,got
    # Old and new numeric formats both accepted in previous trace comparator.
    for version,field in [('old','source=0x1204 flags=0x1980'),('new','source=4612 flags=6528')]:
        log=Path(tmp)/(version+'.log')
        log.write_text('\n'.join([
            '[TF1EVT] seq=1 stage=1','[TF1EVT] card=6830 code=8',
            '[TF1EVT] '+field,
            '[TF1EVT] payload=0 parameter=0' if version=='new' else '[TF1EVT] payload=0x00000000 parameter=0',
            '[TF1EVT] operands=0 refs=0',
            '[TF1EVT] operand0=0 result=1' if version=='new' else '[TF1EVT] operand0=0x0000 result=1','']))
        result=subprocess.check_output([sys.executable,'tools/compare_summon_traces.py',str(log),str(log)],cwd=root,text=True)
        assert 'complete samples: 1' in result,result
print('5G10.8 origin gate + decimal PPSSPP logging + window-comparison tests PASS')
