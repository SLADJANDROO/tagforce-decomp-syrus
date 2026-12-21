# Ownership and failure containment

| Resource | Owner | Lifetime and invalidation |
|---|---|---|
| Parsed input | Import job | Release on rejection or after copying validated values |
| Immutable catalog | Host generation | Pin while sessions use it. Release after the last reader |
| Cards, statuses, RNG and pending choices | Session | Refer by validated handle and generation. Reject stale references after reuse |
| Provisional operations | Transition journal | Commit validated values or discard together with tentative IDs and RNG |
| Lua allocator and registry | Session script runtime | Charge allocations against configured caps. Invalidate borrowed context at callback return |
| View and media bytes | Host consumer | Copy before handoff. Reject completions for an expired session or generation |

Keep stable namespaced definition IDs, dense session indices, physical instances and legacy aliases separate. DuelCard.id is 13 bits. Check reserved values and every consuming table before assigning an alias. A representable integer can still exceed a lookup table. Never truncate or persist the alias as identity.

Check addition and multiplication before allocating. Limit both compressed and expanded bytes, pixel count, frame count, nesting, callbacks and outstanding operations. Reserve capacity before mutation. Verify allocator failure behavior in the actual Emscripten configuration. A fatal heap exhaustion or WASM trap cannot be recovered by ordinary C error handling. Reject excessive work before reaching that boundary. Refresh JavaScript typed views after memory growth.

Inject failure at each allocation in staging, session construction and restore. Verify unchanged active generation, no dangling callbacks and exactly one release per acquired resource. Test stale handles after zone changes, cancellation during decode and repeated create/destroy under native sanitizers. A suspended status still checks its expiry clock.
