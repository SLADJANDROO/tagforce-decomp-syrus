#!/usr/bin/env python3
"""Execute assembled bridge with an EABI callback that clobbers volatile state."""
import struct
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
from audit_offfield_probe import parse_sections
raw = Path(sys.argv[1]).read_bytes()
h = parse_sections(raw)['.text']
code = list(struct.unpack('<' + 'I' * (h[5] // 4), raw[h[4]:h[4]+h[5]]))


def run(provider, matched, attack, defense, cls=10):
    regs = [(i * 0x1020304 + 17) & 0xffffffff for i in range(32)]
    regs[0], regs[2], regs[16], regs[18], regs[20], regs[22], regs[23], regs[29] = 0, 0x16, provider, 1000, 0, 900, 2, 0x100000
    before = regs[:]
    fp = [0x11223300 + i for i in range(32)]
    fp_before = fp[:]
    hi, lo, fcr = 0x12345678, 0x87654321, 0x01020304
    mem = {0: 0x09000000, before[29]+0xAC: 1, before[29]+0xA8: 10, before[29]+0xC0: 900, before[29]+0x40: cls}
    pc, pending, calls = 0, None, 0
    expected_exit = 0x090EE0B4 if matched else 0x090EE0A4 if provider == 0x1917 else 0x090ED9F4
    for _ in range(1000):
        if pc == expected_exit:
            break
        assert pc % 4 == 0 and 0 <= pc < len(code) * 4, hex(pc)
        word = code[pc//4]
        op, rs, rt, rd, sh, fn, imm = word>>26, (word>>21)&31, (word>>16)&31, (word>>11)&31, (word>>6)&31, word&63, word&65535
        signed = imm if imm < 32768 else imm-65536
        next_pc, action = pc+4, None
        address = (regs[rs]+signed)&0xffffffff
        if op == 0:
            if fn == 0: regs[rd] = regs[rt] << sh
            elif fn == 0x21: regs[rd] = regs[rs] + regs[rt]
            elif fn == 0x25: regs[rd] = regs[rs] | regs[rt]
            elif fn == 8: action = ('jump', regs[rs])
            elif fn == 16: regs[rd] = hi
            elif fn == 17: hi = regs[rs]
            elif fn == 18: regs[rd] = lo
            elif fn == 19: lo = regs[rs]
            else: raise AssertionError(hex(word))
        elif op == 3:
            regs[31] = pc+8
            action = ('callback', pc+8)
        elif op == 9: regs[rt] = regs[rs] + signed
        elif op == 13: regs[rt] = regs[rs] | imm
        elif op == 15: regs[rt] = imm << 16
        elif op == 35: regs[rt] = mem[address]
        elif op == 43: mem[address] = regs[rt]
        elif op == 49: fp[rt] = mem[address]
        elif op == 57: mem[address] = fp[rt]
        elif op == 17:
            assert rd == 31
            if rs == 2: regs[rt] = fcr
            elif rs == 6: fcr = regs[rt]
            else: raise AssertionError(hex(word))
        elif op in (4, 5):
            taken = regs[rs] == regs[rt] if op == 4 else regs[rs] != regs[rt]
            action = ('jump', pc+4+signed*4 if taken else pc+8)
        else: raise AssertionError(hex(word))
        regs = [value & 0xffffffff for value in regs]; regs[0] = 0
        if pending is not None:
            assert action is None, 'branch in delay slot'
            kind, next_pc = pending
            if kind == 'callback':
                assert regs[4:11] == [1, 10, 0, 2, provider, before[29]-256+84, cls]
                out = regs[9]
                mem[out], mem[out+4] = attack & 0xffffffff, defense & 0xffffffff
                for index in [1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,24,25,28,31]:
                    regs[index] = (0xDEAD0000 + index) & 0xffffffff
                regs[2] = matched
                fp = [0xDEAD1000 + i for i in range(32)]
                hi, lo, fcr = 7, 8, 9
                calls += 1
        pc, pending = next_pc, action
    else:
        raise AssertionError('Bridge did not return')
    assert calls == 1 and fp == fp_before and (hi, lo, fcr) == (0x12345678, 0x87654321, 0x01020304)
    expected = before[:]
    if matched:
        expected[18] = (1000+attack)&0xffffffff
        expected[22] = (900+defense)&0xffffffff
    else:
        expected[3] = cls if provider == 0x1917 else 0x1917
    assert regs == expected, [(i, hex(a), hex(b)) for i, (a,b) in enumerate(zip(regs, expected)) if a != b]
    assert mem[before[29]+0xC0] == 900


for provider in (5649, 0x1917):
    for attack, defense in ((0,0), (500,-200), (-65535,65535)):
        for cls in (10,11): run(provider, 1, attack, defense,cls)
for provider in (5649, 0x1917, 0):
    run(provider, 0, 123, 456)
print('assembled Equipment/Union bridge: EABI, layers, vanilla branch/delay replay, GPR/FP/HI/LO/FCR preservation OK')
