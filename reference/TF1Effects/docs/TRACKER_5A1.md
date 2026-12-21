# 5A.1 checklist

- [x] Runtime PSP directory autodiscovery + file read, no shell invocation
- [x] Native C parser for supported `card.toml` profile
- [x] Dynamic immutable metadata registry, per-ID property lookup
- [x] Collision checks (Card ID and password), fail-closed data publication
- [x] CardInfo multi-record clone for all 6 EU text layouts (host)
- [x] Dynamic ownership/restriction records in RAM
- [x] Copy `card.toml` in release artifacts
- [x] Synthetic PSP IO scanner test and six-type schema test
- [x] 4V single-card CardInfo regression (host)
- [ ] PSPDEV build, user PPSSPP test of 4661 and 4007
- [ ] Multi-card rental + thumbnail + cardh/cardm hook generalization and game verification
- [ ] Native Fusion and Ritual recipe publication and actual summon tests
- [ ] All original `kind` values, icons, categories, restrictions, password/collisions tested in PPSSPP
- [ ] Deck save/reload and removal/installation permutations
- [ ] Production-ready TOML 1.0 parser decision and parser fuzz tests
- [ ] Full release of card insertion system confirmed stable across all types

DO NOT mark the final box complete until the native observations exist.
