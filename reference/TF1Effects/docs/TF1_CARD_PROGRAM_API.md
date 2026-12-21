# Common card program API — experimental, HOST TESTED

`tf1_card_program.h` reuses the existing selection/cost implementation. It
accepts original mapped main groups for known card kinds (Monster/Spell/Trap).
This is registration support, not a claim of complete mechanics or timing.

Declare selection using TF1_CARD_TARGETS_NONE/FIELD. Declare named programs
with TF1_CARD_PROGRAM(ID, KEY, GROUP, SELECTION, CONDITIONS, COST, SELECT, RESOLVE).
Compose an array of those programs and register it with
TF1_CARD_REGISTER_PROGRAMS(ID, NAME, PROGRAMS). An original group mask generated
from the EU map rejects nonexistent contexts at compile time. The native
registry rejects duplicate groups and null local resolvers before publication.
Unregistered groups fall back to the original engine.

The known Monster 4468 has original groups 1 and 2 and is an isolated host test
fixture. It is not installed in PPSSPP. No subtype-based group inference occurs.

Limitations still requiring work:
- The all-card source gate validates literal IDs and original main groups;
  the legacy Spell macro still rejects non-Spells and ambiguous main groups.
  Registering a Monster or Trap does not validate its timing or secondary policy.
- OFFFIELD programs use a `Tf1CardCandidateRoute` array with
  `TF1_CARD_CANDIDATE_ROUTE(KEY)` and
  `TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(ID, NAME, PROGRAMS, ROUTES)`.
  The backend scopes the current EffectContext during feasibility and selector
  execution, then restores it. Enumeration without a matching context or route
  adds no candidates. Group extraction follows the native lookup, including
  the group-2/event-0x23 proxy. Only host simulation currently proves these
  contextual routes; live validation is required before promotion.
- Trigger admission, secondary policy, persistent lifetime, equipment and
  negation semantics are not created by registering callbacks.
- Original groups do not prove every effect can be replaced independently.

The live-tested Spell interface and the installed Deck-to-Hand PRX are retained.
