# TF1Effects 5G10.67 — Normal / Flip / Special `self`, `other`, `any`

**Build:** run `make all` in this directory (Makefile at the ZIP root). It creates a PSP PRX using your Fedora Docker/PSPDEV setup, then stages the new vanilla HERO batch on the host into `release/PSP/PLUGINS/TF1Effects/cards/`. Install the complete release plugin tree after backing up 5G10.66. The source archive does NOT contain a precompiled PRX.

## Lua syntax and compatibility

A single `on` selects exact native event codes (OR). The `observe` field can now be a table with **independent scopes for each summon event**:

```lua
return effect {
    on = {EVENT.NORMAL_SUMMON, EVENT.FLIP_SUMMON, EVENT.SPECIAL_SUMMON},
    observe = {normal="self", flip="other", special="any"},
    condition = function(ctx,event)
        return event.card ~= nil
    end,
    resolve = function(ctx) ctx:gain_lp(100) end
}
```

- `self`: only the physical monster whose effect is running.
- `other`: a physically different monster (including a second copy of the same printed card ID), of either player.
- `any`: self and other. `event.card == ctx.self` compares a physical instance, not an ID.
- Omitting a key means `self` for that specific event. Omitting `observe` entirely means `self` for all summon events.
- **Legacy `observe="other"` or `observe="any"` still applies ONLY to Normal Summon**; Flip and Special retain their previous self-only behavior until explicitly scoped by a table. This avoids changing 5G10.66 cards without notice.
- The `observe` table accepts only subscribed keys `normal`, `flip`, `special` and scope strings `self`, `other`, `any`. Other keys, missing event subscriptions or unsupported values are rejected. Observation of Standby/End/Battle events is not represented by `observe`.

## Native routing

The observer adapters keep one original Group-1 registry record per card, do not modify the native collector's implementation, and never run Lua inside producer callbacks. All three adapters are optional for global broker readiness: a failed new observer cannot disable established self callbacks.

| Window | Original PRX EU callsite | Original function | State |
|---|---|---|---|
| Normal | `+0x1E45C` | collector `+0xB97F4` | Previous 5G10.66 route preserved |
| Flip | `+0x1ED68` | same collector `+0xB97F4` | New opt-in other/any |
| Special | `+0x200A0` | native queue `+0x49E40` | New **experimental, possibly partial route** |

The relocated live JAL is validated against `text_base + native_target` and the original delay slot at each site. The original routine is called exactly once with original arguments; additional native G1 requests are sent only for subscribed, face-up observers. `event_payload` carries a tagged immutable copy of the summoned physical identity, independently for each queued request. Native `source_event` differentiates 6 (Normal), 7 (Flip) and 8 (Special), so a Flip event cannot become a Normal event. The Special adapter preserves the original third queue argument intact.

**Limit of the Special producer:** `+0x200A0` is a real code-8 queue site, but static reverse engineering does not show that every possible Special Summon route reaches this site. Different paths (Fusion, Ritual, revival, Deck) may not be observed through it. Do not claim `observe.special="other"` covers all methods until PPSSPP proves it.

**Fusion vs Ritual:** these are NOT introduced as event constants or `summon_type` values. A code-8 queue event only proves a Special Summon category. The card's printed Fusion/Ritual type does not prove the method used (reviving a Fusion Monster is NOT Fusion Summoning). Existing `[TF1SUM]` read-only source/flags/payload diagnostics remain available for native provenance research.

## Active test cards

`examples/5G10_67_scoped_observers/cards/` (automatically staged, no GIM artwork):

| Vanilla HERO / ID | Normal | Flip | Special | LP per activation |
|---|---|---|---|---|
| Avian 6310 | self | not subscribed | not subscribed | +100 |
| Burstinatrix 6311 | other | not subscribed | any | +200 |
| Clayman 6312 | other | any | not subscribed | +300 |
| Sparkman 6313 | any | any | any | +400 |
| Wildheart 6478 | other | not subscribed | any | +500 |

Standby, End and Battle subscriptions remain in the five Lua scripts; do not confuse their LP increases with the summon-window results. Wildheart's original trap immunity is not modified.

## Quick PPSSPP tests

Read `TEST_RAPIDI_PPSSPP_5G10_67.md`: exactly three primary tests and one optional diagnostic. Observe first `native_hooks_ready=1` and `flip_install=0`, `special_install=0` (if subscribed).

## Validation boundary

PASS on host: original EU binary hash and six relevant MIPS opcodes; host real Lua5.4/C 80 historical cases and new independently scoped events, same-ID physical copies, 12 malformed scopes rejected, relocated install checks and signature tampering, MIPS32r2 compilation of actual observer component (including PSP logging branch), default card staging. **No PSPDEV build or PPSSPP run of 5G10.67 performed here.**
