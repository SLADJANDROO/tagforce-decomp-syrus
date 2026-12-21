# Milestone 4K: Custom restriction metadata and sidebar audit

Base: 4J (noleggio 4I, bounded arena 4G). The original PSP game, ISO,
EBOOT, CIP/EHP and vanilla limitlist are unchanged.

## Working source implementation: restrictions

`Tf1NewCard.restriction` is an authoring-only enum, defaulting to UNLIMITED
(3 copies). Other values: LIMITED (1), SEMI_LIMITED (2), FORBIDDEN (0).
`tf1_custom_states_initialize` prepares one 4-byte record per compiled
new card ID and updates **only bits 16..17** (native EBOOT +0x3A454,
`record[2] & 3`). Bits used by the password unlock are unchanged.
`tf1_ownership_guard_hook` resolves registered new card IDs to individual
plugin-owned RAM records, leaving all unregistered IDs on the original path.
The complete state is session-only: it does not save/load custom ownership
or restrictions. The current DB/index bridge still registers **only 4661**;
registering further custom IDs requires extending CardInfo, rental index and
texture consumer capacities. The restriction registry is forward compatible,
NOT evidence that the complete multi-card game path is ready.

## Sidebar: NOT SOLVED YET — verified facts

Screenshot shows a large card back with empty information strip while
Blue-Eyes artwork appears on the selected battlefield card. The full details
view works, indicating at least one native metadata path resolves.
`tf1_image_probe_id` forwards ID 4661 to donor 4007 at two EBOOT image API
entrypoints only; this does **not** prove every sidebar renderer consumes these
entrypoints. `libdeck.prx`, `libduel_draw.prx` and `libselect_card.prx` import
CardInfo text getters `EBOOT+0x4746C` / `+0x474B8`, while duel drawing uses
additional distinct image resource manager operations, so a single donor
image substitution does not cover all UI surfaces.

Do not claim a sidebar fix from a banlist-only build. The next safe step is
tracing the quick-preview selected Card ID and its visibility/face-up flags
against the details mode before changing UI code. Do not blindly patch a
face-down visibility guard or return a donor ID to every CardInfo getter: that
could reveal opponents' hidden cards or substitute donor metadata.

## Testing and performance

Keep `PADDING_SIZE=0x400000` (scalability test). The 4G one-partition CardInfo
arena is unchanged. New state slots are static, 8 bytes/card, no malloc.
Custom restriction logic has host tests with 2 compiled new cards. Native PSP
linking and PPSSPP runtime testing remain necessary.

### Verification performed (authoring session)

- Host unit test with 4661, 4662, 4663, 4664: runtime slot counts
  3/1/2/0 and independent unlock bits: PASS.
- Static original-EBOOT ownership guard signature: PASS.
- Static original `libpassword`/`libselect_card` rental callsites: PASS.
- PSP-target MIPS assembler: PASS (linking requires PSPDEV).
- Full historical host tests: interrupted by time limit after multiple passing
  checks; not marked as complete.
- No PPSSPP runtime verification of this source revision.
