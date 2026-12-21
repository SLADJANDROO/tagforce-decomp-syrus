# Existing Spell overrides

One `card_<existing-id>.c` per original Spell ID. Every new or modified card
uses `include/tf1_spell_program.h` and `TF1_SPELL_REGISTER` with up to four
small C functions: `spell_conditions`, `spell_cost`, `spell_select`, and
`spell_resolve` (optional conditions/cost/selection are NULL in the native registration).

The fifth native `accept_candidate` callback and off-field candidate
registration are generated from `Tf1SpellSelection`; do not hand-code these
for each card. Reuse `tf1_api` operations and `Tf1CardFilter` before adding
shared helpers. Never add a per-effect registration macro.

The build accepts only IDs verified to be original Spell cards with a unique
native main effect group in `research/effect_map_tf1_eu.csv`. It is not yet
possible to rewrite an effect spanning multiple groups and secondary policies.

See `docs/TF1_FOUR_PHASE_SPELL_API.md` and the four-phase discard-cost example.
