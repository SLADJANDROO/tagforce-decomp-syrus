# Tag Force 1 · Duel Engine
## Software requirements, architecture and verification specification

| Document control | Value |
|---|---|
| Identifier | TF1-DE-SPEC |
| Revision | 1.0.0 · 21 December 2026 |
| Status | Draft for engineering review. No implementation or release approval implied |
| Audience | Maintainers, implementing agents, independent reviewers, test engineers and future editor developers |
| Language | English for this specification, its examples, interface names and handoffs |
| Target | SyrusKyury/tagforce-decomp · North American ULUS-10136 |
| Source baseline | 1a3c270e60c0268a7ae7d4e3fd0f3f3a49f5311f |
| Supersedes | v0.5.0. See MIGRATION-STRATEGY.md for the decision and verification gates |
| Change authority | Project maintainer for scope, public contracts, fidelity exceptions and release decisions |

**Reading path.** Read sections 1–3 and 11 before claiming work. For a state change, read sections 4–6. For a content change, read sections 7–9. Select the corresponding tests in section 10. Section 12 defines the first deliverables and unresolved questions. Apply [C engineering gates](C-ENGINEERING-STANDARD.md) to all new production functions.

**Delivery target.** A player installs an original custom card by copying one directory. The game validates the definition, offers legal summons and effects, and lets a CPU opponent use the card without a custom strategy. A test runner reproduces the same decisions without graphics or audio. A future editor reads and writes the same format.

## 1. Scope, evidence and decision status

### 1.1 Vocabulary of authority

- **MUST** identifies an acceptance requirement. **SHOULD** permits a documented exception. **MAY** identifies an extension.
- **Observed** means supported by a source at the pinned revision. It does not imply a successful local game run.
- **Design** specifies the intended product. Interface examples describe proposed behavior only. The repository has no obligation to support them yet.
- **Open** means evidence or a decision is missing. Do not turn an open question into a compatibility claim. A synthetic fixture may exercise a proposed rule while its historical result remains unknown.

Priority within this plan is an explicit maintainer decision, then a versioned requirement, then a worked example. For historical behavior, record disagreements between original execution, C execution, reconstructed declarations and documentation. Do not silently choose a winner. Preserve both traces and request adjudication for the affected behavior.

### 1.2 Observed starting point

| Pinned evidence | Engineering consequence |
|---|---|
| [README](https://github.com/SyrusKyury/tagforce-decomp/blob/1a3c270e60c0268a7ae7d4e3fd0f3f3a49f5311f/README.md) | Browser and Electron share the web build. Verify basic duels separately from complex chains, traps and fusions. |
| [include/duel.h](https://github.com/SyrusKyury/tagforce-decomp/blob/1a3c270e60c0268a7ae7d4e3fd0f3f3a49f5311f/include/duel.h) | CARD_UID combines nine bits. DuelPlayer contains eleven field slots. DuelChain and DuelSummon expose distinct state. Fields marked uncertain remain hypotheses. |
| [Host linker](https://github.com/SyrusKyury/tagforce-decomp/blob/1a3c270e60c0268a7ae7d4e3fd0f3f3a49f5311f/tools/wasm_link.py) | Compile additional C17 objects separately and link with the threaded WASM32 build. Retain the native regression path. |
| [Module map](https://github.com/SyrusKyury/tagforce-decomp/blob/1a3c270e60c0268a7ae7d4e3fd0f3f3a49f5311f/docs/gmodules.md) | Start at libduel_eng. Inventory libduel_mgr orchestration and libduel_draw presentation as external consumers. |
| [Repository conventions](https://github.com/SyrusKyury/tagforce-decomp/blob/1a3c270e60c0268a7ae7d4e3fd0f3f3a49f5311f/AGENTS.md) | Re-read current instructions before repository work. The maintainer explicitly requested English for this artifact. This choice does not rewrite unrelated repository conventions. |

Prior European TF1Effects work can identify experiments. Every imported conclusion needs an American symbol, input and observation. Never copy EU addresses into the US adapter. A future agent starting at a newer commit MUST record its actual base and examine relevant changes since this baseline.

### 1.3 Scope boundaries

Include TF1 solo and Tag Duel behavior, original locally imported cards, custom definitions, deterministic decisions, Lua extensions, CPU assistance, replay and presentation cues. Exclude modern rulesets, story conversion, matchmaking, a graphical editor implementation and wholesale conversion of unrelated modules. The editor contract is in scope. Binary matching may diagnose a discrepancy but is not a release gate.

Do not commit game binaries, extracted assets, private saves or original game data. Use synthetic fixtures for public tests. Retain applicable notices. Record provenance separately for code, data and media.

## 2. Product requirements and acceptance map

All rows are design requirements. Test IDs refer to section 10. No row is marked implemented.

| ID | Required behavior | Evidence for acceptance |
|---|---|---|
| DE-01 | Preserve observable TF1 rules, including order and side effects, for every family with a migrated provider | T01, T02, T20 |
| DE-02 | Run a duel without a renderer, audio device, platform clock or PSP service in the core | T01, T24 |
| DE-03 | Track physical copies, zone incarnations, controllers, owners, participants and teams independently | T03, T04, T19 |
| DE-04 | Reject illegal or stale input before committing state, RNG or history | T05, T06 |
| DE-05 | Load original and custom cards through a common versioned definition model | T07, T08 |
| DE-06 | Support multiple summon routes, material assignments, substitution rules and recorded summon history | T09, T10 |
| DE-07 | Preserve activation, cost, targeting, priority, chain and battle timing | T11, T12, T13, T20 |
| DE-08 | Use one status lifecycle for continuous modifiers, temporary changes and copied effects | T14, T15, T16, T17 |
| DE-09 | Isolate invalid definitions, untrusted scripts and malformed optional media | T08, T17, T18, T23 |
| DE-10 | Offer legal CPU play without ai.lua and protect hidden information | T19, T21, T25 |
| DE-11 | Record versioned replay inputs and support deterministic comparison and recovery | T01, T06, T22, T26 |
| DE-12 | Provide portable data discovery and case-safe installation on Linux, Windows and macOS | T07, T24 |
| DE-13 | Keep catalog changes outside active duels and preserve missing IDs in saved decks | T08, T22 |
| DE-14 | Produce a diagnostic for every rejected definition and every controlled execution failure | T08, T17, T18, T23 |
| DE-15 | Represent all admitted effects without direct writes from Lua to engine state | T06, T11, T18 |
| DE-16 | Keep game-specific artifacts outside the portable core and preserve a tested C fallback between duels | T02, T24 |

## 3. Architecture and ownership

### 3.1 Proposed boundaries

Introduce C17 modules behind explicit headers. Keep existing compilation modes for legacy sources. Proposed paths are relative to the repository root.

| Boundary | Owns | Must never own |
|---|---|---|
| duel/core | Rules, identity, RNG, transitions, decisions, journal, canonical snapshots | Disk, sockets, UI, Lua runtime or borrowed legacy storage |
| duel/content | Discovery, import adapters, TOML validation, indexes, manifests | Live duel mutation |
| duel/lua | Script registration, sandbox, read views, validated command conversion | Rule arbitration, raw pointers, unrestricted host calls |
| duel/ai | Legal action ranking, heuristics and optional strategy evaluation | Hidden opponent state or authority to commit actions |
| duel/bridge | C capture, translation, provider resolution, version negotiation | Independent rule implementation |
| duel/cli | Validation, fixtures, trace comparison and reports | A second set of game rules |
| Presentation adapter | Localized text, card frames, artwork, summon and attack cues | Turn progression or random outcomes |

The core defines the interfaces it consumes. The host supplies implementations at startup. A rules evaluation requests a script through a bounded interface and receives typed proposed operations. Content parsing and media loading never occur in the transition loop. External adapters cannot hold mutable references to live core objects.

### 3.2 Hybrid migration

1. **C reference.** Existing gameplay remains authoritative. Capture inputs and outputs at named boundaries without changing decisions or RNG consumption.
2. **Offline comparison.** Replay recorded decisions in an isolated candidate build. Report the first difference and shortest reproducer.
3. **Catalog.** Import all supported originals as data. Bind original behavior to C by default. Allow an independent Lua addition only at a verified free capability.
4. **Selective replacement.** Gate each replacement on [the migration matrix](MIGRATION-STRATEGY.md). Freeze bindings before play. Only the C scheduler commits.
5. **Retirement.** Remove a legacy path only after the maintainer accepts coverage, migration and rollback evidence.
One writer owns the entire chain. Preflight every reachable procedure, generated card and effect. Block incompatible decks with diagnostics. Never drop a card silently.
A duel has one writer. Never distribute one chain between two independent engines. Before startup, check every reachable card family, procedure and required subsystem. If a custom card cannot run on C, explain the missing capability and block that configuration. Do not silently drop it from the deck.

### 3.3 Interface contracts

| Operation | Input | Output and invariant |
|---|---|---|
| load_catalog | Roots, schema versions, limits | Immutable catalog, capability set, diagnostics. No live swap on failure |
| start_duel | Catalog hash, teams, decks, seed, binding manifest, rules revision | Initial state or typed rejection before the first draw |
| advance | Duel handle and optional decision | Ordered committed events plus exactly one state: AwaitDecision, Finished, SuspendedFault or Running |
| submit_decision | Duel ID, decision ID, expected state revision, actor, ordered choice IDs | Accepted once or rejected with no mutation |
| inspect | Duel handle, viewer identity | Visibility-filtered snapshot. Debug views require a separate local capability |
| compare | Reference trace and candidate trace | First divergent field, sequence, expected value, actual value and replay prefix |
| restore | Checkpoint, compatible manifest, replay suffix | Validated state or a reason for refusal. No partial restore |

Running yields after a deterministic work budget. Waiting for input is an explicit state. No busy loop or UI callback inside the core. A decision request carries legal choices, visibility, required cardinality, order sensitivity, cancellation permission and a unique revision. Even an AI decision must pass through the same acceptance path.

### 3.4 C bridge

Use the [in-process C API](DUEL-C-API.md). JSON Lines carry offline observations only. No raw bitfields, addresses or object layouts cross the boundary.

Every mapped C field needs a ledger entry containing revision, symbol, width, signedness, unit, readers, writers, conversion, confidence and test ID. Keep unmapped values in the adapter evidence until a verified rule needs them.

## 4. Domain model and invariants

| Type | Meaning and lifetime |
|---|---|
| DefinitionId | Stable namespaced string shared by copies. Never derive from localized text |
| InstanceId | One physical card or token in one duel. Never reuse within that duel |
| IncarnationId | A particular logical stay of that instance. A departure and return normally invalidates old target references |
| PlayerId / TeamId | Participants and sides. A team is not an alias for its active player |
| EffectDefinitionId | Definition ID plus stable local script key |
| EffectInstanceId | One granted, printed or copied effect with its own lifetime |
| StatusId / ScheduleId | Separate handles for active contributions and delayed work |
| EventId / GroupId | Ordered event and simultaneous group membership |
| ChainLinkId / DecisionId | One activation in a chain and one pending choice respectively |

**Invariants.** A live instance has exactly one primary location. Additional logical roles, such as a trap treated as a monster, do not clone it. Ownership, current control and possession are separate. A control change alone need not create a new incarnation. A face-down transition invokes reset policies. A reference never resolves to the new occupant of a reused slot. A token that ceases to exist remains available only through historical snapshots.

Preserve printed data separately from effective name, types, attributes, race, level, ATK and DEF. Card identity for deck limits and effective name for effect conditions can differ. Store pre-transition snapshots for effects that need last known information. Do not expose hidden fields through those snapshots.

**Tag Duel.** Model the chooser, current participant, controller, affected player and affected team explicitly. Build an evidence table for hand, deck, graveyard, field, banished area, life points, turn order, available knowledge and usage limits. Validate each dimension independently. Never derive an opponent participant by subtracting an ID from one. Unconfirmed sharing rules block Tag Duel promotion only.

## 5. Rules execution

### 5.1 Activation and resolution

1. Resolve intent against the actor's current legal actions and the correct TF1 priority window. Check turn-wide restrictions against past actions as well as future ones.
2. Evaluate conditions without mutation. Determine whether a complete legal payment and target selection exists. A dry run consumes no gameplay RNG and leaks no hidden choice.
3. Stage decisions, payment and activation targets. Confirm the activation at the rule-defined checkpoint. Record cost causes separately from effect causes.
4. Build the chain. Retain the source incarnation, controller, effect origin, cost receipt, targets, usage-limit key and timing context.
5. Resolve in the verified order. Check target validity, immunity, replacements and negation independently. A selection made during resolution does not retroactively become an activation target.
6. Commit successful operations, record events and stabilize continuous contributions. Queue eligible triggers for the next legal window. Determine victory at the verified checkpoint.

A normal negation does not refund an already committed cost. An invalid command from Lua rolls back its open transition, provisional events and random draws. If a committed activation cannot safely progress, return SuspendedFault with a reproducible snapshot. Never continue from partially mutated state. Define recovery independently of normal gameplay cancellation.

### 5.2 Event semantics

Record the action, affected instances, before and after locations, requested and actual destination, initiating player, responsible effect, cause set, chain link, sequence and simultaneity group. A discarded card can carry both DISCARD and COST. A discard by effect is distinct. A payment specifically requiring arrival in the graveyard must be checked against destination replacements.

| Relationship | Does B require A to succeed? | Timing group |
|---|---|---|
| A then B | Yes | Separate |
| A and if successful B | Yes | Shared |
| A also B | No | Shared |
| A followed independently by B | No | Separate |
| A and B required together | Both required | Shared, with explicit feasibility checks |

These are authoring primitives. Select them from observed TF1 behavior. Do not derive historical semantics from modern wording alone. Keep trigger eligibility separate from ordering. Simultaneous mandatory and optional effects must preserve player decisions and the verified priority sequence. Never sort gameplay choices by filename.

Track the difference between preventing activation, negating activation, negating an effect, immunity, being untargetable and preventing destruction. Model usage limits by instance, name or shared group, participant or team, reset boundary and point of consumption.

### 5.3 Summons and materials

Distinguish an attempted direct procedure from an invocation produced by a resolving effect. Record method, origin, responsible effect, successful completion, proper-summon history and material destinations. A Fusion type alone does not prove a Fusion Summon. Test revival after both a proper summon and a direct transfer to the graveyard.

Material matching is a constrained assignment. Generate legal candidates, enforce distinct instances and evaluate group constraints. Offer a partial choice only if at least one complete assignment remains. Include zone space freed by materials, source permissions, hidden information, allowed substitutes, per-material destinations and replacement rules. Revalidate at commitment. Do not consume a material twice when a procedure references an existing recipe.

### 5.4 Battle

Represent attack declaration, target changes, attack replay, flip timing, calculation, destruction determination, damage assignment and actual departure as distinguishable facts. Verify which windows exist and which responses are permitted in TF1. A battle-destroyed monster can remain on the field until a later checkpoint. Keep the rendering timeline independent.

## 6. Status lifecycle

**One status mechanism** represents numerical changes, type and name changes, control, copied or granted effects, immunity, prohibitions, negation and extra attacks. The target can be a card incarnation, participant, team or field. A status is a contribution. It never saves an old ATK value for blind restoration.

Required fields are ID, source effect, beneficiary, kind, value or pure expression, creation sequence, duration anchor, reset policy, dependencies and lifecycle state. Add a group ID when multiple contributions share expiry. A continuous contribution is keyed by source effect instance, target incarnation and modifier position so reevaluation cannot duplicate it.

| Current state | Cause | Next state | Consequence |
|---|---|---|---|
| Absent | Legal application | Active | Register dependency and expiry indexes |
| Active | Temporary loss of eligibility | Suspended | Withdraw contribution, retain schedule |
| Suspended | Eligibility returns before expiry | Active | Restore one contribution |
| Active or suspended | Natural deadline | Expired | Remove indexes and queue any natural-expiry operation once |
| Active or suspended | Reset or broken required link | Removed | Remove indexes without fabricating a natural expiry |
| Expired or removed | Any later event | Unchanged | Ignore stale work |

A granted temporary bonus is independent of the source after resolution unless explicitly linked. An equipment bonus follows the equipment relation. Losing a relation removes that contribution. Temporary suppression can suspend it. A suspended status still ages unless an explicit rule pauses it.

### 6.1 Time model

Store a monotonic event cursor, turn ID, participant, phase occurrence, battle occurrence and damage-step occurrence. Resolve relative participants at creation unless the rule explicitly tracks a live relationship. Index pending work by boundary and subject. Use game events, never frames or wall time.

| Lua duration | Binding |
|---|---|
| Duration.end_of_turn() | Closing boundary of this turn, after legal End Phase actions |
| Duration.end_of_damage_step() | Closing boundary of the current damage step. Reject if none exists |
| Duration.next_phase { phase = "standby", player = "owner" } | Next eligible phase entry after creation. A skipped phase supplies no entry |
| Duration.next_turn_end("opponent") | Next eligible opponent closure according to the bound team or participant |
| Duration.turns(3, { include_current = false }) | Three eligible turn closures after the creation turn |
| Duration.while_on_field() | End of this stay on the field, subject to earlier category resets |

**Boundary algorithm.** Snapshot eligible schedule IDs at the start of the boundary. Resolve competing removal causes once per ID. Skip stale entries, apply confirmed terminal transitions, remove their indexes, recompute affected properties and enqueue consequences at the next legal rule window. Newly created work cannot re-enter an already consumed boundary. Preserve the pending cursor in checkpoints. Record the chosen cause when multiple reasons coincide. Historical precedence is an open verification item.

**Worked example.** During turn 12 a monster gains 500 ATK until turn closure and loses permission to attack until its owner's next Standby. Entering the End Phase removes neither. Closing turn 12 removes the bonus. If the next owner's Standby is skipped, the restriction remains until an eligible entry. If the monster leaves first and its policy resets on departure, cancel the pending expiry. A later copy in the same slot receives neither status.

### 6.2 Copy and dependency semantics

Snapshot copying captures eligible effect definitions at resolution. A linked copy tracks its source while the declared dependency survives. Replace mode masks existing effects. Append mode adds new effect instances. Expiration removes the contribution and rebuilds the effective set, preserving unrelated grants. Execute copies against the recipient with explicit original definition, granting source and current controller. Never share mutable Lua globals or assume that copying resets a name-wide limit.

Start with complete recalculation at logical checkpoints. Distinguish printed values, base changes, assignments, arithmetic modifiers, swaps and restrictions. Determine precedence from C and game traces. Test competing operations in both orders. Detect repeated states and enforce an iteration budget. A cycle without a verified rule produces a controlled fault with the participating status IDs. Do not disable an arbitrary card. Incremental recomputation must agree with the full evaluator on identical traces.

## 7. Content and Lua contracts

### 7.1 Discovery

| Host | Proposed default data root |
| Browser | Origin-scoped managed storage with explicit import and export |
|---|---|
| Electron on Windows | `%LOCALAPPDATA%\TagForce\` |
| Electron on Linux | `$XDG_DATA_HOME/tagforce/`, falling back to `~/.local/share/tagforce/` |
| macOS | `~/Library/Application Support/TagForce/` |

Desktop only. An explicit data directory overrides an explicitly enabled portable mode, which overrides the OS default. Display the effective path. Read-only installations must report write failures without damaging existing data. Store decks, saves, replays, logs and disposable caches in separate subdirectories. Never treat a save as cache. Browser persistence and the proposed virtual root are specified in WASM-ARCHITECTURE.md.

Under `duel-engine/cards/`, discover direct children of `original/`, `custom/` and `overlays/`. A local importer produces the original catalog from the user's own supported copy. Track disc edition, importer version, mapping to original IDs, hashes and unresolved behavior. Reimport to staging, preserve custom folders and activate the completed catalog atomically. An imported definition can have metadata available while its rules remain C-only. Generated original folders may be virtual. Store only user changes as overlays.

| Path relative to a card folder | Requirement |
|---|---|
| card.toml | Required. Stable identity and static metadata |
| artwork.* | Optional illustration, including animated formats when supported |
| summon.* and attack.* | Independent optional presentation clips |
| summons/*.lua | One local recipe or procedure per file |
| effects/*.lua | One effect definition per file |
| ai.lua | Optional strategy hints |

Do not require duplicate filename lists or registration tables. A filename stem identifies an effect or procedure within the definition. Renaming a persistent key requires a migration. Discovery order must be stable but must never decide gameplay priority.

### 7.2 Card schema

Minimal synthetic effect monster with one distribution entry:

```toml
id = "lab.sky-dragon"
name = "Sky Dragon"
description = "Gains 300 ATK for each Dragon in your Graveyard."
type = "monster"
race = "dragon"
attribute = "light"
level = 6
atk = 1800
def = 1200
abilities = ["effect"]
archetypes = ["sky"]

[[distribution]]
pack = "lab.sky"
rarity = "rare"
```

| Field group | Validation and defaults |
|---|---|
| id | Required stable namespace and local key. Initial grammar `^[a-z][a-z0-9_-]*[.][a-z0-9][a-z0-9._-]*$`. Reserve the importer namespace. Never interpolate IDs into paths |
| name, type | Required nonempty display name and known type. Initial types are monster, spell and trap |
| description | Optional for simple definitions. Treat as display text, never executable rules |
| race, attribute, level, atk, def | Validate for the monster category. Unknown stats require a distinct representation before admission. Do not silently coerce to zero |
| subtype, abilities, archetypes | Validate combinations. Derive defaults from the type. Do not require fake monster stats on spells |
| distribution | Optional repeated pack and rarity pairs. Unique per card and pack. No entry means no automatic store availability |
| summon | Optional overrides. Derive normal defaults from the type. Reject contradictory or unreachable definitions with an actionable diagnostic |

The store reads pack metadata from `duel-engine/packs/<folder>/pack.toml`. Pack price, slot rules and rarity probabilities belong to the pack. Build membership by indexing card distributions. Unknown rarity or pack removes only the invalid relationship. If an eligible pool is empty, do not charge the player. Keep card catalog, collection ownership and deck legality separate.

### 7.3 Summon API

The following TOML fragment belongs to a different monster that requires a qualifying initial summon.

```toml
[summon]
normal = false
set = false
special = "restricted"
```

Use standard for ordinary type rules, restricted for an initial procedure with later reuse where allowed, exclusive for explicitly admitted routes, and forbidden for intrinsic prohibition. Distinguish rule exceptions from generic permission. An extra procedure adds an option unless a static restriction removes the default. Do not infer formal Fusion Summon status from a destination or card type.

Example of a standalone recipe in `summons/fusion.lua`:

```lua
return Summon.fusion {
    materials = {
        Material.named("lab.sun"),
        Material.named("lab.moon")
    }
}
```

Alternative direct route in `summons/contact.lua` for the same synthetic card:

```lua
return Summon.contact_fusion {
    recipe = "fusion",
    consume = "shuffle_into_deck",
    counts_as = "special"
}
```

Example of a different card with a direct procedure from hand:

```lua
return Summon.special {
    from = "hand",
    materials = {
        Material { type = "monster", attribute = "light", zone = "graveyard" },
        Material { type = "monster", attribute = "dark", zone = "graveyard" }
    },
    consume = "banish"
}
```

A recipe describes eligible combinations. The enabling effect or procedure supplies zone access, consumption and classification. Per-material destination overrides take precedence only where explicitly permitted. Default material count is one. Unknown recipes, cycles and unsatisfied constraints must not trigger unbounded search. Distinguish “no solution” from “search budget exhausted.”

### 7.4 Effect API

The candidate authoring families are continuous, trigger, ignition, quick, activate, replacement, restriction and rule. Implement them in evidence-backed slices. Unsupported declarations fail validation with a clear capability diagnostic. The same Status API serves temporary and continuous contributions.

Example of `effects/dragon-power.lua` for lab.sky-dragon:

```lua
return Effect.continuous {
    zone = "field",
    target = ThisCard,
    apply = Status.atk(function(ctx)
        return 300 * ctx:count {
            owner = "self", zone = "graveyard",
            type = "monster", race = "dragon"
        }
    end)
}
```

Independent activated effect:

```lua
return Effect.ignition {
    zone = "field",
    limit = Limit.once_per_turn(),
    cost = Cost.life_points(500),
    target = Target.select {
        controller = "opponent", zone = "monster", count = 1
    },
    resolve = function(ctx, event, targets)
        ctx:destroy(targets)
    end
}
```

Temporary status and copied effects, shown inside a resolution callback with a valid target:

```lua
local function resolve(ctx, event, targets)
    local target = targets:first()
    if not target then return end
    ctx:apply(ctx.card, {
        Status.copy_name(target),
        Status.copy_effects(target, { mode = "replace" })
    }, { duration = Duration.end_of_turn() })
end
```

| Hook | Allowed operations | Failure behavior |
|---|---|---|
| condition, filter, validate | Pure bounded queries over the authorized view | Reject invalid definition or fault the current evaluation |
| cost, target | Describe payment and selection. No direct mutation | Reject an unavailable activation before confirmation |
| resolve | Propose typed actions, decisions and serializable schedules | Roll back the open transition on script fault |
| continuous evaluation | Pure reads and contribution descriptors | Detect dependency cycles, report participants |
| AI hints | Read candidate and limited player view, return a finite score | Discard hint, use generic AI |

Use `when` for last-event-sensitive timing and `on` for queued eligibility. The two are mutually exclusive. Engine policies still determine actual TF1 activation windows. A target declaration must define which properties are rechecked and whether all targets remain necessary. Do not store closures in a replay or schedule. Use effect keys, explicit parameters and stable references.

### 7.5 AI and information boundaries

The engine enumerates legal actions. Generic AI ranks them, including declining an optional activation. A card-specific hint can adjust a score within a documented bound. Proposed hooks cover summon, activate, target, material, tribute, discard, attack, position, chain, cost and choice. Introduce each hook only with an example and a fallback test.

```lua
return AI {
    target = function(ctx, candidate)
        if candidate.controller == ctx.opponent then
            return candidate.atk / 100
        end
        return 0
    end
}
```

This example assumes a visible target in a solo duel. A hidden candidate exposes only the information the chooser is entitled to know. Use opaque viewer-specific tokens. No raw object IDs, enumeration order, error details or timing-dependent score may reveal hidden cards. Choose ties deterministically. Record the selected legal action rather than invoking AI again during replay.

## 8. Reliability and content isolation

The acceptance goal is that malformed content cannot crash the host or corrupt a save. Test this goal explicitly. An absolute guarantee across native codecs, operating systems and hardware is not a defensible claim.

| Code | Trigger | Required recovery |
|---|---|---|
| CARD_SCHEMA | Missing required field or malformed TOML | Quarantine definition and expose file, line, field and remedy |
| CARD_COLLISION | Duplicate ID or case-folded path | Preserve the imported original. Quarantine conflicting custom entries without relying on scan order |
| CARD_DEPENDENCY | Missing or cyclic recipe, unsupported required effect | Keep visible in inspector, exclude from normal duels |
| PACK_REFERENCE | Invalid distribution | Ignore broken relationship, keep valid card |
| MEDIA_DECODE | Unsupported, ambiguous or corrupted optional media | Warn and use a stable fallback. Missing optional files alone are normal |
| SCRIPT_BUDGET | Memory, instruction, depth or output limit exceeded | Stop the isolated execution, discard provisional changes |
| STATUS_CYCLE | Repeated contribution state without a rule-defined resolution | Preserve last consistent checkpoint and report affected IDs |
| AI_HINT | Missing capability, error or non-finite score | Ignore invalid hint. Absence of ai.lua requires no warning |
| SAVE_DEPENDENCY | Missing card or incompatible manifest | Preserve references and refuse unsafe restore. Offer a repair report |
| DECISION_STALE | Actor, state revision or decision ID mismatch | Reject without state mutation |

The inspector must show severity, stable code, definition, file, location when known, observed value, expected constraint, recovery and suggested fix. Deduplicate repeating warnings. Protect private state in user-visible errors.

**Loader.** Stage a complete catalog, validate references, then atomically replace the active catalog for future duels. Keep the last valid version on interrupted writes. Reject path traversal, external links, ambiguous normalization, excessive nesting and unsupported API versions. Bound file bytes, aggregate decoded bytes, dependency depth and script count before admission. Exact budgets are configuration decisions to benchmark. No unbounded production defaults.

**Lua.** Deny host filesystem, network, OS calls, debug features, native module loading and unrestricted dynamic loading. Provide deterministic iteration and engine-owned randomness only in allowed contexts. Bound allocation, instructions, recursion, decisions and proposed operations. Test a malicious infinite loop, excessive allocation and recursive scheduling. A wall-clock watchdog is emergency containment, never a legal gameplay outcome.

**Media.** Select by validated format and supported decoder. Start with PNG and JPEG, then validate animated GIF, WebP, APNG and supported video containers and codecs. Never promise universal decoding. Bound dimensions, decoded pixels, frames, duration and memory. Run untrusted native decoding in a recoverable worker. If it exits, keep the duel alive. Load clips lazily and disable presentation for headless tests.

## 9. Replay, diagnostics and observability

Read [host mapping](DUEL-HOST-INTERFACE.md), [C API](DUEL-C-API.md), [state](DUEL-STATE-MODEL.md) and [contributor instructions](AGENTS.md) together. They refine the proposal without promoting any backlog item.

See [Logging and host integration](LOGGING-AND-HOST.md) for diagnostic requirements and the proposed live bridge.

Record separate logical, strategy and presentation manifests. The logical hash covers canonical card rules, scripts, IDs, dependency versions, engine semantics, Lua API and TF1 rules revision. Cosmetic changes must not invalidate replay. Strategy changes affect newly simulated decisions. Playback of recorded choices must not require the former AI script.

Proposed trace envelope, with illustrative placeholders:

```json
{"schema":1,"duel":"fixture-01","seq":12,"kind":"decision","revision":7,"actor":"p1","decision":"d4","choices":["choice-2"],"rng_cursor":3,"state_hash":"example-only"}
```

The header supplies build revision, edition, schema version, logic manifest, initial snapshot and RNG algorithm plus seed. Each record supplies sequence, kind, causal link where relevant, revision and canonical post-state hash. Persist decision order, controller, RNG cursor, pending chain, deferred work, counters, statuses, clock anchors and instance allocators. Store no host pointers. Use explicit integer widths and canonical ordering. Freeze the serialization and hash algorithm with cross-platform golden vectors before releasing persistent saves.

Checkpoint at a safe boundary or encode the pending decision and continuation as typed data. Write a temporary file, validate and atomically replace the prior checkpoint where supported. Retain the last valid save on failure. Reject incompatible major schemas. Migrate copies only. Never map a missing definition to a similarly named one.

A comparison report identifies the first different legal action, actor, event, target, random draw or state field. Include the smallest reproducing decision prefix and a masked summary for public logs. Distinguish unvisited paths, unsupported mechanics, execution faults and confirmed divergences.

## 10. Verification specification

Every row below is **planned**. Synthetic expectations describe the proposed contract. Historical rows require trace evidence before compatibility is claimed. A green build or an unvisited function is insufficient.

| Test | Setup and stimulus | Required observation |
|---|---|---|
| T01 | Replay a seeded headless draw, move, normal summon and turn closure twice | Identical legal actions, ordered events, RNG cursor and state hashes |
| T02 | Run an isolated candidate, then request rebinding during a chain | Only the active provider commits. New bindings wait for the next compatible duel |
| T03 | Two copies, target one, remove and return it to the same slot | Other copy untouched. Old incarnation reference invalid |
| T04 | Change control, turn face down, then leave the field | Check each status against its own reset policy and retain prior-state facts |
| T05 | Submit duplicate, stale and wrong-player decisions | No state, RNG, counter or history changes |
| T06 | Inject failure after a random draw and staged move. Separately negate a paid activation | Fault rolls back pending work. Normal negation preserves committed cost |
| T07 | Install a synthetic folder, rename it, rescan, vary directory order and filename case | Same logical identity and deterministic diagnostics |
| T08 | Duplicate IDs, malformed TOML, cyclic recipe, missing pack and deleted deck card | Unaffected cards remain available. No save loss or charge for an unavailable pack |
| T09 | One flexible material and one constrained material compete for a recipe slot | Solver finds valid assignment and never reuses a physical instance |
| T10 | Compare direct special summon, contact route, ordinary fusion and denied summon | Record distinct windows, material destinations, completion and revival eligibility |
| T11 | Discard as cost, discard by effect, redirect graveyard movement | Trigger only on matching causes. Reject impossible destination-specific payment |
| T12 | Two simultaneous triggers per side, then repeat with sequential events | Record legal order choices and compare eligibility with TF1 reference |
| T13 | Remove one of two targets before resolution | Enforce declared resolution policy. Never redirect to a new slot occupant |
| T14 | Apply a continuous 300 bonus to two 1800 ATK monsters and a temporary 500 to one | Observe 2600/2100, then 2300/1800 during suspension, then 2600/2100 after resume |
| T15 | Expire during suspension, skip Standby, add an extra turn and close End Phase | Exactly one terminal transition per status. No resurrection or premature expiration |
| T16 | Copy, grant another effect, remove the source and expire the copy | Snapshot and linked behavior differ. Unrelated grants survive |
| T17 | Construct oscillating immunity and ATK modifiers | Detect cycle within budget. No hang or arbitrary winner |
| T18 | Infinite loop, recursion, oversized output and forbidden Lua access | Controlled fault, no unauthorized host access, intact checkpoint |
| T19 | Partner turn change with shared field and private hands | Validate actor, team, controller, limits and authorized views against the reference |
| T20 | Change ATK during damage calculation and remove an attack target | Compare response windows, damage, replay decision and movement |
| T21 | AI absent, invalid or non-finite. Permute invisible opponent cards | Legal fallback. Identical authorized view and decisions under the same seed |
| T22 | Change artwork, then logic, then reload during play and restore a pending decision | Cosmetic change accepted, incompatible rules rejected, active snapshot unchanged |
| T23 | Invalid GIF, oversized video, worker failure and interrupted save | Default presentation, responsive host and intact previous save |
| T24 | Run the same synthetic suite on Linux, Windows and macOS | Compare portable core outputs. Report integrated game support separately |
| T25 | Ask the AI for a hidden opponent card ID, then enumerate filtered candidates and inspect diagnostics | Access denied. Both candidate tokens and errors reveal no private identity, even after a hidden shuffle |
| T26 | Checkpoint a suspended copied effect and a delayed operation just before their shared deadline. Restore and advance twice | The copy expires once, the operation runs once, and the final state and event sequence match uninterrupted execution |

### First end-to-end demonstration

Use T14 as a vertical slice. Start with synthetic cards, two physical copies, a continuous source and an independent one-turn status. After the T14 sequence, remove the continuous source and close the turn. Both copies must return to 1800. Repeat after removing and returning the boosted copy. Its new incarnation must not inherit the temporary contribution. Run again without media or AI and compare a recorded decision replay.

A release candidate requires a report with toolchain, revision, scenario IDs, cases reached, seeds, first differences, unsupported paths and exact reproduction instructions. Track counts separately for imported definitions, fully implemented effects, exercised branches and demonstrated fidelity. Never present one of these as another.

## 11. Multi-agent collaboration protocol

### 11.1 Start here on every new session

1. Read the current user instruction, repository instructions, this document, the current task ledger and the last accepted handoff. Confirm repository, branch and base SHA. If they differ from the handoff, inspect intervening changes first.
2. Identify one eligible work item. Check that dependencies are accepted and the affected paths are free. Read the matching requirement, test and open questions. State the expected observation before writing code.
3. Obtain a claim from the designated coordinator. Use one authoritative ledger and a single writer or an atomic compare-and-swap. A local copy of the ledger does not reserve anything.
4. Work only inside the claimed scope. Do not edit another agent's uncommitted changes. A shared type, trace schema, save format, Lua contract or dependency change requires a recorded decision and consumer review.
5. Produce a small reviewable diff, test evidence and handoff. Record failures and uncertainty as explicitly as successes. Do not publish, open a pull request or merge without current authorization for this repository and action.

### 11.2 Work states and conflict resolution

| State | Entry and exit rule |
|---|---|
| PLANNED | Unclaimed. Eligible only when dependencies are ACCEPTED |
| CLAIMED | Coordinator records owner, base SHA, UTC claim time, scope and expected tests |
| IN_PROGRESS | Owner has started. Record checkpoints before long operations and session end |
| BLOCKED | Record exact blocker, last safe state and independent work still possible |
| REVIEW | Diff and reproduction instructions exist. Reviewer must be different from implementer |
| ACCEPTED | Reviewer confirms exit criteria and coordinator records accepted revision and evidence |
| SUPERSEDED | Replacement work ID and disposition of existing changes recorded |

Only the coordinator changes claim ownership. An interrupted or silent agent does not release a claim automatically. A resumed agent checks the authoritative state before continuing. On a conflict, keep both diffs, stop overlapping writes, compare behavior and ask the coordinator to assign integration. Re-run affected contracts after a rebase. Never use force-push as a coordination mechanism.

**Review duties.** The implementing agent owns the design rationale and focused tests. The reviewer independently derives at least one counterexample and checks that the test would fail for a specific wrong implementation. The integrator checks overlapping files, public contracts, reproducibility, migration and rollback. These are responsibilities, not a requirement to run multiple agents at once.

### 11.3 Required handoff

Every handoff identifies the task and state, owner, base revision, resulting revision or local diff, exact changed paths, requirement IDs, evidence sources, decisions, failed hypotheses, executed commands and environment, observed results, unexecuted tests, blockers, rollback, and one concrete next action. Use the companion HANDOFF.md template. Record only reproducible evidence and rationale. Never embed credentials, hidden player data or proprietary assets.

### 11.4 Change control

For each public change add a decision record with ID, status, date, scope, problem, evidence, alternatives, chosen rule, consumers, migration, verification, rollback and approver. Keep rejected alternatives and supersession links. A maintainer can approve a deliberate deviation from original behavior only with an explicit compatibility note. Record the decision before changing a golden trace.

Version document, Lua API, catalog schema, replay schema and C API independently. An additive optional field can be minor. Removing a field, changing a default or changing timing semantics requires impact analysis and a migration plan. State whether older saves and replays remain usable.

## 12. Delivery graph and engineering backlog

The table is the authoritative initial plan. The companion CSV mirrors the dependencies and initializes every item to PLANNED. If adopted in a repository, designate one live ledger before accepting claims. No item below has been performed by writing this specification.

| Work ID | Requires | Proposed write scope | Deliverable and exit criterion | Tests |
|---|---|---|---|---|
| W01 | — | docs/duel/baseline | Inventory US symbols and widths, build prerequisites, one decision and one movement. Mark missing real evidence explicitly | T01 T02 |
| W02 | W01 | duel/trace | Versioned trace schema, canonical values, first-difference tool and two synthetic traces that differ at exactly one known field | T01 T05 T22 |
| W03 | W02 | duel/core/state | Typed identities, zones, team model, immutable views and decision validation. Demonstrate stale-reference rejection | T03 T04 T05 T19 |
| W04 | W02 | duel/content | Schema, staged discovery, error catalog, synthetic card and pack. Load valid neighbors after a broken install | T07 T08 T14 |
| W05 | W03 | duel/core/execution | Journal, RNG, checkpoints, actions and pending decisions. Run a headless turn twice | T01 T05 T06 T22 |
| W06 | W04 W05 | duel/lua | Restricted registration, pure queries, budgets and operation validation. Reject a malicious fixture | T06 T18 |
| W07 | W06 | duel/core/status | Complete vertical slice, suspension, deadlines, copy modes and cycle diagnostics | T04 T14 T15 T16 T17 T26 |
| W08 | W05 | duel/core/summon | Procedure model, material solver, direct and effect-driven summon history | T09 T10 |
| W09 | W07 W08 | duel/core/rules | Chains, costs, trigger windows, replacements and damage. Compare against captured history | T10 T11 T12 T13 T20 |
| W10 | W06 | duel/ai | Generic legal action selection and bounded player-view hints | T19 T21 T25 |
| W11 | W04 | duel/media | Recoverable media worker and optional presentation cues | T23 T24 |
| W12 | W09 W10 | duel/bridge | Shadow comparison and per-effect binding verification. Complete a solo duel and a Tag Duel locally | T01 T02 T19 T20 |
| W13 | W12 | duel/import | Local original-card migration by family. Report unsupported definitions and source provenance | T07 T08 T10 T22 |
| W14 | W11 W13 | duel/release | Platform matrix, recovery exercise and reproducible acceptance report | T01 T02 T18 T22 T23 T24 |

**Safe parallelism.** After W02, W03 and W04 can proceed against a frozen trace contract. W08 can run alongside W06 after their respective prerequisites. W11 can proceed independently of rules. The coordinator owns shared manifests and workspace configuration. An agent needing one of these files submits a proposed change to the coordinator.

### 12.1 First work order · W01

- Read the repository's build instructions at the chosen SHA and locate the C functions that initiate a duel, move a card, change a phase, choose a legal action and consume randomness. Identify the corresponding manager and renderer boundaries. Record actual names and signatures, not guessed function names.
- Create a baseline report, field ledger and capture checklist in the proposed scope. For each boundary record inputs, outputs, side effects, consumers and uncertainty. Record actual reachability for the chosen effect group.
- On a configured local machine use the repository's existing `python3 tools/wasm_link.py` procedure followed by `make wasm-serve` with authorized, locally extracted inputs. Use isolated saves. Record the exact toolchain, command, status and failure output. Never infer a working game from a successful link.
- Observe one choice and one zone transition twice if supported. If the necessary instrumentation would modify an unclaimed C file, request a separate scope before writing it. A synthetic trace may unblock schema work only by an explicit coordinator decision. It does not satisfy the historical comparison.
- Deliver reproduction instructions, named uncertainties and one candidate counterexample to the reviewer. Start W02 only when its dependency is accepted or formally waived with a documented restriction.

### 12.2 Open decisions

| ID | Unknown | Experiment and owner | Blocks |
|---|---|---|---|
| Q01 | Which private and shared resources change when a Tag partner rotates? | W01 and W03 capture a turn boundary and compare controller, zones and chooser | Tag promotion |
| Q02 | When do temporary changes reset on face-down, control change or leaving play? | W07 run one transition per fixture with and without suppression | Affected status families |
| Q03 | How does TF1 order simultaneous triggers and post-summon priority? | W09 compare legal choices and chain order across both participants | Timing fidelity |
| Q04 | Which Lua runtime and isolation boundary meet limits on all three platforms? | W06 measure allocation, interruption, determinism and host recovery on adversarial fixtures | Third-party scripts |
| Q05 | How are conflicting continuous updates settled? | W07 compare a stable case and an oscillating case against reference behavior | Interacting modifiers |
| Q06 | What can be extracted from original data and what requires a hand-authored rule? | W13 audit one family and report unmapped branches | Catalog completeness |
| Q07 | Which canonical encoding, hash and RNG preserve replay across builds? | W02 and W05 publish cross-platform vectors and divergence reports | Persistent saves and replay release |
| Q08 | Which C/host differences remain at the pinned revision? | W01 and W12 compare original observations with host traces on reachable paths | Claims of fidelity |

**Definition of done for the module.** The maintainer has accepted an explicit capability matrix, evidence for supported TF1 interactions, a recoverable content pipeline, deterministic solo and Tag Duel replay, an AI fallback and a documented supported-platform matrix. Every unsupported family remains visible. A passing test count alone does not establish completion.
