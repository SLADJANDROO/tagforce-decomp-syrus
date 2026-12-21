# Physical field identity and relation creation — HOST TESTED, LIVE PENDING

`tf1_relations.h` captures identities for all 11 field positions, including
Spell/Trap positions. Snapshot contains Card ID, 9-bit serial and coordinates.
Revalidation compares both ID and serial; coordinates alone are insufficient.
This snapshot is not a native CardRef operand or summon-history record.

`tf1_capture_effect_source_identity(ctx, out)` checks the effect's recorded
source against the current field occupant, including its 9-bit serial. It
rejects off-field source locations and a different ID or serial, leaving the
output unchanged on failure. This prevents an effect referring to a departed
card from accidentally modifying a replacement in the same position. A
negated/terminal context can still identify its source; these flags are not
used as proof of activation legality. Revalidate the resulting snapshot before
each later operation, and do not treat the finite serial as a permanent ID.

Host tests cover matching Spell/Trap position 10, mismatched ID/serial,
off-field positions, unrelated context flags, invalid inputs and unchanged
output on failure. Native context-source decoding and field identity use the
already audited layouts; this composed helper is not yet runtime-proven.

Identity decode follows the original secondary scanner 10DE4..10E08:
ID = first halfword & 0x1FFF; serial = ((second halfword >> 6) & 255)*2
+ bit13 of the first halfword. This layout is backend-private.

`effect_create_card_relation(ctx, source_identity, target_identity, kind)`
revalidates both instances, rejects invalid kinds and identical coordinates,
and dispatches native C1884. Native coordinates are player | (position << 8).
Native classes 10 EQUIPMENT and 11 UNION remain hidden behind semantic enums.
The notification/controller argument follows the verified Equip caller 93BF4..
93C24. The function's OK means command dispatch, not confirmed allocation.

C1884's ABI and class domain match the original binary and historical relation
architecture. It emits command **0x42** (hexadecimal, decimal 66) and event 0x18
through native code. This is a shared gameplay helper, not a neutral record
allocator: it retains source-ID 5098 setup and eligible target-ID 5059/6251
branches, with calls to C4E64/C4EBC, 49E40 and C0B88. Their exact gameplay
semantics are not inferred here. Custom effects on those cards inherit these
native behaviors. This adapter does not provide complete custom Equip target
legality, movement, stat formulas or Union summon procedures. Those require
separate lifecycle/legality adapters. Verified anchors and scope are recorded
in research/source_bound_record_abi.json.

Host tests exercise coordinate packing, both classes, serial changes, invalid
sources/kinds, self-relation rejection and no dispatch on failure. PSPDEV module
compiles with -Werror. This adapter has not been exercised live in this SDK.
The installed baseline plugin is unchanged.

## Transfer an existing relation

`effect_attach_card_relation(ctx, source, target, kind)` is the alternative
for custom attachment semantics. It validates both field instances, emits
CD700 command 0x42 with source/target coordinates and class 10 or 11, then
queues relation-established event 0x18 through A9E94. It omits the shared
C1884 helper's per-card source setup and target reactions; authors must supply
the intended rules. The command handler D4534 preserves native animation and
attaches a record to the target using the packed source coordinates as key
and zero as value. This does not install a custom stat consumer or formula.

OK means command/event dispatch, not guaranteed queue capacity, allocation,
completion or legality. Host tests verify packing, call order, both classes,
invalid/self/replaced sources and no dispatch on rejection. Original command
table and handler anchors are checked by the source-bound static audit. Native
animation, event admission and relation lifetime remain live pending.

`tf1_capture_related_target_identity(source, out)` exposes native DA350 lookup
as a validated snapshot. It first verifies the source ID/serial, rejects missing
relations and malformed coordinates, then captures the current target occupant.
Empty targets fail; output is unchanged on failure. This is useful for authored
effects acting on an equipped monster without persisting a selection pointer.
It reports current native relation state, not the target's historical serial at
attachment time or proof of equip legality. Revalidate before later use.
Host tests cover successful lookup, absent/invalid/empty targets, invalid inputs
and replaced source rejection before native dispatch. Live validation pending.

`effect_retarget_card_relation(source_identity, new_target_identity)` revalidates
both live instances, checks an existing relation through native DA350 and calls
C1AD0(source_coordinates, new_target_coordinates). The original helper recovers
the class with DA1DC, removes the old source-bound attachment through C15C4 and
recreates it with C1884 using the recovered class. No card-specific copying of
Equip/Union state is introduced. See research/relation_retarget_abi.json.

Unlike native C1AD0's fallback, the adapter does not create default Equipment
when the source has no relation. Retargeting to the already-related target is a
no-op. Identity mismatch, missing relation and invalid coordinates reject before
command dispatch. Host tests cover these cases; PSPDEV compile with -Werror
passes. Gameplay retarget legality and runtime behavior remain unverified here.

## Remove a source-bound attachment

`effect_remove_source_bound_records(source_identity, target_identity)` validates
both instances, queries native DA1DC and dispatches C15C4(target_player,
target_position, source_coordinates, 1). Native removal matches source-bound
classes >=6, not just one Equip/Union relation; dependent source modifiers may
be removed together. Other sources and self-bound properties are outside this
match. Neither card is moved or destroyed. No custom passive installer is used.

The original query filters records by class nibble and source player/position.
Missing relation, changed identity, empty target and self-relation are rejected.
ABI anchors: research/source_bound_remove_abi.json. Host tests and PSPDEV module
compile pass; no live relation-removal result exists for this SDK yet.

Field snapshots track the native 9-bit serial and ID; they are intended for
immediate operation guards. They do not replace native persisted CardRef
identity/generation or provide unlimited-lifetime protection against serial wrap.
