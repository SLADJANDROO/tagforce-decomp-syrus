# Effect damage — HOST/STATIC TESTED, LIVE PENDING

`effect_deal_damage(ctx, player, amount)` forwards the actual native context
to BD388, the original effect-damage router. It supports either recipient player
and exact positive amounts 1..65535. Invalid inputs, missing engine and address
overflow reject before native dispatch. It retains original source attribution,
proxy/interception routing and existing prevention rules instead of writing LP
or using cost payment. Native battle damage is a separate path.

OK means the router was called, not that damage reached the requested player.
Native prevention, redirection or replacement can change the outcome. The
original router return is not exposed as a universal damage-applied boolean.
This adapter does not implement custom replacement/prevention policies or cost
and activation admission. It needs a dedicated live test, including prevention
and redirection controls.

Pass the real context supplied to the native callback. Proxy branches can read
additional native fields beyond the public 24-byte view; a copied/fabricated
context is unsafe and omits native metadata. The adapter preserves pointer
identity and allows native routing to update its own context state.

The original Monster resolver F1C0C directly supplies recipient=opponent and
amount=500 to this router. The shared Spell LP resolver uses it for negative
LP changes. Core BD4B4 saturates positive amounts at 65535; this adapter rejects
larger values to preserve the author's exact requested amount.

Host tests verify forwarding, both recipients, magnitude bounds and rejection
without dispatch. `python3 tools/audit_effect_damage.py ORIGINAL_PRX` verifies
caller/router/core instruction anchors. Evidence: research/effect_damage_abi.json.

The deferred integrated probe uses Dian Keto 4348 for 700 opponent damage followed by 300 controller LP recovery after successful router dispatch. It passes the actual native callback context and does not claim prevention implies recovery suppression: dispatch success permits recovery even if native prevention removes the damage. Host composition tests cover both controller sides and missing-router rejection. The single live checklist is release/integration_live_probe/TEST.md; this artifact remains LIVE PENDING.
