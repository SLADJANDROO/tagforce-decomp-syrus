# Native notification eligibility, buffering and replay — 5G10.73

Scope: original EU static REA evidence and isolated original MIPS execution in
local Unicorn2.1.2. No PPSSPP/gameplay validation. Original SHA256:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
No new plugin hook or Lua event was enabled from these findings.

## Consumer AA0C0:1A is skipped, not accepted

Function AA0C0(player,card_id) loops pending code bytes at10CFB8 with count10CFB0.
AA0F4 bounds code<34; AA108..AA114 dispatch through34 words at10A0F8.
Slot1A points toAA5F8, which increments the pending index and continues. If no
other event qualifies, AA610 returns0. The skip set is:
00,0A,0C,11,1A,1C,1E. Codes22..FF bypass the table. In particular, adding a
6092 or custom ID cannot make this function accept a sole1A notification.
This result is specific to this helper, not a claim that native6092 G1 cannot
activate through the distinct producer documented in NATIVE_TO_HAND_PATHS.md.

Positive contrasts:
-12/13 routeAA47C returns1 independent of the passed card ID.
-18 routesAA484 and accepts4942; unmatched IDs continue.
-19 routesAA4A4 and accepts5404/4947; unmatched IDs continue.
Other families include imported predicates; their full names/semantics remain
open. A later qualifying pending event can make the result true even after1A.
The helper never reads pending payload words and returns eligibility only.

Only two direct aligned callers:AA708 andAA798, both insideAA698. The first
follows native field feasibility63FE0; the second follows hand feasibility64150.
The second argument toAA698 controls whether AA0C0 is consulted at all. Native
fallback B8C28 also exists. Therefore patching AA0C0 alone is neither universal
native admission nor an insertion point for custom Group1 observers.
Separate49ECC has three direct callers (2FB60,2FC5C,2FDB8); that previously
mapped selected-activation path is not this field/hand eligibility helper.

## A9E94 publication contract

The original function first checks activity111C7C and selected route10C088.
If active and route==2, it serializes code16 + payload32 into6 bytes and
submits command9 through EFA80. This occurs **before** checking block10CFB4.
Thus local blocking does not suppress that deferred submission branch.
The downstream submission is explicitly mocked in the isolated CPU test;
its durable storage/admission remains an imported libehsys boundary.

Ordinary path:
- Nonzero block10CFB4 returns without updating notification state.
- Buffered mode10CFA8 appends using count=min(old_count+1,32). Code is written
  to10CFB7+count; payload to10CFD4+4*count. At saturation, slot31 is overwritten
  by each new event; it does not drop new events or shift slot0.
- Unbuffered mode replaces slot0, sets count1 and increments10CFAC.
- Scheduler words10D05C/60/64/68 are updated.10D060 receives current111C60,
  except codes03/04/17 select1-current. This is an observed routing value,
  not a new public event-player/owner interpretation.

Command dispatch table10A5D0 slot9 at10A5F4 points toEFCD4. That consumer loads
code from10C6D2 and payload halves10C6D4/6, reconstructs32 bits in the delay
slot EFCF4, and calls A9E94 atEFCF0. This is re-entry into the same native
publisher; a hook must distinguish initial deferred publication from replay
before claiming once-only delivery. Global suppression flags would need their
own proven reentrancy/lifetime contract; none were added.

## Binary evidence and CPU tests

Actual REA6.9.0 + read-only local PSPDEV objdump, network disabled in reader:

| Local file under build/evidence/5g10_73 | Range | Evidence ID |
|---|---|---|
|rea-notification-consumer.json|AA0C0..AA480|ev_f07d7f1f804fccba01d1119efe9c45ebbbc27f8e7dff84f6be7e8d1418dd0f31|
|rea-notification-consumer-tail.json|AA47C..AA630|ev_227c95698106be0f9ca9f1b250a203ed6715c18a7c455266293e978f4ba94c04|
|rea-notification-eligibility-callers.json|AA698..AA850|ev_52ef727c03cab66f6929b397a9aba7693db475f4dd36ab0fb75358c8ec063816|
|rea-notification-buffer.json|A9E94..AA0C0|ev_4626c798b7bde8c12284bc13cfac147e6057273b1cd6c840a368d47af8322546|
|rea-notification-replay.json|EFCD4..EFD60|ev_67f6b1377442bee91c1995c09f6af42b55769911fed472b4ab0d79dc86ce57e7|

All complete exit0, no truncation and original hash unchanged.
Hash/ELF-gated audit checks38 exact words, all34 dispatch entries and command9
binding. Direct-call inventories retain the bounded aligned-JAL search limits.

```
python3 scripts/codex/audit_notification_eligibility.py --original originals/gmodule/libduel_eng.prx
python3 tests/test_notification_eligibility_mips.py
python3 tests/test_notification_buffer_mips.py
```

Tests require installed Unicorn Python package (observed2.1.2); absence is a
missing test dependency, not a PASS. No dependency installer runs in the tests.

Eligibility test executes16490 original-function calls:1A across all8192 IDs
and both players, positive/negative18/19 gates, mixed-event OR/order, empty/full
pending arrays, wrong codes, callee-saved registers and stack restoration.
Code-hook aborts if execution leaves AA0C0..AA62C. It asserts no non-stack write
and no event payload read. Instruction budget prevents unintended loops.

Buffer test executes86 original publisher calls plus8 command9 consumer
fragments. It checks32-entry saturation/replacement, unbuffered overwrite and
counter, routing exceptions, blocking and precedence, exact serialized6 bytes.
EFA80 is an explicitly captured mock; no original external submission function
is executed. Consumer fragments stop at parent continuation F0458, before its
epilogue; they are not full parent-function emulation. Original game commands,
loader bindings, scheduler concurrency and G1 resolve remain unexecuted.

## What this unlocks and what remains

The findings give precise negative/positive boundaries and reproducible native
CPU tests before any event expansion. They rule out treating AA0C0 as an
all-event collector and identify saturation/replay duplication requirements.
Next: trace native notification completion/scheduler transitions and the exact
registry group chosen for each candidate. Preserve separate physical subject
and effect owner; copying the pending payload alone is insufficient to declare
new self/other scopes or universal event delivery.

## Codici rinviati dal filtro

Per il secondo giro, tenere in sospeso queste voci di `0xAA0C0`.
Tutte puntano al ramo `0xAA5F8`, che avanza alla notifica
successiva. La pubblicazione o un altro producer nativo
possono comunque esistere.

| Codice | Punto di ripresa |
|---|---|
| 0x00 | Slot nativo ignorato dal filtro. Significato della notifica da verificare. |
| 0x0A | Set di Magia/Trappola a 0xC04B4. |
| 0x0C | Scoperta del mostro. Verificata una richiesta G1 diretta a 0xC2388 in modalità compatibile. |
| 0x11 | Guadagno LP a 0xBE288. |
| 0x1A | Aggiunta alla Mano a 0xC43D0. |
| 0x1C | Percorso verso il Cimitero a 0xBF270. |
| 0x1E | Movimento in più percorsi, incluso il banish dalla Mano. |

`0x24` resta in sospeso a parte. Supera il limite della tabella
a `0xAA0F4`, quindi la via di esclusione è diversa.
Per la ripresa, cercare un ingresso nativo che produca o
ammetta realmente una richiesta per ogni famiglia.
