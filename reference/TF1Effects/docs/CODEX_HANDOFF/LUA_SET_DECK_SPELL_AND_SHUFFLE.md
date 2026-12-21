# 5G10.104 — Selected Deck Spell Set with native continuation

Status: implemented typed Lua descriptor and C continuation; host/static
validation, PSPDEV results in CODEX_PROGRESS.md. Not game-proven. No emulator,
ISO or user profile is accessed under the current static-analysis scope.

```lua
return effect {
  target = {zone="deck", player="self", count=1, kind="nonfield_spell"},
  resolve = {native="set_deck_spell_and_shuffle"},
}
```

This specific procedure reuses G0/G3 registration, native candidate enumerator,
slot2 feasibility and slot4 scoped selector, including physical identity and
reindex validation. Exactly one own non-Field Spell from Deck is required.
No worker resolve function is replayed. It does not create another event bus.
The existing 103 method ctx:set_selected_deck_spell() is unchanged and still
only submits Set; this new descriptor sequences Set and shuffle across calls.

Costs, condition functions, triggers, observe, dynamic targets, wrong zone,
missing/wrong kind, extra resolve keys and unknown procedure names are rejected.
Existing standalone shuffle_all_banished syntax still forbids targets; old
runtime function syntax and its selection remain compatible. No new native
opcode/event meaning is introduced. Procedure ID2 is plugin metadata.

## State contract

- Entry native phase80: revalidate selected Deck reference/owner/type; call
  existing effect_set_selected_deck_spell(ctx,0). On acceptance, store marker
  0x5354|controller in context operand[4] and return7F. A failed Set returns0
  without shuffle. Full S/T capacity/type checks remain in the existing SDK.
- Entry80 retried with pending marker: return7F without another Set.
- Reentry7F with matching pending controller: clear marker BEFORE submitting
  effect_shuffle_deck_for_player(controller); return0, including on failure.
- Repeated7F after consumption, absent marker, changed actor and unexpected
  phase cannot submit another shuffle. Unexpected phase clears matching pending
  state. Invalid context counts or missing module fail closed.

Slot4 selection clears private pending state before each native selector call,
so a reused frame cannot skip a fresh Set. Invalid context/engine and actor
errors clear a pending marker on completion.

Marker uses unused inline cell4 in the existing24-byte context; selected operand0
and counts1/1 are preserved. There is no global pending-effect pointer, global
last card, shared phase scratch modification or private scheduling loop. The
native frame owns10CF88 and stores callback returns. Context marker is private
plugin state, not an invented Konami bit or native semantic. No rollback or
retry is promised when a native request fails.

The selection feasibility callback checks candidate availability, not all Set
legality. SDK resolution rechecks full S/T field and actual card type. This is
not a complete named-card clone: no Ancient Gear Drill activation lock, cost,
condition or continuous/player restriction is inherited.

## REA and original instruction evidence

Private EU PRX SHA256:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
REA6.9.0 CLI local read-only PSPDEV objdump provider, no uploads, original ELF
unmodified. Retained records in build/evidence/5g10_104:

| Record | Range | Evidence ID |
|---|---|---|
| rea-set-phases.json | F1B00..F1C0C | ev_9b32654f6a2f78372086c24b5bbfd526dca7b8f856ca1a5b9706e109d22b62bb |
| rea-shuffle-packet-complete.json | C05F8..C0628 | ev_a530d960115740771ce5d163f9b6bb61fc6a60a9ccb9baec247b1912f8ec6105 |

Both complete, exit0, untruncated, unchanged hash. Earlier shorter shuffle record
stopped before jump delay slot; the complete record includes C0624 (a3=0).

Positive original: registration6574 Trivella-Ingranaggio Antico resolves at
F19E0. Phase126 builds sourceDeck13 request, JALC440C atF1B48 (0C031103),
zero final two EABI args; F1B54 returns125. Phase125 callsC14B4 atF1B6C,
additional native bookkeeping and returns100 atF1BCC. Phase100 callsC05F8
atF1BEC (0C03017E), returns0 atF1BF4. This establishes separate callback
invocations for Set and shuffle. Counterexample: wrong phase124 falls through
with0/no imports; direct Set packet alone does not imply shuffle or lock.

C05F8 reads native seed at111C58, builds opcode54 with player bit15,
seed low/high halves in a1/a2; C0620 tail-jumpsCD700, delay slotC0624 setsa3=0.
No private RNG, new card-name dictionary or seed manipulation is introduced.
Original source-key extraction from the controlled cursor uses byte1 bit5
(descriptor bit13) plus halfword2 bits6..13, preserving nine physical-key bits.

Existing scheduler evidence: NATIVE_RESOLVER_CONTINUATIONS.md and
NATIVE_DEFERRED_RESOLVER_PROTOCOL.md reconstruct80 initialization, exact nonzero
return storage to10CF88 and stage6 retention. New code uses this protocol but
compresses the original card's separate lock phase away (80->7F->0).

LIMIT: callback reentry/order and queue submission are not evidence of consumer41
completion, final zone, animation, RNG or real admission. This milestone yields
between requests; it does not claim a placement receipt. Native command drain
and arbitrary nested scheduling remain outside the host proof. Existing G1
readiness and optional hooks are untouched.

## Tests

python3 tests/test_lua_set_shuffle.py executes real Lua compiler, registry,
selector/backend and production continuation against controlled SDK imports.
G0/G3, both players, reindex, owner/key/type/zone/count/arity/phase/engine failures,
duplicate entry/resume, stale-marker reset, failed shuffle consumption, two copied
same-ID/different-key contexts and old syntax compatibility.
No game consumer is mocked as if it had been observed.

python3 tests/test_native_set_shuffle_phases_mips.py executes unchanged F19E0,
C440C and C05F8 in12 key/owner scenarios with controlled native cursor/imports/
queue. Checks126->125->100->0, wrong-phase negative and separate lock. Unicorn
24Kc executes standard MIPS32r2 EXT unchanged; this is not Allegrex/VFPU or PSP
runtime emulation. Test inputs are synthetic, not captured duel state.

Additional regression: test_lua_native_procedure.py (legacy86),
test_lua_deck_set.py (103), test_5g5_runtime_context.py (flags),
bash scripts/codex/run_checks.sh --full; make all.
