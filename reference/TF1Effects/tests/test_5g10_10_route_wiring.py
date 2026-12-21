#!/usr/bin/env python3
"""Host-only evidence check: scope, packaging, and timeline splitting."""
from pathlib import Path
import subprocess, sys, tempfile
p=Path(__file__).resolve().parents[1]
s=(p/'src/tf1_fusion_observer.c').read_text()
main=(p/'src/main.c').read_text()
make=(p/'Makefile').read_text()
psp=(p/'Makefile.psp').read_text()
assert 'TF1_FOBS_SUMMON_ROUTE' in s
assert 'if (!tf1_fobs_site_is_active(i)) {at[i]=NULL;continue;}' in s
assert 'if(at[i] && *at[i]!=patch[i])' in s
assert 'if(at[j]) *at[j]=old[j]' in s
assert 'site=%u generation=%u' in s
assert 'install=%d active_sites=%u' in main
assert 'SUMMON_ROUTE_PROBE ?= 1' in make
assert 'SUMMON_ROUTE_PROBE=$(SUMMON_ROUTE_PROBE)' in make
assert '-DTF1_FOBS_SUMMON_ROUTE' in psp
# Event semantics deliberately untouched until game-trace validation.
assert '((ctx->source_event >> 6) & 0x3fu)==8u' in (p/'src/tf1_fusion_trigger_probe.c').read_text()
assert 'event.summon deliberately ABSENT' in (p/'src/tf1_lua_engine.c').read_text()
with tempfile.TemporaryDirectory() as d:
    files=[Path(d)/(x+'.log') for x in ('before','fusion','graveyard','reborn')]
    messages=[
        ['[TF1ROUTE] install=0 active_sites=4'],
        ['[TF1ROUTE] seq=1 stage=1','[TF1ROUTE] site=661812 generation=1',
         '[TF1ROUTE] a0=123 a1=456','[TF1ROUTE] seq=2 stage=3',
         '[TF1ROUTE] site=131232 generation=1','[TF1TRIG] lua_dispatch=1 rejected=0'],
        ['[TF1ROUTE] seq=3 stage=4','[TF1ROUTE] site=302760 generation=1'],
        ['[TF1ROUTE] seq=4 stage=5','[TF1ROUTE] site=319752 generation=1']
    ]
    history=[]
    for fn,extra in zip(files,messages):
        history.extend(extra)
        fn.write_text('\n'.join(history)+'\n')
    got=subprocess.check_output([sys.executable,'tools/compare_summon_routes.py',
            *(str(x) for x in files)],cwd=p,text=True)
    assert 'Fusion: sampled native calls=2' in got, got
    assert 'Graveyard: sampled native calls=1' in got, got
    assert 'Reborn: sampled native calls=1' in got, got
    # Reject non-cumulative snapshots (rotation / plugin reload).
    files[-1].write_text('bad\n')
    failed=subprocess.run([sys.executable,'tools/compare_summon_routes.py',
            *(str(x) for x in files)],cwd=p,capture_output=True,text=True)
    assert failed.returncode != 0
print('PASS 5G10.10 scoped JAL observer + cumulative snapshots')
