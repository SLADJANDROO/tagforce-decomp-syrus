# Lua resolution release — 5G10.101

**Implemented author-facing feature**, real Lua/registry/SDK host-tested and
PSPDEV-build checked. No game-runtime proof. This extends the usable DSL;
it is not another research-only milestone.

## Author contract

```
resolve = function(ctx)
    if ctx.targets[1] then
        ctx:release(ctx.targets[1])
        ctx:gain_lp(100)
    end
end
```

`release(target)` is available during **RESOLVE**. It takes one authenticated
selected Monster Zone target from this invocation's `ctx.targets`, like the
existing `destroy` methods. It does not accept raw coordinates, ID, candidate
from `ctx:monsters`, `ctx.self`, event subject, forged copy or a retained old
selection. Current native targeting support still applies; no new G1 target
selection, non-targeting release or arbitrary multi-card/yield contract added.

It requests release/Tribute during resolution, using the real context and
existing SDK `effect_release_monster_set(ctx,&identity,1,&applied)`. This is not
destruction, a generic “send to GY” alias or payment of an activation cost.
The preexisting **COST** `ctx:release(integer)` method retains its old meaning,
implementation and worker encoding. Phase-specific registration keeps the two
forms separate; old operation numbers1..23 stay unchanged; new opcode24 appended.
In RESOLVE, an integer fails; in COST, a selected-target table fails.

Like the existing command API, this method queues a worker instruction and
returns no completion boolean to Lua. The native callback later executes it.
Failure stops subsequent native commands. Lua/worker errors discard the entire
unexecuted reply; native rejection cannot roll back earlier dispatched effects.
The SDK applied mask is native request acceptance, not a final GY receipt.

## Native path, identity and thread safety

New engine method reuses `runtime_selected_field_action` authentication:
per-invocation table token, native index, selected-valid bit, argument count and
shared action budget. No engine call happens on the Lua worker thread.

The callback re-reads the native CardRef, checks coordinates against its worker
snapshot and native targetability, captures live physical identity, then calls
the existing SDK on the callback thread. SDK revalidates ID/serial, invokes
**E2F08(controller,targetSide,targetPosition)** and revalidates after that gate.
Both a replacement before resolve and a replacement during the gate dispatch
nothing. Native ownership/release restrictions are retained; selecting an
opponent monster does not bypass E2F08. The example selects one's own monster.

SDK lowers to **C9D80(realContext,oneBitMask,0Ehex,1000hex)**. It never calls
CA7A4's synthetic cost-context wrapper. Missing module, unavailable identity,
release-gate rejection or zero returned request mask fail closed and stop later
commands. No new MIPS patch, global last-target, event dispatcher or queue added.

## REA evidence and original ABI test

Reference SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Official retained REA6.9.0, read-only local PSPDEV objdump, network disabled.

- CA7A4..CA8C8, `build/evidence/5g10_101/rea-release-abi.json`,
  ev_524104995ff6259374bc3bf96a880346c6ffc414c7bebbf6c52ae14e5d04e272.
  CA854 preserves real context, forms mask, uses0E/1000 and masks boolean result.
  CA7A4 instead builds a zeroed synthetic context for its cost path.
- E2F08..E2FC0, `rea-release-gate.json`,
  ev_ae185b722e5629ae9ec4d177f29416346d1f466e80441a65fc0ad9ddd796700a.
  Prefix confirms actor/target/position ABI, target lookup/Monster-Zone bound,
  global5106 gate and opposing-side5099 relation requirement before later checks.
  Full lower gate is not CPU-executed in this milestone.

Both records complete/exit0/untruncated, original unchanged. Earlier static
release SDK provenance in research/primitive_extensions_abi.json is reused.
`test_native_release_abi_mips.py` executes original CA854 in30 side/position/
result cases and CA7A4 as a discriminating synthetic-context counterexample.
C9D80 is explicitly controlled; no game effect execution claim.

## Host integration and example

`test_lua_release.py` compiles actual Lua5.4, engine, registry, manifest scanner
and **real tf1_field_set.c** with -Wall/-Wextra/-Werror. It checks:
- both effect controllers, exact native mask/0E/1000 ABI and callback thread;
- same ID/coordinates with different physical serial rejected before dispatch;
- replacement during native gate rejected by SDK's second identity check;
- forged/mutated/stale/candidate/nil/integer/extra-argument rejection;
- wrong phase, missing module, native gate denial and zero result;
- stop of following LP, preservation of earlier LP on native failure;
- legacy COST release(integer) emits its unchanged native cost request;
- exact manifest-only-ID example loads G0 and requests release then100LP.

Native engine endpoints are counted/controlled, not the SDK implementation.
Dynamic example kind is a controlled Spell fixture matching its validated TOML;
full game DB/UI is not executed. Example schema and isolated staging checked.
Default five HERO staging remains intact.

Example: `examples/5G10_101_release/cards/release-demo/`. This is an optional
Normal Spell variant of the existing reserved custom demo slot, not an extra
unverified ID. It is not a vanilla-effect Spell override. No new graphics.

## Reproduction / limits

```
python3 tests/test_native_release_abi_mips.py
python3 tests/test_lua_release.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all
```

Default release now contains the implementation; example stays opt-in. No
PPSSPP used, consistent with binary/host-only scope. Native target UI, actual
Tribute handling/replacements/LP and original effects still need game proof.
No blanket once-per-turn, G1 selection, release-cost extension or arbitrary
multi-action rollback added. Every claim above is narrower than those features.
