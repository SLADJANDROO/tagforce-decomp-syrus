#!/usr/bin/env python3
"""Lotto C: replay MIPS dell'originale EU per la richiesta G1 raw 8 a 0xBACCC.

0xBACCC sta nella scansione 0xBAB84 (chiamata da 0xBCE50 dentro 0xBCCF4): percorre gli slot 5..9 di
entrambi i lati cercando la carta 0x1403. Il soggetto pubblicato e' la carta Magia/Trappola stessa.
Uso: python3 replay_C_special_baccc.py   (dalla radice del repo)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tests'))
import native_after_move_cases as native  # noqa: E402

f = native.f
BASE = 0x10E4EC
TURN = 0x111C60            # lw 0x1c60 dal registro 0x110000
SCAN, CARD = 0xBAB84, 0x1403


def slot_addr(side, slot):
    return BASE + side * 0xFAC + 0x30 + slot * 20


def put_slot(side, slot, card=CARD, key=0, stored=0, f38=1, f40=0):
    a = slot_addr(side, slot)
    f.put(a, card | (key & 1) << 13 | (key >> 1) << 22)     # descrittore: id | chiave fisica
    f.put(a + 8, f38)                                        # +0x38
    f.put(a + 0x0C, stored)                                  # +0x3C valore salvato
    f.put(a + 0x10, f40)                                     # +0x40 flag


def setup(turn=0):
    native.setup()
    f.EXTRA_CODE_RANGES += ((0xBAB84, 0xBAD2C),)
    f.EXTRA_ENDPOINTS.update({0x49E40: 0, 0xC4E64: 0})
    f.NATIVE_HELPERS.discard(0x49E40)
    f.put(TURN, turn)
    for side in (0, 1):
        for slot in range(5, 10):
            a = slot_addr(side, slot)
            f.u.mem_write(a, b'\0' * 20)


def scan():
    f.calls.clear()
    ret = native.call(SCAN, ())
    reqs = [a for pc, a in f.calls if pc == 0x49E40]
    clears = [a for pc, a in f.calls if pc == 0xC4E64]
    return ret, reqs, clears


def decode(req):
    hdr, serial, payload = req[:3]
    return dict(raw=(hdr >> 25) & 0x3F, side=hdr >> 31, slot=(hdr >> 16) & 0x1F, card=hdr & 0xFFFF,
                serial=serial, stored=payload & 0x1FF, side_bit=(payload >> 9) & 1)


def run():
    n = 0
    # positivo: un solo slot, entrambi i lati, tutti gli slot 5..9, chiavi fisiche diverse
    for side in (0, 1):
        for slot in range(5, 10):
            for key in (0, 1, 258, 511):
                for turn in (0, 1):
                    setup(turn)
                    put_slot(side, slot, key=key, stored=0x57)
                    ret, reqs, clears = scan()
                    assert ret == 1 and len(reqs) == 1 and len(clears) == 1, (side, slot, key, ret, reqs)
                    d = decode(reqs[0])
                    assert d['raw'] == 8 and d['card'] == CARD and d['side'] == side and d['slot'] == slot
                    assert d['serial'] == key and d['stored'] == 0x57 and d['side_bit'] == side, d
                    assert clears[0][1:3] == (slot, 0)       # CMD 0x3A: azzera il valore salvato prima
                    n += 1
    # due copie dello stesso ID: due richieste, ciascuna col proprio lato, slot e seriale
    setup(0)
    put_slot(0, 6, key=10, stored=1)
    put_slot(1, 8, key=300, stored=2)
    ret, reqs, clears = scan()
    got = sorted((decode(r)['side'], decode(r)['slot'], decode(r)['serial'], decode(r)['stored']) for r in reqs)
    assert ret == 1 and got == [(0, 6, 10, 1), (1, 8, 300, 2)], got
    n += 1
    # negativi: nessuna richiesta
    cases = {
        'altra carta': dict(card=0x1404, stored=5),
        'valore salvato 0': dict(stored=0),
        'slot 4 (zona mostri)': None,
        '+0x38 = 0': dict(stored=5, f38=0),
        '+0x40 bit1': dict(stored=5, f40=1 << 1),
        '+0x40 bit5': dict(stored=5, f40=1 << 5),
    }
    for name, kw in cases.items():
        setup(0)
        if kw is None:
            put_slot(0, 4, stored=5)
        else:
            put_slot(0, 6, **kw)
        ret, reqs, _ = scan()
        assert ret == 0 and reqs == [], (name, ret, reqs)
        n += 1
    # contrasto: con +0x38 diverso da bit0 il flag +0x40 non blocca (l'espressione e' bit-a-bit)
    setup(0)
    put_slot(0, 6, stored=5, f38=2, f40=1 << 5)
    _, reqs, _ = scan()
    assert len(reqs) == 1; n += 1
    print("PASS C: %d casi; raw 8 con soggetto = carta S/T 0x1403 (non un mostro evocato)" % n)


if __name__ == '__main__':
    run()
