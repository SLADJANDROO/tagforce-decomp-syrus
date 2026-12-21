#!/usr/bin/env python3
"""Compare six A/B checkpoints from one PSP session per variant.
No assumptions about Fusion being native code=8, or about counter totals.
"""
import re
import sys
from pathlib import Path
NAMES=['A_before','A_fusion','A_reborn','B_before','B_fusion','B_reborn']
KEYS={'calls':'checks','matched':'custom_pass','slot2':'slot2','slot0':'slot0','lua':'lua_dispatch','rejected':'rejected'}

def parse(path):
    text=path.read_text(errors='replace')
    out={'mode':None,**{k:0 for k in KEYS}}
    m=re.findall(r'\[TF1AB\] variant=(\d+) target_offset=(\d+)',text)
    if m: out['mode']=int(m[-1][0])
    for keys in [('checks','custom_pass'),('slot2','slot0'),('lua_dispatch','rejected')]:
        a,b=keys
        pairs=re.findall(rf'\[TF1TRIG\] {a}=(\d+) {b}=(\d+)',text)
        if pairs:
            out[a],out[b]=map(int,pairs[-1])
    out['origin_records']=len(re.findall(r'\[TF1ORIGIN\] seq=',text))
    out['slot2_records']=len(re.findall(r'\[TF1EVT\] seq=\d+ stage=1',text))
    return out

def diff(after,before):
    return {k:after[k]-before[k] for k in ('checks','custom_pass','slot2','slot0','lua_dispatch','rejected','origin_records','slot2_records')}

def main():
    if len(sys.argv)!=7:
        raise SystemExit('Usage: python3 tools/compare_5g10_20_ab.py A_before.log A_fusion.log A_reborn.log B_before.log B_fusion.log B_reborn.log')
    data=dict(zip(NAMES,[parse(Path(x)) for x in sys.argv[1:]]))
    for variant in ('A','B'):
        before,fusion,reborn=(data[f'{variant}_{x}'] for x in ('before','fusion','reborn'))
        exp=0 if variant=='A' else 1
        if fusion['mode'] is not None and fusion['mode']!=exp:
            print(f'WARNING: {variant} log has variant={fusion["mode"]}, expected {exp}')
        f=diff(fusion,before)
        r=diff(reborn,fusion)
        print(f"{variant} / {'Electrum bit gate' if variant=='A' else 'native positive predicate'}:")
        for label,s in [('Fusion',f),('Reborn',r)]:
            print(f'  {label}: catalog_matches={s["custom_pass"]:+d}, slot2={s["slot2"]:+d}, slot0={s["slot0"]:+d}, lua={s["lua_dispatch"]:+d}, rejected={s["rejected"]:+d}, scanned_cards={s["checks"]:+d}')
            if any(v<0 for v in s.values()): print('  WARNING: counters went backwards; did PPSSPP restart or log rotate?')
    print('Interpretation: custom_pass measures arrival at the hooked comparator; slot2 measures callback reach.')
    print('Do not interpret absence of callbacks as proof of a Fusion-only global event. Compare checkpoints and native logs.')

if __name__=='__main__': main()
