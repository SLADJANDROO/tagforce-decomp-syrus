# Resumable resolution composition — HOST TESTED, LIVE PENDING

`tf1_resolution.h` provides caller-owned sequence state for a single admitted
effect invocation. Each step uses the existing resolve callback signature.
Initialize once with `tf1_resolve_sequence_init(state, steps, count)`; the
callback array must remain alive and unchanged for the invocation's lifetime.
Initialization validates all step pointers before replacing prior state.

`tf1_resolve_sequence_run(state, ctx, previous, &native_result)` executes steps
in order. A zero step return advances to the next step in the same callback.
A nonzero return suspends at that step, preserving the exact result, including
negative values. Later calls resume that step without rerunning earlier ones.
Completion returns zero and repeated calls on completed state run no steps.
On successful helper status, the author propagates `native_result` as the
native resolve return. Cost/selection callback conventions differ and cannot
be used as steps.

Each simultaneous invocation needs independent state. The first run binds the
context pointer; another context is rejected. The backend/author must reset
state at admission for each new invocation, release it on completion/cancel or
duel/module teardown, and reject reuse of a native slot by another activation.
Pointer equality alone cannot identify that reuse. This helper supplies the
progress cursor; automatic native invocation storage/lifecycle integration
remains outstanding. Avoid one shared global cursor per card.

Steps retain responsibility for native asynchronous behavior, target
revalidation, side effects and cancellation. A pending step may be called
multiple times. The helper preserves progress, but does not make a step
idempotent, wait for dispatched commands, guarantee queue capacity, implement
cost rollback or create a legal activation window. Native contexts and operand
memory are untouched. Reentrant run attempts are rejected.

Host tests verify ordered execution, no replay of earlier completed steps,
positive/negative native result preservation, no early later-step execution,
completed-state behavior, invalid initialization, context mismatch and empty
sequences. PSP compilation validates integration. Native scheduling and
multiple simultaneous activations remain live pending.

Original scheduler evidence is in `research/resolution_lifecycle_abi.json`.
Run `python3 tools/audit_resolution_lifecycle.py ORIGINAL_PRX` to verify the
wrapper/scheduler/proxy anchors and the inventory of three direct callers.
The ordinary scheduler preserves nonzero results in state and advances on zero.
The native 9BFD8 proxy temporarily substitutes the previous Card ID in the
current context and restores its own ID after wrapper execution. Invocation
storage must account for this transition; static direct-call inventory does
not prove all indirect/native proxy paths or lifetime behavior in game.
