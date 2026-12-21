# Face-down position operation — HOST/STATIC TESTED, LIVE PENDING

`effect_set_monster_facedown(context, target_identity)` adds a new effect family to the SDK: setting a live face-up monster to face-down Defense through the original Book of Moon helper C2A10. It validates Monster Zone coordinates, revalidates card ID/serial, rejects covered/unknown face state and forwards the actual native context. It never writes field flags directly.

The helper retains native FC160 classification, the card4957/E0F04 gate, E7FD8 applicability and C2038/C24E4 branches. These branches preserve original card-specific exceptions and position/notification handling. Their existence is not a claim that every exceptional monster can be set, or that every timing window is legal. Authors supply activation/target legality using the common four phases. OK means native helper dispatched, not a confirmed position change; no reliable universal native outcome boolean was inferred. This is a concrete face-down operation, not a universal switch-position/Flip Summon procedure.

Host tests cover actual context pointer forwarding, stale identity, already-covered/unknown state, invalid zones/players and missing/overflowing engine address. `python3 tools/audit_position.py ORIGINAL_PRX` verifies 15 original instruction anchors and the exact EU module hash. Full PSP compilation passes. Live behavior, exceptional targets, event timing and cleanup interactions remain pending.

The combined new-path probe carries this operation on Red Medicine/Pozione Rossa 4345, selecting only face-up targetable monsters. Damage/recovery on Dian Keto and the dynamic Shadow Spell provider remain in the same package. Completed Monster/Counter tests are excluded. Single live checklist: release/integration_live_probe/TEST.md.

## Token exclusion and reveal extension

Tokens (native kind9) and unknown kinds are excluded by a shared selection gate and by the face-down operation itself. This fixes the user-reported illegal Token selection; previous normal-target behavior was confirmed. `effect_reveal_monster` adds the native C2038(ctx,player,position,1) path observed in Swords/Dark Piercing Light and Book of Taiyou. It rejects stale/non-Monster/face-up targets. Host tests and 20 original anchors pass. New reveal/Flip-event behavior and Token exclusion require the position_extensions_live_probe live test. No manual Flip Summon is synthesized.
