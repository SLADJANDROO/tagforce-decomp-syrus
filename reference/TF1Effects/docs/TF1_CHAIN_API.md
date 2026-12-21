# Native context events and negate/destroy — HOST TESTED, LIVE PENDING

`condition_effect_event(ctx, TF1_EVENT_...)` recognizes the original six-bit
context classification. Names cover documented 0x00..0x24, including phase
windows, queued gameplay events and synthetic/forced execution contexts.
DIAMOND_DUDE_PROXY and DECK_REEVALUATION are execution/invalidation contexts;
DECK_REEVALUATION is not shuffle. MONSTER_REVEALED is not synonymous with a
Flip Summon and BATTLE_REVEAL_PROCESSING is not a generic Flip trigger.

Matching an event does not register admission, change the main group, queue an
effect, identify the actor in an opaque event payload or synthesize a legal
Trap/Quick-Play window. Conditions must still satisfy their actual native
activation context and legality. New Summon-success observers and special
window rules remain separate backend work.

`tf1_resolve_negate_and_destroy_previous(ctx, previous)` calls the native shared
operation 79DC8; use `return tf1_resolve_negate_and_destroy_previous(ctx, prev);`
inside an authored resolve phase. The original operation marks the previous
context negated/suppressed/terminal, updates its source marker with serial and
uses the native counter destruction path when that source is on the field.
It returns synchronous completion 0 in the audited original image. The adapter
preserves any native lifecycle return rather than coercing it to status/boolean.

Missing context/previous, self-reference, unavailable engine or an already
terminal previous link cause a completed no-op before native dispatch. Public
read-only queries expose negated and terminal state without raw flag numbers.
The previous pointer must be supplied by the native resolve invocation; a copy
or fabricated context does not substitute for the active native chain link.

This operation is NEGATE AND DESTROY, not generic negate-only, Summon negation,
or immunity. The native activation condition family 691E0 includes card-specific
window policies, so it cannot be advertised as a universal condition adapter.
No new admission hook or permanent candidate hook is introduced.

Tests cover classification, absent/terminal/self contexts, engine availability,
serial/other-flag preservation in a native stub and lifecycle-return passthrough.
These tests do not prove destruction, timing or native chain ordering live.
Static native anchors: research/negate_previous_abi.json.

## Decode a native response query safely

The 48ED0 wrapper forwards its second argument unchanged. The 691E0 counter
family treats that argument as a previous EffectContext pointer. Other native
feasibility callbacks may use another query encoding; the public int signature
is retained to preserve the existing four-phase ABI.

`tf1_get_response_context(query)` validates module availability, native count,
alignment and membership in the active array before allowing access. The result
is borrowed only for that feasibility call. Never persist it into a later phase.
Pass the native `previous` argument to resolution instead.

The original 4DE54 promotion routine stops at 16 active contexts (instruction
4DEA4). This corrects older historical prose claiming 32 active contexts; the
pending list is separate. The array span before count metadata confirms the
same 16-record bound. Unknown query encodings, empty/corrupt counts and nonmember
pointers are rejected without dereferencing the query itself.

`condition_native_counter_response(ctx, query, source_filter)` applies the
common original family prefix: field source, main group 0 and native source
exclusion query. SPELL/TRAP/SPELL_OR_TRAP filters classify the previous source
using the native base-type getter. Already-terminal/self contexts reject.
It deliberately does not invoke the card-ID switch in 691E0 or borrow a whole
Counter Trap implementation. This is a common condition component, not complete
speed/window admission, per-card restrictions, cost payment or Monster/Summon
negation. A new counter probe is needed to verify query membership live.

Original ABI and capacity evidence: research/counter_response_abi.json.

## Inspect active records

`get_active_chain_count()` returns the active array count, zero when empty and
-1 when the module is unavailable, its address overflows or the count exceeds
the audited 16-record capacity. `get_active_chain_context(index)` returns a
borrowed const context or NULL for unavailable/corrupt state or an invalid
index. This uses the same bounds as response-query membership validation.

These are native storage indices, not a guaranteed chronological chain-link
number or resolution order. Pending events are excluded. Do not save a pointer
across callbacks or invoke native commands and then assume it still describes
the same effect. The const view does not authorize modifying flags, queueing,
removing or reordering records. Conditions can inspect card/event classification
and negated/terminal state through existing getters.

Host tests cover empty, single-record, full 16-record, corrupt 17-record,
out-of-range/maximum indices, unload and address overflow. PSP compilation
passes; live array traversal remains unverified. The separately installed
Counter Trap probe keeps its original artifact and hash while this API evolves.
