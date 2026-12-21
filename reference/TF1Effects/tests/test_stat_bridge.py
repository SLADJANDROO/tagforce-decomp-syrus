#!/usr/bin/env python3
"""Execute the actual assembled MIPS hook, including delay slots/register state."""
import struct
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'tools'))
from audit_offfield_probe import parse_sections
raw = Path(sys.argv[1]).read_bytes()
h = parse_sections(raw)['.text']
code = list(struct.unpack('<' + 'I' * (h[5]//4), raw[h[4]:h[4]+h[5]]))

def run(key, amount, expected_attack, expected_defense):
    regs = [(i * 0x1020304 + 17) & 0xffffffff for i in range(32)]
    regs[0], regs[3], regs[16], regs[17], regs[21], regs[29] = 0, key, amount, 1000, 2000, 0x100000
    before = regs[:]
    mem = {0: 0x09000000}
    pc, pending = 0, None
    for _ in range(500):
        if pc == 0x090EE264:
            break
        assert pc % 4 == 0 and 0 <= pc < len(code)*4, hex(pc)
        word = code[pc//4]
        op, rs, rt, rd, sh, fn, imm = word>>26, (word>>21)&31, (word>>16)&31, (word>>11)&31, (word>>6)&31, word&63, word&65535
        signed = imm if imm < 32768 else imm-65536
        next_pc, new_pending = pc+4, None
        if op == 0:
            if fn == 0: regs[rd] = regs[rt] << sh
            elif fn == 2: regs[rd] = regs[rt] >> sh
            elif fn == 0x21: regs[rd] = regs[rs] + regs[rt]
            elif fn == 0x23: regs[rd] = regs[rs] - regs[rt]
            elif fn == 8: new_pending = regs[rs]
            else: raise AssertionError(hex(word))
        elif op == 9: regs[rt] = regs[rs] + signed
        elif op == 12: regs[rt] = regs[rs] & imm
        elif op == 13: regs[rt] = regs[rs] | imm
        elif op == 15: regs[rt] = imm << 16
        elif op == 35: regs[rt] = mem[(regs[rs]+signed)&0xffffffff]
        elif op == 43: mem[(regs[rs]+signed)&0xffffffff] = regs[rt]
        elif op in (4,5):
            taken = (regs[rs] == regs[rt]) if op == 4 else (regs[rs] != regs[rt])
            new_pending = pc+4+signed*4 if taken else pc+8
        else: raise AssertionError(hex(word))
        regs = [x & 0xffffffff for x in regs]; regs[0] = 0
        if pending is not None:
            assert new_pending is None, 'branch in delay slot'
            next_pc = pending
        pc, pending = next_pc, new_pending
    else:
        raise AssertionError('Hook did not return')
    assert regs[17] == expected_attack & 0xffffffff
    assert regs[21] == expected_defense & 0xffffffff
    for r in range(32):
        if r not in (17,21): assert regs[r] == before[r], f'register {r} clobbered'

for amount in (1,500,65535):
    for operation, attack, defense in ((1,amount,0),(2,-amount,0),(3,0,amount),(4,0,-amount),(5,amount,amount),(6,-amount,-amount)):
        run(0x6000 | operation << 10, amount, 1000+attack, 2000+defense)
for key in (0,4348,0x6001,0x6010,0x7c00,0x8000):
    run(key,500,1000,2000)
print('assembled additive hook: arithmetic, fallback, delay slots and full register preservation OK')
