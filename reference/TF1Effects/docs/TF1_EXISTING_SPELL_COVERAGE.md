# Existing Spell rewrite coverage and work queue (v0.4)

## Inventory

Source: `research/effect_map_tf1_eu.csv`, an archived TF1 EU effect
registration table. The audit script `tools/audit_existing_spell_coverage.py`
filters `kind==13`, then groups by external Card ID. This is an **effect-map
inventory**, not every Spell in the complete game card database and not a
classification of detailed effect text.

- 506 distinct Spell Card IDs with mapped effect registrations.
- 554 Spell main registration rows.
- 47 of those IDs appear in multiple main effect groups.
- 429 of those IDs have at least one secondary-group reference.
- Of the 506 IDs, **429 have exactly one identifiable main group** (group
  0, 1, 2 or 3), **47 have multiple main groups**, and **30 have none in the
  source map**. The authoring macro now uses a generated, unambiguous native
  main-group constant; multiple/missing registrations fail closed.
- 7 existing Spell IDs (4344–4350) currently compile as test-carrier overrides.

Detailed machine-readable list: `research/existing_spell_inventory.csv`.

## Backend coverage matrix

| Family | Status | What exists / missing |
| --- | --- | --- |
| Native single-stage resolution (draw / gain LP) | implemented adapter, past runtime evidence for primitives | No-target binding newly host-tested, needs PSP confirmation |
| Cost: discard, pay LP, Release | existing adapters and tests | Phase state must be respected |
| Field single-target effects (destroy/banish/bounce/move) | existing adapters and tests | Requires native legality gate and revalidation |
| Deck/GY/Banished selection and move to Hand | previous tested mechanisms | New authoring wrapper host-tested |
| Deck Special Summon: standard/ignore conditions | scoped existing profiles | Do not generalize to arbitrary procedures |
| No-target action composition | v0.4 host-tested | Asynchronous/atomic behavior not implied |
| Unrestricted off-field list | v0.4 host-tested | Explicit `ACCEPT_ANY` only |
| Continuous / equip / field persistent policies | NOT supported generically | RuntimeEffectRecord and relation lifetime needed |
| Quick-Play chain windows | NOT supported generically | Native trigger and legality routing needed |
| Ritual Spells | NOT supported generically | Tribute/material chooser and summon procedure needed |
| Unique native main-group binding | v0.4 generated + host-tested | The group is recovered from the EU effect map; not hardcoded to 0 |
| Secondary registries / multiple groups | NOT covered by four-phase adapter | Per-card effect routing/lifecycle remains to implement |
| Arbitrary existing effects across all 506 IDs | NOT validated | Requires semantic coverage audit per card |

## Constraints that cannot be inferred from subtype

The `kind` and other card metadata remain in the original database, but this
only preserves pre-existing card identity and some built-in game rules. It
does **not** automatically create, remove, or retarget `RuntimeEffectRecord`
policies; it does not guarantee vanilla secondary registrations will coexist
correctly with a replaced main effect. Each such mechanism must be measured
and given a native adapter before it can be called generic.

## Next engineering milestones

1. Introduce and validate a unified secondary-policy registration backend,
   without modifying the four authored function signatures.
2. Implement native lifetime management for persistent effects, first a
   narrowly verified continuous/equip family.
3. Route Quick-Play timing and chain legality through verified engine events.
4. Route Ritual material/summon procedures through native adapters.
5. Validate replacements against representative existing Spell IDs from each
   family, plus the game UI regressions (including free Graveyard browsing).

Never claim all Spells supported until actual semantic paths are implemented
and validated on real PPSSPP/PSP duel flows.
