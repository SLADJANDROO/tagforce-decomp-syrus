# Static root cause: free Graveyard browsing regression

Target: Yu-Gi-Oh! GX Tag Force 1 EU `libduel_eng.prx`
Known-good SHA-256: `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`

## Proven free-zone path

Normal free Graveyard browsing does not bypass the CandidateEnumerator system.
The pristine binary executes:

```text
2FE40
  -> 470F0(player, mode=6, card_id=0xFFFE, zone=0x0E)
      -> B8BC8
      -> CandidateEnumeratorRegistry[0xFFFE]
      -> 0x318F4
```

The original 364-row registry contains the system sentinel:

```text
0xFFFE -> 0x318F4
```

`0x318F4` contains an explicit `zone == 0x0E` branch and calls `DEFA0`, the
Graveyard physical-index resolver. Therefore the generic `470F0`/`47158`
path is part of ordinary UI list construction and cannot be persistently
intercepted by the custom-effect SDK.

## Why earlier architectures regressed the UI

All failed variants touched a surface shared by the system sentinel:

1. relocating/extending the global CandidateEnumeratorRegistry changed the
   registry used by `0xFFFE`;
2. globally hooking B8BC8/B8C28 intercepted `0xFFFE` dispatch;
3. persistently hooking `0x47158` still intercepted free-zone `470F0`.

The seven custom Spell effects could still work because their Card IDs used
custom enumerators correctly, while free Graveyard browsing depended on the
special `0xFFFE` system path.

## Zero-persistent-hook design

The current implementation patches nothing at `tf1_candidate_registry_bind()`.
Outside a currently executing custom C callback, these remain pristine:

```text
67A70  -> B8C28
A466C  -> B8C28
A46CC  -> 470F0
47158  -> B8BC8
05A34  -> B8BC8
B8BC8/B8C28 entry points
CandidateEnumeratorRegistry (364 rows)
```

Custom feasibility is computed directly in C.

During one custom `select_off_field_cards()` invocation only:

```text
A466C -> tf1_candidate_dispatch_delta_custom
A46CC -> tf1_candidate_dispatch_effect_list_custom
```

Inside the nested custom `A46CC` call only:

```text
47158 -> tf1_candidate_dispatch_reset_custom
05A34 -> tf1_candidate_dispatch_reset_custom
```

Pristine native `470F0(mode=6)` still owns the UI state machine. The two deep
call sites are restored before the A46CC adapter returns, and A466C/A46CC are
restored before `select_off_field_cards()` returns.

Thus the free-zone path `2FE40 -> 470F0(0xFFFE, zone)` can only execute while
all candidate/list instructions are vanilla.

## Validation

Host regression test verifies:

- bind patches zero candidate/list words;
- A466C/A46CC change only inside a custom selector scope;
- 47158/05A34 change only inside the nested custom list-build scope;
- every word is vanilla again before the custom callback returns;
- the vanilla 364-row registry remains byte-identical.

`tools/audit_offfield_probe.py` verifies the pristine EU binary, including
`0xFFFE -> 0x318F4` and all call-site baseline words.


## 2026-09-07 relocation correction

The first zero-persistent-hook implementation restored the GY UI but produced only vanilla card effects. The UI isolation itself was correct; candidate backend initialization was not. The five scoped JAL sites are all `R_MIPS_26`, so runtime words are loader-relocated. Comparing them to, or restoring them with, raw file encodings makes the bind fail or corrupts live control flow.

The corrected implementation computes every native expected/restore JAL from the live `duel_base + target_offset`. Candidate-backend initialization is also non-fatal to the main effect lookup.
