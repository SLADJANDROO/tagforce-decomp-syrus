#!/usr/bin/env python3
"""5G10.8: compare *cumulative* log snapshots captured before, after Fusion,
then after Reborn. No interpretation of raw fields as summon-method IDs.

Example:
  python3 tools/compare_summon_origin.py before.log fusion.log reborn.log
"""
import re
import sys
from collections import Counter
from pathlib import Path

TAG=re.compile(r'\[(TF1ORIGIN|TF1EVT|TF1TRIG)\]')
GATE=re.compile(r'\[TF1ORIGIN\] seq=(\d+) candidate=(\d+)')
STAGE=re.compile(r'\[TF1EVT\] seq=(\d+) stage=(\d+)')
CODE=re.compile(r'\[TF1EVT\] card=(\d+) code=(\d+)')
LOST=re.compile(r'\[TF1EVT\] lost=(\d+) collapsed=(\d+)')

def snapshot(path):
    result=[]
    for line in Path(path).read_text(errors='replace').splitlines():
        if not TAG.search(line) or 'sceKernelPrintf' in line or 'UNIMPL fmt' in line:
            continue
        # Typical PPSSPP output is: ): "[TF1EVT] seq=1 stage=1"
        m=TAG.search(line)
        if m:
            result.append(line[m.start():].rstrip('"'))
    return result

def compare(before, after):
    if after[:len(before)] != before:
        raise ValueError('Snapshots are not cumulative prefixes: log rotated, '
                         'a new PPSSPP session began, or filtering changed')
    return after[len(before):]

def totals(lines):
    gates=[(int(a),int(b)) for line in lines if (m:=GATE.search(line))
           for a,b in [m.groups()]]
    stages=Counter(int(m.group(2)) for line in lines if (m:=STAGE.search(line)))
    codes=Counter((int(m.group(1)),int(m.group(2))) for line in lines
                  if (m:=CODE.search(line)))
    lost=[(int(m.group(1)),int(m.group(2))) for line in lines
          if (m:=LOST.search(line))]
    return gates,stages,codes,lost

def show(name, lines):
    gates,stages,codes,lost=totals(lines)
    print(f'{name}: native candidate matches={len(gates)}; '
          f'Group1 checks={stages[1]}; dispatched={stages[2]}; rejected={stages[3]}')
    if codes:
        print('  callback card/code (native code is NOT a summon method):',dict(codes))
    if lost:
        print('  WARNING: queue lost/collapsed counters recorded:',lost[-1],
              '(cumulative since duel load; lost>0 means incomplete)')
    if not gates and not stages:
        print('  No traced candidate/callbacks (absence is not proof of no summon).')

if __name__=='__main__':
    if len(sys.argv)!=4:
        sys.exit('Usage: compare_summon_origin.py before.log fusion.log reborn.log')
    try:
        b,f,r=(snapshot(x) for x in sys.argv[1:])
        show('Fusion window',compare(b,f))
        show('Reborn window',compare(f,r))
        print('Note: candidate means custom ID matched at native comparison, '
              'NOT that the engine accepted a Summon.')
    except (OSError,ValueError) as ex:
        sys.exit(f'Invalid snapshots: {ex}')
