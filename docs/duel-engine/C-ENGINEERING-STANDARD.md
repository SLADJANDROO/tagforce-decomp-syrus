# C17 engineering standard

Applies to new duel code, including AI-generated contributions. Keep unrelated reconstructed files and legacy compiler settings unchanged. Each gate requires evidence in the handoff.

| Gate | Review rule |
|---|---|
| QA-01 | Name functions for a domain action or query. Use source_instance and target_zone in place of anonymous temporaries. Keep uncertain semantics in the adapter ledger |
| QA-02 | Separate observation, eligibility, payment, resolution and publication. Use early returns for invalid inputs. Keep state mutation visible to the caller |
| QA-03 | Apply the supplied clang-format profile to new code. Review the formatted diff. Use explicit braces and one action per statement |
| QA-04 | Document every public entry point with purpose, units, ownership, failure effects, allowed thread and lifetime. Explain non-obvious timing and historical evidence near the relevant branch |
| QA-05 | Use typed IDs and named flags. Validate conversions, shifts, dimensions and ranges. Avoid packed casts, aliasing tricks and implicit bitfield serialization |
| QA-06 | Use explicit ownership, bounded operations and one auditable cleanup path. Test each failure exit. No borrowed pointer survives a callback |
| QA-07 | Return typed outcomes for content errors. Assertions only protect internal assumptions. Keep diagnostics outside rules and redact hidden state |
| QA-08 | Keep deterministic ordering, clocks and RNG under scheduler control. Avoid global mutable state, pointer ordering and platform-dependent layout |
| QA-09 | Compile new objects with strict diagnostics. Review static analysis, sanitizer evidence, WASM build and native differences. Record each exception locally |
| QA-10 | Map every production function, including static helpers and callbacks, to executed assertions at the same revision and configuration. Include a counterexample that distinguishes a plausible incorrect implementation |

Review comments for information that would otherwise be lost. For example, explain that a removed card may return to the same slot with a new incarnation. A comment repeating the comparison contributes nothing. Keep evidence references stable across renames. Decompose a long routine at a meaningful invariant, never to meet an arbitrary line quota.
