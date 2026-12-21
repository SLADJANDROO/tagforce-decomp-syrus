#!/usr/bin/env python3
"""Compare four cumulative PPSSPP snapshots; reports sampled callsite activity.

This is NOT a summon classifier and does not infer successes from JAL hits.
"""
from pathlib import Path
from collections import Counter
import re
import sys

R_STAGE=re.compile(r'\[TF1ROUTE\] seq=(\d+) stage=(\d+)')
R_SITE=re.compile(r'\[TF1ROUTE\] site=(\d+) generation=(\d+)')
R_ORIGIN=re.compile(r'\[TF1ORIGIN\].*candidate=')
R_EVENT=re.compile(r'\[TF1EVT\].*stage=(\d+)')
R_DISPATCH=re.compile(r'\[TF1TRIG\] lua_dispatch=(\d+)')

def diff(before, after):
    if len(after)<len(before) or after[:len(before)]!=before:
        raise ValueError('Non-cumulative logs (rotated, truncated, or from different sessions). Repeat snapshots in one PPSSPP session.')
    return after[len(before):]

def parse(lines):
    events=[];pending=None; source_matches=0; group_check=0; group_resolve=0; dispatch=[]
    for line in lines:
        m=R_STAGE.search(line)
        if m:
            if pending is not None: events.append(pending)
            pending={'seq':int(m.group(1)),'stage':int(m.group(2)),'site':None,'generation':None}
        m=R_SITE.search(line)
        if m and pending is not None and pending['site'] is None:
            pending['site']=int(m.group(1));pending['generation']=int(m.group(2))
        if R_ORIGIN.search(line): source_matches+=1
        m=R_EVENT.search(line)
        if m:
            if int(m.group(1))==1: group_check+=1
            elif int(m.group(1))==2: group_resolve+=1
        m=R_DISPATCH.search(line)
        if m: dispatch.append(int(m.group(1)))
    if pending is not None: events.append(pending)
    return events,source_matches,group_check,group_resolve,dispatch

def main(args):
    if len(args)!=4:
        print('Usage: python3 tools/compare_summon_routes.py before.log fusion.log graveyard.log reborn.log',file=sys.stderr)
        return 2
    data=[Path(a).read_text(errors='replace').splitlines() for a in args]
    try: windows=[diff(x,y) for x,y in zip(data,data[1:])]
    except ValueError as e: print(str(e),file=sys.stderr);return 1
    for label,lines in zip(('Fusion','Graveyard','Reborn'),windows):
        events,matching,checks,resolves,dispatch=parse(lines)
        sites=Counter((e['stage'],e['site']) for e in events)
        print(f'{label}: sampled native calls={len(events)}; ID candidates={matching}; Group1 check records={checks}; Group1 resolve records={resolves}')
        if dispatch:
            print(f'  Last cumulative Lua dispatch counter={dispatch[-1]} (NOT per-window count)')
        print('  By (stage, site hex): '+(', '.join(f'{stage}:0x{site:X}={n}' if site is not None else f'{stage}:incomplete={n}' for (stage,site),n in sorted(sites.items())) or '(none)'))
    print('IMPORTANT: native JAL observations are sampled pre-call; they do not prove a summon occurred, or classify its method.')
    return 0

if __name__=='__main__':
    sys.exit(main(sys.argv[1:]))
