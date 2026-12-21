# Existing Spell modification — v0.4

The former v0.2 `TF1_SPELL_DEFINE_*` action-template macros have been **removed**
from the recommended authoring API, because adding one macro per effect type
cannot scale. Card files now use **one registration point** and at most four
semantic C functions: `spell_conditions`, `spell_cost`, `spell_select`, and
`spell_resolve`. An absent cost or condition is `NULL`, not a no-op native hook.

See `TF1_FOUR_PHASE_SPELL_API.md` for signatures, rules, and examples.

The preserved regression matrix is `src/cards/card_4344.c` through
`card_4350.c`; only existing original card IDs are overridden. The native
backend, module entrypoint, scoped list builder, and MIPS bridges are unchanged.
This update is host-tested only; in-game validation is pending.
