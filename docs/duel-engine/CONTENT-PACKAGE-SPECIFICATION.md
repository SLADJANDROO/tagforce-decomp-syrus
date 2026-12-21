# Card packages and overlays · proposed schema 1

Section 7 of the main specification defines the full card fields, distribution, filenames and examples. A logical original folder may be materialized on export. Ordinary installs need only an importer index and user-authored changes. Never put original assets in source control.

| Logical directory under duel-engine/cards | Purpose |
|---|---|
| original/ | Read-only generated definitions and provenance |
| custom/ | Complete new definitions, one child directory per card |
| overlays/ | Partial changes, one child directory per patch |

A new card requires card.toml. Discover effects/*.lua and summons/*.lua by filename stem. The optional ai.lua, artwork.*, summon.* and attack.* have separate roles. Missing optional files are normal. Warn on ambiguity and use the standard presentation. A pack relationship belongs in distribution only. Build the inverse pack index automatically.

## Adding one listener to an original

Synthetic overlay in overlays/spark/card.toml with effects/welcome.lua alongside it under the same package root.

```toml
id = "lab.spark"
target = "original.100"
```

The overlay ID identifies the package. The target identifies the existing card. This example creates no new card. The local effect key becomes lab.spark/welcome. Require a verified independent attachment point for the declared event. For art only, omit the script. Unspecified fields inherit the base. Reject unknown gameplay fields and incompatible changes to identity. A broken optional art file cannot invalidate a valid trigger.

For a reviewed substitution only, add this table to the overlay manifest.

```toml
[replace.welcome]
binding = "original.100/summon-recovery"
revision = "fixture-v1"
```

The table key must match a local script. It changes that script from addition to replacement. Require a known binding and matching revision. Forbid multiple writers to a field or binding. Report all contenders. Keep the prior valid generation on interrupted installation. A public release may disable replacement until M5 passes.

## Prior package import

An offline importer can translate a verified vanilla_effect target to an overlay, after edition and identity reconciliation. Never infer equivalence from matching numbers. Treat effect.lua as a candidate for manual API translation. Preserve the source directory. Report unknown events, unverified native groups, unsupported targeting and rejected files. Do not execute legacy scripts during conversion.
