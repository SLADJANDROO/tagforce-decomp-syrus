#!/usr/bin/env python3
"""Lotto A: replay MIPS dell'originale EU per CMD 0x38 (riscrittura record di relazione).

Catena: scansione 0xBD0F4 -> 0xC1C10 -> producer 0xC1848 -> 0xCD700 (FIFO)
        -> dispatcher 0xCD8C4 -> consumer 0xD15FC -> riscrittore 0xD98D8.
Uso: python3 replay_A_cmd38.py   (dalla radice del repo; richiede il PRX EU locale)
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / 'tests'))
from native_after_move_cases import call, drain, enable, f, setup  # noqa: E402

BASE = 0x10E4EC
TABLE = BASE + 0x276C          # record da 8 byte: +0 ref, +2 classe (nibble basso), +4 valore, +6 next
PACKET, PENDING, ACTIVE = 0x10D0C0, 0x10D8C8, 0x10D8CC
SCAN_FN, PRODUCER, CONSUMER, REWRITER = 0xC1C10, 0xC1848, 0xD15FC, 0xD98D8


def slot_addr(side, slot):
    return BASE + side * 0xFAC + 0x30 + slot * 20


def record(idx):
    a = TABLE + idx * 8
    return dict(ref=f.u.mem_read(a, 2), cls=f.u.mem_read(a + 2, 1)[0] & 0xF,
                hi=f.u.mem_read(a + 2, 1)[0] >> 4,
                value=int.from_bytes(f.u.mem_read(a + 4, 2), 'little'),
                nxt=int.from_bytes(f.u.mem_read(a + 6, 2), 'little'))


def put16(a, v): f.u.mem_write(a, int(v).to_bytes(2, 'little'))


def build(owner_side, owner_slot, cls, tgt_side, tgt_slot, tgt_card,
          tgt_flag38=1, tgt_flags40=0, value=0, rec_idx=3):
    """Slot proprietario con 1 record; il bersaglio e' in (tgt_side,tgt_slot)."""
    setup()
    f.EXTRA_CODE_RANGES += ((0xC1C10, 0xC1E50), (0xC1848, 0xC1884), (0xD15FC, 0xD1660),
                            (0xD98D8, 0xD9994), (0xCD8C4, 0xCD9AC))
    f.EXTRA_WRITE_RANGES += ((TABLE, TABLE + 0x400), (PACKET, PACKET + 0x20),
                             (0x10D8C8, 0x10D8DC), (BASE + 0x30, BASE + 0x2000))
    f.u.mem_write(TABLE, b'\0' * 0x400)
    owner = slot_addr(owner_side, owner_slot)
    put16(owner, 5098)                         # carta del proprietario (non letta dal ramo)
    put16(owner + 0x0A, rec_idx)               # testa della catena
    tgt = slot_addr(tgt_side, tgt_slot)
    put16(tgt, tgt_card)
    put16(tgt + 8, tgt_flag38)
    f.put(tgt + 0x10, tgt_flags40)
    ref = tgt_side | (tgt_slot << 8)
    r = TABLE + rec_idx * 8
    put16(r, ref)
    f.u.mem_write(r + 2, bytes([cls]))
    put16(r + 4, value)
    put16(r + 6, 0)
    f.snapshot_queries[(0xDF3F0, (tgt_side, tgt_slot))] = tgt_card
    f.put(PENDING, 0)
    f.put(ACTIVE, 0)


def scan(side, slot):
    f.calls.clear()
    call(SCAN_FN, (side, slot))
    return [a for pc, a in f.calls if pc == 0xCD700]


def apply_fifo():
    f.put(ACTIVE, 1)
    call(0xCD8C4, ())


def run():
    f.NATIVE_HELPERS.discard(0xCD700)
    pkts = []

    # Positivi: Manipola Mente 0x1877 e Ammaliatrici 0x18BF-0x18C2 con record classe 7/6/10
    for card in (0x1877, 0x169A, 0x1466, 0x1322):
        for cls in (7, 6, 10):
            build(0, 2, cls, 1, 1, card, rec_idx=3)
            sent = scan(0, 2)
            assert len(sent) == 1, (hex(card), cls, sent)
            cmd, a1, a2, a3 = sent[0]
            assert cmd == 0x38 and a1 == (3 << 8 | 2) and a2 == 5 and a3 == 1, (cmd, a1, a2, a3)
            pkts.append((hex(card), cls, hex(cmd), hex(a1), a2, a3))
            f.u.mem_write(PACKET, int(0x38).to_bytes(2, 'little') + a1.to_bytes(2, 'little')
                          + a2.to_bytes(2, 'little') + a3.to_bytes(2, 'little'))
            f.executed.clear()
            apply_fifo()
            assert {CONSUMER, REWRITER} <= f.executed, 'consumer/riscrittore originali non eseguiti'
            r = record(3)
            assert r['cls'] == 5 and r['value'] == 1, (hex(card), cls, r)
            # creazione: word0 passa da coordinate (lato | slot<<8) all'ID carta del bersaglio
            assert int.from_bytes(r['ref'], 'little') == card, (hex(card), r)
            # idempotenza: stesso pacchetto una seconda volta
            apply_fifo()
            assert record(3) == r

    # Transizioni distinte del riscrittore 0xD98D8 (pacchetto iniettato, indice record 3)
    def inject(cls, value, slot=2, idx=3):
        f.u.mem_write(PACKET, (0x38).to_bytes(2, 'little') + (slot | idx << 8).to_bytes(2, 'little')
                      + cls.to_bytes(2, 'little') + value.to_bytes(2, 'little'))
        apply_fifo()
    build(0, 2, 7, 1, 1, 0x1877, value=9)
    inject(5, 1)                                   # creazione 7 -> 5
    created = record(3); assert created['cls'] == 5
    inject(5, 0)                                   # rinnovo: classe <6 gia' presente, ref invariato
    renewed = record(3)
    assert renewed['cls'] == 5 and renewed['ref'] == created['ref'] and renewed['value'] == 0
    inject(0, 0)                                   # rimozione: a3 == 0 azzera word0, classe 1
    cleared = record(3)
    assert int.from_bytes(cleared['ref'], 'little') == 0 and cleared['cls'] == 1 and cleared['value'] == 0
    print("  transizioni: crea", created, "| rinnova", renewed, "| rimuove", cleared)

    # Negativi: nessun CMD 0x38
    build(0, 2, 5, 1, 1, 0x1877); assert scan(0, 2) == []                 # classe 5 gia' riscritta
    build(0, 2, 7, 1, 1, 0x1877, tgt_flag38=0); assert scan(0, 2) == []   # bersaglio senza +0x38
    build(0, 2, 7, 1, 1, 0x1877, tgt_flags40=1 << 5); assert scan(0, 2) == []  # bit5 di +0x40
    build(0, 2, 7, 1, 1, 0x0001); assert scan(0, 2) == []                 # carta non di controllo
    build(0, 2, 7, 1, 1, 0); assert scan(0, 2) == []                      # slot bersaglio vuoto
    print("PASS A: %d positivi (carta, classe, pacchetto) e 5 negativi" % len(pkts))
    for p in pkts[:3]:
        print("  ", p)


if __name__ == '__main__':
    run()
