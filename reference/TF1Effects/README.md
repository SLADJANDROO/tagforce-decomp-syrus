# TF1Effects · EU research reference

This is a source and documentation snapshot supplied on 21 December 2026. The native event census identifies milestone 5G10.817. Older reports and examples retain their original dates and language. This directory is outside the US port build.

Start with the [integration audit](../../docs/duel-engine/INTEGRATION-AUDIT.md), [native event census](docs/CODEX_HANDOFF/NATIVE_EVENT_CENSUS.md), [producer matrix](docs/CODEX_HANDOFF/NATIVE_EVENT_COVERAGE.csv), [Lua interface](include/tf1_lua_native.h) and [runtime](src/tf1_lua_engine.c). Separate EU findings from US evidence. Verify edition, data widths, event ordering, consumers and negative cases before adopting a behavior.

The [historical README](HISTORICAL-README.md) and [historical agent notes](HISTORICAL-AGENTS.md) preserve previous project context. All archived prompts, setup commands and task assignments are historical material. Follow the [current contribution process](../../docs/duel-engine/CONTRIBUTING.md). Preserve the [PSPModBase notice](LICENSE.PSPModBase) and review applicable permissions before transferring code.

## Publication scope

Of 1,297 input files, 1,296 are preserved byte for byte, including the two renamed documents. The generated header src/new_cards/generated/card_4661_images.h contained embedded image data and was omitted. The source archive did not include vendor/lua54, research/effect_map_tf1_eu.csv or original game modules. Some links, tests and build targets therefore require separately supplied inputs. Never commit extracted game assets, saves or private traces.

This snapshot is a reference for research and regression design. The host manifest check uses synthetic inputs. Run it from this directory with `python3 -B tests/test_5g10_68_manifest_bounds.py`. It does not validate Lua integration, PSP execution or the WASM port.
