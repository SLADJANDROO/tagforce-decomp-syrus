# Custom-card artwork contract (asset authoring only)

The input layout is `cards/<external_card_id>/{cardh.gim,cardm.gim,thumbnail.gim}`.
`tools/embed_new_card_gim.py --assets-root cards --id 4661` compiles those
byte payloads to a generated C header. `Tf1NewCard.images` already owns the
three descriptors and `tf1_new_image_find(id,kind)` returns stable PRX memory.
No external PSP runtime file is read; no original EBOOT/PRX/EHP/CIP/GIM is
modified. `PADDING_SIZE=0x400000` is unchanged.

## Two distinct stages

1. **Temporary visual test (current)**: route custom ID 4661 to existing donor
   art (4007), independently for high/medium display and atlas-based thumbnail,
   while retaining ID 4661 for CardInfo text, stats and effects. Do not replace
   CARD_IntID or CardInfo metadata with donor data.
2. **Final renderer (future)**: dispatch by card ID and image kind to each
   card's embedded GIM bytes. The native CIP decoder ABI, decoded texture
   ownership/caching, and atlas tile consumer still need static tracing and
   PPSSPP verification. Image bytes being embedded does not mean they render.

At this milestone the runtime images are **not** altered. There is no new
sidebar hook or claim that the sidebar is fixed. The generator is not run
implicitly as part of `make package`, because no three real source assets
have been provided and the previous placeholder bytes are intentionally kept.
