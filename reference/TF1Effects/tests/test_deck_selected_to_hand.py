#!/usr/bin/env python3
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT/'scripts/codex'))
from audit_deck_selected_to_hand import audit
blob=(ROOT/'originals/gmodule/libduel_eng.prx').read_bytes();r=audit(blob)
assert r['g1_branch_card_id']==6092 and r['move_command']==63
assert r['notify']['code']==26 == r['graveyard_contrast']['notify_code']
for bad in (b'',blob[:-1],bytes([blob[0]^1])+blob[1:]):
 try:audit(bad)
 except ValueError:pass
 else:raise AssertionError('Unverified original accepted')
# Reproduce audited shift widths: serial has nine bits, independent of card ID.
def native_key(entry):
    first=entry[1]
    second=int.from_bytes(entry[2:4],'little')
    upper=(((second<<18)&0xFFFFFFFF)>>24)<<1
    return upper+(((first<<26)&0xFFFFFFFF)>>31)
for serial in range(512):
    # Same printed card ID, different physical serial, unrelated high flags.
    entry=bytearray((0x34,0x12,0,0))
    entry[1]=(entry[1]&~0x20)|((serial&1)<<5)
    entry[2:4]=(((serial>>1)<<6)|0x8001).to_bytes(2,'little')
    assert native_key(entry)==serial
print(f"PASS Deck-to-hand:{r['anchors']} exact anchors; native Deck candidate copy, physical-key search, separate shuffle, card-gated G1 versus1A notification")
