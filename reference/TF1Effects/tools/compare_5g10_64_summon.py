#!/usr/bin/env python3
"""Compare read-only G1 source-context samples from two labelled PPSSPP windows.

These samples do NOT encode a validated Fusion/Ritual method. They are captured
only for cards with an active plugin Group-1 subscription to SPECIAL_SUMMON.
"""
import argparse
from pathlib import Path
import re
from collections import defaultdict

R = re.compile(r"\[TF1SUM\] id=(\d+) source=(\d+) flags=(\d+) payload=(\d+) op0=(\d+)")
KEYS=("id", "source", "flags", "payload", "op0")

def samples(path):
    data=[]
    for m in R.finditer(Path(path).read_text(encoding='utf8',errors='replace')):
        data.append(dict(zip(KEYS,map(int,m.groups()))))
    return data

def compare(a,b):
    if not a or not b:
        return {"warning":"At least one interval has no subscribed SPECIAL_SUMMON G1 samples. No origin inference is possible."}
    ids_a={x['id'] for x in a};ids_b={x['id'] for x in b}
    common=ids_a & ids_b
    if not common:
        return {"warning":"No common subscribed card ID. Compare the same HERO card, not different card types."}
    result={}
    for key in KEYS[1:]:
        a_vals={x[key] for x in a if x['id'] in common}
        b_vals={x[key] for x in b if x['id'] in common}
        result[key]={"first":sorted(a_vals),"second":sorted(b_vals),"different":a_vals!=b_vals}
    return {"card_ids":sorted(common),"fields":result,
            "caution":"Different raw fields are clues, NOT proof of Fusion/Ritual classification. No event.method is published."}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('first');ap.add_argument('second');args=ap.parse_args()
    a=samples(args.first);b=samples(args.second)
    print(f"G1 samples: {len(a)} vs {len(b)}")
    result=compare(a,b)
    if 'warning' in result: print('NO CONCLUSION:',result['warning']);return 2
    print('Common card IDs:',result['card_ids'])
    for key,details in result['fields'].items():
        print(f"  {key}: {details['first']} vs {details['second']} {'DIFFERENT' if details['different'] else 'same'}")
    print('CAUTION:',result['caution'])
    return 0

if __name__=='__main__':raise SystemExit(main())
