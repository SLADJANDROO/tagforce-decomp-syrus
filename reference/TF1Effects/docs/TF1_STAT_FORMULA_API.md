# Source stat formulas — HOST/ASSEMBLED TESTED, SHADOW SPELL PATH LIVE CONFIRMED

`tf1_stat_formula.h` defines immutable provider plans and read-only formula
callbacks. Each entry selects an effective Card ID and a semantic source kind
(continuous, Equipment or Union), with optional immutable author parameters.
Plans are sorted by ID then kind and reject duplicate keys, unknown kinds,
invalid IDs and missing callbacks before publication. Lookup uses binary search.
`tf1_find_stat_formula_provider` returns a borrowed matching entry or NULL.
Native integration can therefore distinguish vanilla fallback from a matched
formula that intentionally contributes zero.

The backend calls `tf1_evaluate_source_stat_formula` with the engine's effective
provider ID and separate physical source/target snapshots. Effective provider
ID can differ from physical source ID in copied/transformed cases; the helper
preserves that distinction. The target must be a Monster Zone instance. Both
instances are revalidated before calculation and again before returning a
matched callback result. Missing providers contribute zero deltas. Failure
leaves the caller's output unchanged.

Callbacks produce independent signed ATK/DEF deltas in -65535..65535. They can
inspect validated snapshots and read-only game state to express conditional
formulas. They must not issue commands, mutate game state or recursively query
the stat resolver. Plan arrays/parameters stay alive and unchanged during use.
An evaluator alone does not install or sustain a modifier.

The continuous-class consumer is opt-in through the internal
`tf1_stat_formula_backend_bind(base, plan)`. It validates the immutable plan,
accepts continuous providers only, verifies pristine ED650 instructions and
jump region, and installs a separate bridge after native source eligibility.
The existing ED250 temporary-stat bridge remains independent. Binding does not
create source-bound records or install automatic passive/event admission.
Existing native class-6..9 records can reach the consumer; authored record
creation and general declarative provider registration remain outstanding.

A matching provider replaces that source's native card-specific calculation;
its deltas use the same continuous layers. A missing provider retains vanilla
calculation, including the displaced conditional branch/delay slot. A matched
provider whose capture/formula validation fails contributes zero and suppresses
its old native calculation. Formula errors therefore do not restore an
unintended vanilla bonus. Native layer/tail rules and final combination remain
authoritative. Equipment/Union consumer integration is still outstanding.

The bridge preserves volatile GPRs, GP/RA, HI/LO, all FPU registers and FCR31
around the C dispatcher. Binding/restore normalize instruction markers with targeted cache invalidation before exact ownership checks, outside interrupt critical sections; writes recheck raw ownership after suspending interrupts. Host tests cover initial binding, repeated binding and restore with simulated markers, foreign patches and a mutation during interrupt suspension. This backend remains live pending. Binding/restore check ownership; module-unload forget
clears provider references. Provider arrays/parameters must outlive the binding.
Paired instruction writes and matched calculation execute with PSP interrupts
suspended and restore the prior interrupt state. This prevents scheduling
another PSP thread inside a partial patch or calculation/reentrancy guard.
Formula callbacks must be bounded read-only calculations with no blocking or
kernel calls; they must not attempt restore/teardown from inside evaluation.
The callback contract covers scalar C calculations; VFPU assembly/helpers are
unsupported by this bridge's register-preservation proof.
The opt-in `continuous_formula_probe` profile binds provider 4675 (Shadow Spell), replacing its continuous numeric contribution with +500 ATK/+300 DEF while retaining native admission/records. The package is in release/continuous_formula_live_probe; its target bonus, next-turn persistence, removal with the source, repeated activation, Graveyards and second duel are user-confirmed on package SHA-256 `0d5089019d5ad75d377615d937f3f6234c9f07d159c78dadf032ef0e87d57d8d`. Other profiles do not bind a plan.

The audited continuous branch uses source coordinates at native stack AC/A8,
target coordinates in s4/s7 and effective ID in v0 after ED648's DF3F0 call.
Its ATK delta layer is s8 and DEF delta layer is stack C0, unlike the temporary
bridge's s1/s5. Final native combination can add or subtract these layers
according to native state. A continuous bridge must preserve the ED8D8 source
tail and all surrounding eligibility/layer behavior. Exact instruction anchors
and frame evidence are in research/source_bound_record_abi.json.

Tests cover sorted/duplicate/invalid plans, kind selection, missing providers,
positive/negative output, failed callbacks, excessive deltas, replaced sources,
invalid targets, unchanged output on rejection and distinct effective/physical
IDs. Backend tests verify patch validation/ownership, idempotent binding,
effective-ID dispatch, missing-provider fallback and failed matched captures.
The assembled MIPS bridge test executes both vanilla branches and matched
positive/negative/zero deltas with a simulated C callback clobbering volatile
integer/FP state. Run `make audit-stat-formula-bridge` for that assembled test.
Full PSP compilation passes. Native consumption and source lifetime are live-confirmed for the Shadow Spell probe above. Dynamic/negative formulas, other provider families and general authored source-record creation remain live pending.

## Dynamic formula probe — LIVE PENDING

The `dynamic_formula_probe` profile keeps the native Shadow Spell record and evaluates ten occupied Monster Zones through bounded RAM-only identity captures. Its target receives +200 ATK and -100 DEF per occupied Monster Zone across both players, including face-down monsters. Spell/Trap Zones are excluded. Each evaluation starts from zero; no accumulation or command emission occurs. Failed reads suppress the matched provider through the existing backend failure contract. Source/target identity checks and native eligibility/layer rules remain authoritative.

Host tests exhaust all 1024 occupancy combinations, exercise entry/removal transitions and preserve output on errors. Both actual assembled stat bridges and the original source-record audit pass. PSP build passes. The package is `release/dynamic_formula_live_probe`; refresh after native game actions, negative DEF contribution and source cleanup still require this build's live confirmation.
