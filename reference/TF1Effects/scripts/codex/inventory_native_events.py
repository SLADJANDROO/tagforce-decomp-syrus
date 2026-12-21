#!/usr/bin/env python3
"""Hash-gated local basic-block value evidence for original EU queue producers.

No semantic event names, CFG-completeness or runtime claims. Unknown loads and
unsupported instructions never become guessed values. Numeric event fields are
reported only when all their bits are statically known in the local block.
"""
import argparse
import json
import struct
from pathlib import Path
from inventory_native_queue import inventory, text_section

U32 = 0xFFFFFFFF
EVENT_MASK = 0x7E000000
GROUP_MASK = 0x00E00000
UNKNOWN = (0, 0)


def known(value):
    return value & U32, U32


def logical(a, b, kind):
    av, am = a; bv, bm = b
    if kind == 'or':
        value = (av & am) | (bv & bm)
        mask = (am & bm) | (av & am) | (bv & bm)
    elif kind == 'and':
        value = av & bv
        mask = (am & bm) | (~av & am) | (~bv & bm)
    else:
        value = av ^ bv
        mask = am & bm
    return value & mask & U32, mask & U32


def step(regs, word):
    """MIPS32/Allegrex integer subset; tuples are (known_value, known_mask)."""
    op, rs, rt, rd, sa, fn = word >> 26, word >> 21 & 31, word >> 16 & 31, word >> 11 & 31, word >> 6 & 31, word & 63
    imm = word & 0xFFFF
    signed = imm if imm < 0x8000 else imm - 0x10000
    a, b = regs[rs], regs[rt]
    destination, result = None, UNKNOWN
    if op == 15:
        destination, result = rt, known(imm << 16)
    elif op in (12, 13, 14):
        destination = rt
        result = logical(a, known(imm), {12:'and',13:'or',14:'xor'}[op])
    elif op in (8, 9):
        destination = rt
        if a[1] == U32:
            result = known(a[0] + signed)
        elif signed == 0:
            result = a
    elif op == 0:
        destination = rd
        if fn in (0, 2, 3):
            v, m = b
            if fn == 0:
                result = ((v << sa) & U32, ((m << sa) | ((1 << sa) - 1)) & U32)
            elif fn == 2:
                if rs == 1:  # ROTR encodes its rotate selector in rs.
                    result = (((v >> sa) | (v << (32-sa))) & U32,
                              ((m >> sa) | (m << (32-sa))) & U32) if sa else b
                elif rs == 0:
                    result = (v >> sa, (m >> sa) | ((U32 << (32 - sa)) & U32) if sa else m)
            elif sa and m & 0x80000000:
                sv = v if v < 0x80000000 else v - 0x100000000
                result = known(sv >> sa) if m == U32 else ((sv >> sa) & U32, (m >> sa) | ((U32 << (32-sa)) & U32))
            elif not sa:
                result = b
        elif fn in (36, 37, 38):
            result = logical(a, b, {36:'and',37:'or',38:'xor'}[fn])
        elif fn in (32, 33, 34, 35):
            if a[1] == U32 and b[1] == U32:
                result = known(a[0] + b[0] if fn in (32,33) else a[0] - b[0])
            elif b == known(0): result = a
            elif a == known(0) and fn in (32,33): result = b
        elif fn in (8, 9, 12, 13, 15, 17, 19, 24, 25, 26, 27):
            destination = 31 if fn == 9 else None
    elif op == 31:  # Allegrex EXT/INS; unknown other SPECIAL3 writes rd/rt.
        destination = rt
        regs[rd] = UNKNOWN  # other SPECIAL3 forms may write rd
        if fn == 0 and rd + sa < 32:
            width = rd + 1; bits = (1 << width)-1
            result = ((a[0] >> sa) & bits, ((a[1] >> sa) & bits) | (~bits & U32))
        elif fn == 4 and rd >= sa:
            bits = ((1 << (rd-sa+1))-1) << sa
            result = ((b[0] & ~bits) | ((a[0] << sa) & bits), (b[1] & ~bits) | ((a[1] << sa) & bits))
    elif op in (10,11,16,17,18,19,20,21,22,23,24,25,26,27,32,33,34,35,36,37,38,39,48,49,50,51,52,53,54,55,56):
        destination = rt
    # Stores and branches do not define a GPR. Every other opcode is conservatively
    # treated as a potential GPR writer rather than preserving a stale value.
    elif op not in (1,2,3,4,5,6,7,40,41,42,43,44,45,46,47,56,57,58,59,60,61,62,63):
        regs[:] = [UNKNOWN] * 32
    if destination:
        regs[destination] = (result[0] & result[1] & U32, result[1] & U32)
    regs[0] = known(0)


def transfer(word):
    op, fn = word >> 26, word & 63
    return (op in (1,2,3,4,5,6,7,20,21,22,23) or
            (op == 0 and fn in (8,9)) or (op in (16,17,18) and word >> 21 & 31 == 8))


def targets(words, base):
    result = set()
    for i, word in enumerate(words):
        op = word >> 26; pc = base + 4*i
        if op in (1,4,5,6,7,20,21,22,23) or (op in (16,17,18) and word >> 21 & 31 == 8):
            imm = word & 65535
            result.add(pc + 4 + 4*(imm if imm < 32768 else imm-65536))
        elif op in (2,3):
            result.add(((pc+4) & 0xF0000000) | ((word & 0x03FFFFFF) << 2))
    return result


def snapshot(value):
    return {'known_value':f'0x{value[0]:08X}', 'known_mask':f'0x{value[1]:08X}'}


def analyze(blob, target=0x49E40):
    queue = inventory(blob, target)
    base, offset, size = text_section(blob)
    words = struct.unpack_from(f'<{size//4}I',blob,offset)
    entries = targets(words,base)
    # 49BB0 takes its packed header in a1 after the insertion mode.
    header_register = 5 if target == 0x49BB0 else 4
    rows = []
    for call in queue['calls']:
        pc = int(call['address'],0); i = (pc-base)//4
        start = max(0,i-256)
        for j in range(start,i):
            if transfer(words[j]): start = min(j+2,i)
            if base+4*j in entries: start = max(start,j)
        if pc in entries: start = i
        regs = [UNKNOWN] * 32; regs[0] = known(0)
        for j in range(start,i): step(regs,words[j])
        if i+1<len(words): step(regs,words[i+1])  # native call delay executes first
        value, mask = regs[header_register]
        rows.append({'callsite':call['address'],'block_start':f'0x{base+4*start:X}',
                     'request':snapshot(regs[header_register]), 'serial':snapshot(regs[header_register+1]),
                     'payload':snapshot(regs[header_register+2]),
                     'native_event_code':(value & EVENT_MASK)>>25 if mask & EVENT_MASK == EVENT_MASK else None,
                     'group_bits':(value & GROUP_MASK)>>21 if mask & GROUP_MASK == GROUP_MASK else None,
                     'words':[{'address':f'0x{base+4*j:X}','word':f'0x{words[j]:08X}'} for j in range(start,i+2)]})
    codes = sorted({r['native_event_code'] for r in rows if r['native_event_code'] is not None})
    return {'evidence':'local basic-block known-bit inference; no target execution','sha256':queue['sha256'],
            'event_mask':f'0x{EVENT_MASK:08X}','group_mask':f'0x{GROUP_MASK:08X}',
            'direct_calls':len(rows),'known_event_codes':codes,'calls':rows,
            'limitations':['Each slice starts with unknown registers; memory loads remain unknown.',
                           'Slices reset after the last preceding control transfer and at observed direct branch targets.',
                           'Unmodeled indirect entries, jump tables and reachability are not established; results are local path facts.',
                           'A constructed numeric code is not proof of semantic event name, admission or Lua coverage.',
                           'No new native hook, summon provenance or runtime behavior is claimed.']}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--original',type=Path,required=True)
    a=p.parse_args()
    try: result=analyze(a.original.read_bytes())
    except (OSError,ValueError,struct.error) as exc:p.exit(1,f'ERROR: {exc}\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
