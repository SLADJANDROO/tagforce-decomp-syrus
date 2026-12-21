#!/usr/bin/env python3
"""Lotto B: replay MIPS dell'originale EU per i producer CMD 0x47 nel frame di battaglia 0x36A80.

Siti: 0x36CCC (limite 5, ramo "record di lato a0", carte 0x1135/0x112F)
      0x36E78 (limite 3, ramo "record dell'avversario", carta 0x1130 = 4400)
Uso: python3 replay_B_cmd47_battle.py   (dalla radice del repo)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tests'))
import native_after_move_cases as native  # noqa: E402

f = native.f
CTX = 0x10C5A0
PHASE = 0x111CA0
ATT_SLOT, DEF_SLOT = 0x10C5BC, 0x10C5C0   # slot attaccante / difensore (globali -0x3A44 / -0x3A40)


def subject(side):
    return 0x10C5CC + side * 56


def setup(phase, a0_side, card, record_side, key=258, e0ba4=1, eee90=0, att_slot=1, def_slot=3):
    native.setup()
    f.EXTRA_CODE_RANGES += ((0x36A80, 0x370D8),)
    f.EXTRA_WRITE_RANGES += ((PHASE, PHASE + 4),)
    f.EXTRA_ENDPOINTS.update({0xBA2F4: 0, 0xBBDDC: 0, 0x49E40: 0, 0xFC1C0: 0,
                              0xE0BA4: lambda uc, a: e0ba4,
                              0xEEE90: lambda uc, a: eee90,
                              0xBD1CC: 0, 0xCD700: 0, 0xC14B4: 0})
    f.NATIVE_HELPERS.discard(0xCD700)
    f.put(PHASE, phase)
    f.put(CTX + 4, 1 - a0_side)                               # variabile lato (-0x3A5C), come nei test 5G10.310
    f.put(CTX + 8, 0)                                         # gate (-0x3A58) deve essere 0
    f.put(ATT_SLOT, att_slot)
    f.put(DEF_SLOT, def_slot)
    for side in (0, 1):
        f.put(subject(side) + 12, key)
        f.put(subject(side) + 16, 0)
        f.put(subject(side) + 44, 0)
    f.put(subject(record_side) + 16, card)


def run_case(a0_side, **kw):
    setup(a0_side=a0_side, **kw)
    f.calls.clear()
    native.call(0x36A80, (a0_side,))
    cmd47 = [(a[0] & 0x7FFF, bool(a[0] & 0x8000), a[1], a[2], a[3])
             for pc, a in f.calls if pc == 0xCD700 and (a[0] & 0x7FFF) == 0x47]
    helper = [pc for pc, _ in f.calls if pc == 0xBD1CC]
    return cmd47, helper


def run():
    n = 0
    for a0 in (0, 1):
        # --- 0x36E78: fase 1, record avversario (lato 1-a0), carta 0x1130, limite 3 sul slot attaccante
        for e0, ee, want in ((1, 0, True), (1, 7, False), (0, 0, False)):
            cmd, helper = run_case(a0, phase=1, card=0x1130, record_side=1 - a0, e0ba4=e0, eee90=ee,
                                   att_slot=1)
            if want:
                assert cmd == [(0x47, bool(a0), 1, 3, 0)], (a0, cmd)
                assert helper, "CMD 0x2E (BD1CC) deve precedere il CMD 0x47"
            else:
                assert cmd == [], (a0, e0, ee, cmd)
            n += 1
        # carta diversa nello stesso ramo: nessun CMD 0x47
        cmd, _ = run_case(a0, phase=1, card=0x1131, record_side=1 - a0)
        assert cmd == []; n += 1
        # --- 0x36CCC: fase 1, record di lato a0, carte 0x1135 e 0x112F, limite 5 sul slot difensore
        for card in (0x1135, 0x112F):
            for e0, want in ((1, True), (0, False)):
                cmd, helper = run_case(a0, phase=1, card=card, record_side=a0, e0ba4=e0, def_slot=3)
                if want:
                    assert cmd == [(0x47, bool(1 - a0), 3, 5, 0)], (hex(card), a0, cmd)
                    assert helper
                else:
                    assert cmd == [], (hex(card), a0, cmd)
                n += 1
        cmd, _ = run_case(a0, phase=1, card=0x1130, record_side=a0)     # 0x1130 sul lato a0 non attiva il limite 5
        assert [c for c in cmd if c[3] == 5] == []; n += 1
        # fase 0: passata preliminare, nessun CMD 0x47 e fase che avanza a 1
        cmd, _ = run_case(a0, phase=0, card=0x1130, record_side=1 - a0)
        assert cmd == [] and f.word(PHASE) == 1; n += 1
    print("PASS B: %d casi del frame di battaglia (limite 3 per 0x1130, limite 5 per 0x1135/0x112F)" % n)


if __name__ == '__main__':
    run()
