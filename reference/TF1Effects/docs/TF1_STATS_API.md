# Additive ATK/DEF — HOST/ASSEMBLED BRIDGE TESTED, +500 BOTH LIVE CONFIRMED

The user confirms +500 ATK/DEF until End Turn, including a face-down target,
with PRX SHA-256 `1e0638a526d3c36b77842af87b9c2a6a9704813c77c9f5418c0f4bfae02f8221`.
This does not prove negative deltas, single-stat changes, stacking or extreme
magnitudes live.

Source-bound continuous modifiers need a separate backend. Original DA1DC
interprets keys of class >=6 records as source player/position bytes; the
current additive operation keys cannot simply be reused with those classes.
C1580 is an instance-serial registration helper, not a source-coordinate
producer: its key bit15 selects native D8DEC through CMD36. The static evidence
and instruction anchors are in `research/source_bound_record_abi.json`;
verify them with `python3 tools/audit_source_bound_records.py ORIGINAL_PRX`.
A separate opt-in continuous consumer is now implemented and tested on host
and assembled MIPS (TF1_STAT_FORMULA_API.md). Authored source-record creation,
Equipment/Union consumption and live source-lifetime validation remain pending;
the source-bound cleanup adapter alone is insufficient.

The original stat dispatch table at 10A578 sends classes 1–4 to ECDC4,
classes 6–9 to ED5EC and Equipment/Union classes 10–11 to ED918. Therefore
the installed ED250 additive fallback belongs only to the first branch.
The source-dependent branches check their field occupant and eligibility before
native card-specific calculation. Equipment/Union also replaces register s0
with the source Card ID, unlike the magnitude held there for temporary records.
A new consumer must preserve these checks and native effects and define how
custom formulas are combined, rather than reuse the existing bridge unchanged.
The static audit now verifies all 14 class-table targets and 93 words (instructions and the relation-command table entry).
The continuous fallback ED6BC still executes the native ED8DC tail: FC108
classification can merge existing native accumulators. An extension must not
jump directly to EE264 and silently skip that behavior.

`effect_modify_stats_until_end_turn(context, target_identity, stat, delta)`
accepts ATTACK, DEFENSE or BOTH and signed delta -65535..65535 excluding zero.
Target must be a revalidated physical Monster Zone instance. The source context
is passed to native C14E4, which checks E7FD8 applicability before registering
CMD36. A native rejection returns TARGET_UNAVAILABLE. OK means dispatch, not
verified allocation or final displayed stat. Native later calculation/clamping
remains authoritative. No atomic multi-operation or resumable behavior is implied.

`effect_modify_stats_while_face_up(context, target_identity, stat, delta)` uses
the same additive operation consumer with native class 3 ONLYFACE. It requires
a currently face-up Monster Zone instance; face-down or unknown state rejects
before installing the hook or dispatching. The original CMD35 face-down path
calls D9730, which explicitly matches class 3 and retires its record via D8AE0.
This is target-instance lifetime, not a modifier tied to the effect's source.
There is no automatic passive admission or reinstallation after later reveal;
the invalidated historical R6.13 lifecycle design is not used.

Host tests verify class-3 encoding and face-state rejection. The consumer class
dispatch and face-down cleanup are statically audited against the original.
Survival across End Turn, removal on covering/leaving the field and subsequent
reveal behavior still require a dedicated live probe of this exact API.

The private class-2 record delegates End Turn retirement to the original engine.
This is source-independent duration, not an Equip/continuous aura. Original stat
replacement, source-bound formulas and original ATK/DEF layers require other
adapters. The +500 BOTH path has its own live duration confirmation above.

The consumer hook at ED250 extends only the original unknown-key fallback.
It interprets custom additive keys while retaining vanilla known-key handling.
It preserves every register except the intended s1/s5 accumulators, including
v0 and a0 in the jump delay slot; it does not call C or rely on native gp.
Bind verifies exact pristine instructions, jump region and patch ownership.
Restore refuses foreign patches. Forget is invoked only after module unload.
Installation is lazy on first additive operation. Probes without an additive
operation do not request this hook.

Host tests cover all six operations, value limits, missing/changed targets,
patch validation/ownership and one-time installation. The Python MIPS test
executes the assembled hook and checks arithmetic, unknown-key fallback, delay
slots and full register state. `make audit-stat-bridge` builds with PSPDEV then
runs that test on the actual object. PSP object inspection confirms t0/t1 carry
class/value for the six-argument EABI call. Full PRX build passes.

Live confirmation applies only to the +500 BOTH probe and exact hash above.
Source-bound cleanup remains live pending. Exact native anchors:
research/additive_stats_abi.json.

## ONLYFACE runtime report

For probe SHA-256 `fa3922bf55c77c3ee53f5f08413cab83e75bf6a6445f585cdc0c395854922a73`, the user confirms face-up-only targeting, persistence past End Turn, removal on covering, no recovery on later reveal and no inheritance by a replacement monster. Repeated application was reported non-cumulative on this historical artifact; the repeat-fix artifact below now has live confirmation. Other deltas/stat modes and regressions remain independently unverified.

## Repeated application / PPSSPP cache correction

The user reports that the second ONLYFACE application fails even on a different
monster, so this is not merely a stacking policy. Native D8D2C appends records
and D8AB0 finds a free record; neither implements same-key deduplication.

The old hook ownership check reads instruction RAM directly. PPSSPP stores
EmuHack markers there when compiling blocks and restores original instructions
when invalidating the matching block. Whole-cache invalidation can retain
unchanged blocks. The corrected check invalidates the specific eight-byte hook
range on a mismatch, then requires exact opcode ownership again. Foreign patches
remain rejected. This is a source-supported candidate cause, not yet a live
confirmation of the reported failure. The target is revalidated after cache
calls before dispatch. The repeat-fix profile logs ownership normalization and
actual resolve target/status for the next live test.

Primary PPSSPP sources: [JitBlockCache.cpp](https://github.com/hrydgard/ppsspp/blob/master/Core/MIPS/JitCommon/JitBlockCache.cpp)
and [sceKernel.cpp](https://github.com/hrydgard/ppsspp/blob/master/Core/HLE/sceKernel.cpp).
Host tests simulate markers between calls to different/the same targets and
verify dispatch, foreign-patch rejection and replacement during invalidation.
For repeat-fix SHA-256 `6bc8f01bf2189fdb7070e568adb58c949579d7682e6b91b525b29586de455624`, the user reports “Funziona tutto”: repeated applications on two different monsters and cumulative +1000 ATK/DEF on the same monster are live-confirmed. The JIT marker mechanism remains unverified by a new live diagnostic log. Other deltas/stat modes and additional regressions remain independently unverified.
