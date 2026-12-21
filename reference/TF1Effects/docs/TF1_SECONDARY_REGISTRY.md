# Ordered secondary registration manager — HOST TESTED, PSPDEV COMPILE CHECKED

Source is the lossless 2551-record CSV recovered from the original research
kit. Its 941 secondary rows preserve table_index and repeated card IDs; the
aggregated effect map alone cannot preserve those alternatives.
CSV SHA-256: c64223a51ccc4b9cd5f41be2af1381ae2a8fa7dad3abc97121d2dced2e49eddc.

Eight native table bases/counts follow the historical static specification.
The generator emits original row offsets, IDs and native handler offsets;
no sorting by Card ID is performed. Native consumers can stop at first success,
so replacing one alternative is different from replacing all of a card's rows.

The backend accepts a plan of (card ID, secondary group, alternative ordinal,
policy callback). A NULL policy suppresses that alternative through a callback
returning 0. Suppression does not cause later alternatives to be suppressed.
Original policies are preserved by omitting their rows from the plan.

Before any writes, the manager validates every original table row against its
loader-relocated native pointer, validates the whole plan and rejects duplicate
row ownership. Restore checks patch ownership before restoring original pointers.
Forget is only safe after the native module has unloaded. The module's full
mapped span must be supplied, not just its executable text size.

The secondary callback context remains opaque and must not be cast to an
admitted activation/chain context. Disassembly of the pristine 0x10C20 and
0x1BF60 helpers confirms a 24-byte zeroed candidate buffer with ID at +0,
source player/location at +2 and source serial at +4, followed by an indirect
(context, argument) policy call. The field branch scans positions 0..10; the
Hand branch uses location 11. See research/secondary_context_abi.json for
instruction anchors and the exact image digest.

`tf1_secondary_get_source` exposes only these read-only identity fields and
rejects missing/invalid sources without publishing partial data. Similarity
of the prefix to EffectContext does not authorize synthesizing event codes,
main groups or chain flags. This layer does not establish trigger timing or
implement the secondary policies themselves.

Tests simulate the whole original layout, duplicate alternatives, an incorrect
unrelocated pointer, insufficient image bounds, an invalid/duplicate plan,
selective suppression, conflicting patch ownership and restoration.
The PSP compiler accepts this module with -Werror.

The user's original module was recovered read-only from the logged ISO into
/tmp. Its SHA-256 matches the research baseline. All 941 rows match the lossless
CSV, each has exactly one R_MIPS_32 handler relocation; original PT_LOAD span
is 1124624 bytes. See research/secondary_binary_audit.json.

The current bootstrap links the manager for diagnostic-only verification with
an empty plan. It obtains the span from the SDK's single native load segment;
verification failure is logged and does not disable the main effect hook.
No secondary handler is replaced. Artifact: release/secondary_image_diagnostic.
Before activating custom policy plans, confirm this runtime span/row audit and
choose a precise native policy for the representative card.
The installed runtime-tested Deck-to-Hand baseline remains unchanged.

## Candidate overlay with existing native rows

The candidate binder no longer rejects a card merely for having an original
candidate enumerator. Scoped selection replaces dispatch only while that card's
custom callback executes; the original registry and global functions are never
modified. The host regression now seeds a native row for a custom carrier and
verifies byte-for-byte preservation. This broader coexistence is HOST TESTED;
representative collisions require live validation before promotion.
