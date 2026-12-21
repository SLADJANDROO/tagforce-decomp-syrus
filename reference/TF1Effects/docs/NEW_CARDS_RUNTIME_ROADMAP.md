# New Cards — technical status and native-hook roadmap

This branch extends **existing** TF1Effects. It is NOT a new plugin and makes NO
changes to EBOOT, EHP, CIP, or atlas assets on disk. Opt-in card 4661 is an
**authoring example**, not yet a playable card. The original card effect system
continues to work independently.

## Implemented and host-tested

- `Tf1NewCard` authoring descriptor: original properties, UTF-8 source name and
  description, all 34 persistent `CARD_Genre` categories, effects, 3 embedded
  PSP-GIM images, standard Fusion recipes, standard Ritual recipes.
- Card ID registry (`tf1_new_card_find`) returns `NULL` for unknown IDs so native
  hooks can later delegate to vanilla without misusing an invalid index.
- Separate Fusion/Ritual and image lookup APIs; no placeholder native pointers.
- `CARD_Prop` packed words, Ritual packed recipe; validation for IDs, stats,
  image container headers, tag validity and matching recipe identity.
- `TF1_CARD_FLAG_NEW_CARD`: an effectless normal monster is valid in the existing
  effect registry; vanilla effect registrations and their strict checks remain.
- Opt-in new-card selection (`ACTIVE_NEW_CARD_IDS`) is separate from existing
  Spell/Effect modifications (`ACTIVE_CARD_IDS`).
- Build-time embedding of the three user GIMs into the PRX with no external
  asset files at runtime. Does **not** certify the texture payload or its formats.

## Not implemented and must not be claimed

- No EBOOT card-database hook; new Card ID does not yet exist to game UI.
- No Deck Editor enumeration hook or save-data compatibility proof.
- No high/medium CIP image loader hook or `cis_all.gim` texture override.
- No native Fusion/Ritual lookup hook (only authoring records and packers).
- No verified native text encoding/render adaptation.
- No confirmed PPSSPP runtime test or PSP PRX build for new cards.

## Native research targets (EU version, module-relative)

- EBOOT `0x4743C` resolves `CARD_IntID` through the vanilla `4000..6957`
  namespace. Record offsets in `CardDatabaseRoot` include `CARD_Prop +0x30`,
  `CARD_Genre +0x24`, and `CARD_IntID +0x38`.
- EBOOT `0x4D998`/`0x4DA50` initialize high/medium image packages;
  `0x4DB7C`/`0x4DD24` access their ID-indexed entries.
- `libdeck.prx` and `libselect_card.prx` reference `cis_all.gim` in `all_*.ehp`.
  The seven 512x512 atlas frames have 23 columns * 17 rows of 22x30 tiles.
  Intercept actual texture selection/texture upload, not a disk GIM rewrite.
- Native Fusion recipe table: `libduel_eng:0x10ACB4` (94 records * 8 bytes),
  lookup near `0xA0454`. Ritual packed table near `0x10AFAC`.

**Priority:** first replace three pictures of an EXISTING card at runtime using
read-only assets in the PRX; then make NEW Card ID 4661 visible, selectable,
playable, save-safe; finally connect Fusion/Ritual and effect callbacks. Hooks
must be guarded by module version/original instructions, and fail back to
vanilla on any unexpected state. Use no patches to original game files.

## Adding a card (authoring only, until hooks are validated)

1. Put your three actual PSP-compatible GIMs in a local directory.
2. Run `python3 tools/embed_new_card_gim.py --id 4661 --high h.gim --medium m.gim --thumbnail s.gim`.
3. Review `src/new_cards/card_4661.c` and its `.properties`, `.tags`, `.effects`,
   `.fusion_recipes`, `.ritual_recipes` fields.
4. Run `make host-test`, then `make ACTIVE_NEW_CARD_IDS=4661` when PSPDEV is available.
5. **Do not install this build as a playable new-card release yet.** The native
   database and graphics hooks listed above must be proven in PPSSPP first.
