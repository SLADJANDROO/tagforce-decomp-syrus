# Rapporti 100

Materiale storico. Per lo stato corrente consulta [l’indice](../README.md).

## rapporto-5g10-100

# 5G10.100 — ammissione originale e guard sui record

Eseguiti C77F4 e DADC0/DAAC8 originali all'interno dell'orchestratore C9D80.
PASS192 combinazioni per modalità e negativi: slot vuoto, tracker esistente,
gate generale/distruzione/banish, flag contesto e4696, classe/chiave5395.
Helper legali/DB e routing/preparazione restano controllati; nessun gioco eseguito.

Il lavoro99–100 consolida il contratto delle azioni istantanee; non dichiara
completo il backend di replacement o una nuova primitiva Lua. Dettagli e limiti:
docs/CODEX_HANDOFF/NATIVE_MASKED_ACTION_AND_ADMISSION.md.

Verifiche finali regressioni/build/archivio nel diario CODEX_PROGRESS.md.

Verifica finale: regressioni host complete e test focalizzati PASS; make all
e build da ZIP estratto PASS senza warning/errori, PRX identici alla86.
Archivio con Makefile in radice e cinque HERO verificato, senza originali.

---

## rapporto-5g10-101

# 5G10.101 — nuova operazione Lua concreta: release(target)

Implementato `ctx:release(ctx.targets[1])` durante la risoluzione: una carta
selezionata e autenticata passa al vero SDK di release, con gate nativo e doppia
rivalidazione dell'identità. Opcode24 aggiunto senza cambiare1..23.
Il precedente `ctx:release(1)` nella funzione cost resta invariato e testato.

Esempio completo opzionale: examples/5G10_101_release/cards/release-demo/.
Manifest ID-only, Normal Spell sullo slot demo già riservato; seleziona un proprio
mostro, richiede Tribute e poi100LP. Testato il file Lua esatto tramite scanner
manifest, registro G0 e SDK reale host. I cinque HERO di default non cambiano.

PASS test nuovi Lua/C/SDK e MIPS30 casi ABI; casi identità cambiata prima/durante
gate, forgery/token vecchi, errori fase/argomenti, engine/gate/risultato nullo e
arresto delle azioni successive. Nessun rollback delle mutazioni native già
eseguite inventato. Endpoint motore controllati; nessuna conferma nel gioco.

File prodotto: include/tf1_lua_native.h, src/tf1_lua_engine.c,
src/tf1_lua_native.c. Test, fixture, esempio, runner e documentazione aggiornati.
REA/limiti: docs/CODEX_HANDOFF/LUA_RELEASE_TARGET.md.
Verifiche finali build/regressioni/ZIP e hash nel diario CODEX_PROGRESS.md.

Verifica finale: suite host complete PASS, varianti runtime/costi PASS, esempio
esatto/schema/staging PASS, make all e build da ZIP estratto PASS senza warning.
PRX identici tra build: SHA256
657393e9d8a944da5ecde323a35c530be3004fec69466be1c44f34d4087929b7.
ZIP completo con Makefile, sorgenti, cinque HERO e nuovo esempio; originali
esclusi. Patch sorgente contro100 verificata con dry-run. Nessun PPSSPP.

---

## rapporto-5g10-102

# 5G10.102 — nuova operazione Lua: Deck banish face-down

Implementato `ctx:banish_selected_deck_facedown()` con selezione nativa di una
carta del proprio Deck. Opcode25, identità fisica privata e callback al vero SDK.
Non è un costo o il completo effetto Capsule: nessun ritorno differito installato.

PASS Lua G0/G3 con entrambi i giocatori, reindex della copia selezionata, negativi
su owner/zona/key/ref/arity, filtro, shuffle esplicito e arresto delle azioni
successive. PASS vero API/getter C; PASS4096 casi MIPS del producer originale.
Endpoint motore controllati, nessuna prova nel gioco.

Esempio opzionale: examples/5G10_102_deck_banish/; ID solo nel TOML, variante
Normal Spell dello slot demo già riservato. Schema/staging verificati. Cinque
HERO predefiniti e precedente release(target) mantenuti.

REA, file e limiti: docs/CODEX_HANDOFF/LUA_SELECTED_DECK_FACEDOWN_BANISH.md.
Risultati finali build/regressioni/ZIP nel diario CODEX_PROGRESS.md.

Verifica finale: suite host completa e varianti runtime/costi PASS; schema e
staging PASS; make all e build da ZIP estratto PASS senza warning/errori.
PRX identici:001e2fcbaa4fa30ecdccf6751b592b515fecbd1d866c6c45dc9f3e047573c49f.
Archivio con Makefile, sorgenti, cinque HERO ed esempio; originali esclusi.
Patch contro101 verificata con dry-run. Nessun PPSSPP.

---

## rapporto-5g10-103

# TF1Effects 5G10.103 — Lua selected Deck Spell Set

Implemented ctx:set_selected_deck_spell(), opcode26, native own Deck count1
selection with optional kind="nonfield_spell". Delegates existing C SDK and
native C440C action41; first free own S/T slot, mandatory Spell/non-Field type,
physical identity and ownership checks. One queued Set per reply. G0/G3 support;
previous Lua contracts, default make all and five vanilla HERO retained.

REA evidence: C440C..C4530 and native Trivella-Ingranaggio Antico F19E0..F1C08;
JALC440C atF1B48, separate activation lockC14B4 atF1B6C, later shuffleC05F8
atF1BEC. The Lua primitive does not reproduce the whole original procedure or
its deferred shuffle. Native ABI packs source/key/destination in action41;
zero face/flags. Full contract, evidence IDs and tests:
docs/CODEX_HANDOFF/LUA_SET_SELECTED_DECK_SPELL.md.

Tests: real Lua/registry/scoped selector positive/negative fixture; unchanged
C SDK with x86 import stubs; original C440C5120 packet cases with controlled
CD700. Runtime/cost flag variants passed. Full suite/build results recorded
in docs/CODEX_HANDOFF/CODEX_PROGRESS.md. This is host/static + PSPDEV validation,
not game proof. No PPSSPP, ISO, profile or saves accessed.

Changed production:include/tf1_lua_native.h,src/tf1_lua_engine.c,
src/tf1_lua_native.c. Tests:host_unused_field_actions.h, three new C/Python/MIPS
fixtures and scripts/codex/run_checks.sh; report and handoff documentation.
No new native event labels, G1 entries, per-card MIPS patches or private assets.

Repro:
python3 tests/test_lua_deck_set.py
python3 tests/test_selected_deck_set_sdk.py
python3 tests/test_selected_deck_set_mips.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all

Final verification: sequential full host suite PASS, focused Lua/SDK/MIPS PASS,
runtime/cost variants PASS. Default PSPDEV make all and extracted source ZIP
make all PASS without compiler warnings/errors, identical PRXs:
88a6c1443dc17a6b5d2c1698c4feb5e77b192d3bafe0dbbb5b34df074eda51eb.
Original EU unchanged. Previous102 backup retained. Five HERO intact. Source
patch applies dry-run to102. ZIP includes root Makefile/sources/own plugin and
excludes proprietary binaries/game images; no new card artwork or default IDs.

---

## rapporto-5g10-104

# TF1Effects 5G10.104 — Set Deck Spell with deferred shuffle

Implemented author-facing syntax:

```lua
return effect {
    target={zone="deck",player="self",count=1,kind="nonfield_spell"},
    resolve={native="set_deck_spell_and_shuffle"},
}
```

The existing native G0/G3/own-Deck selector is reused. A specific C continuation
accepts Set at phase80, returns7F, then submits native shuffle and returns0.
State/controller is carried in unused operand4 of each native context; no global
pending effect or worker replay. Physical identity, owner, mandatory type and
SDK full-S/T checks remain. Duplicate entry/continuation and failed shuffle do
not repeat commands. Existing103 instant method and86 standalone procedure stay
compatible. Costs/conditions/G1 triggers and arbitrary Lua yielding are not
introduced by this descriptor. Optional same-reserved-ID demo; five default
HERO remain unchanged.

REA verifies original F19E0 Set126->125, separate activation lock125->100,
shuffle100->0 and C05F8 opcode54 native seed packing/delay slot. Twelve original
MIPS scenarios cover both players and physical keys0/1/18/255/510/511. Imports,
selector cursor and command endpoint are controlled. The new composition does
not reproduce Drill's cost, activation lock or whole procedure. Separate callback
order is proven; native placement/queue-drain/game admission is not.

Focused host Lua/compiler/registry/selector/continuation tests cover G0/G3,
both players, physical reindex, wrong key/zone/owner/type/count/phase/engine,
repeat entry, consumed failed shuffle, two copied contexts with same card ID
and different physical keys, rejected mixed descriptors and legacy syntax.
Full host regression and runtime/cost flag variants pass; an intermediate
compile regression with costs disabled was repaired using matching parser guards.
No original PRX modified or uploaded, no emulator or ISO used.

Contract/evidence/repro:
docs/CODEX_HANDOFF/LUA_SET_DECK_SPELL_AND_SHUFFLE.md
Progress/build hashes:docs/CODEX_HANDOFF/CODEX_PROGRESS.md

Commands:
python3 tests/test_lua_set_shuffle.py
python3 tests/test_native_set_shuffle_phases_mips.py
python3 tests/test_lua_native_procedure.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all

Final verification: final full sequential host suite PASS; focused continuation,
legacy procedure,12 original phase/packet cases, runtime/cost variants and sample
schema/staging PASS. Default make all and fresh extracted final-code source ZIP
make all PASS without warning/error; byte-identical PRXs:
b3820c3cac8fccd262365c041db739fb727c5c163035e117023ec32d2ee42260.
Original EU hash unchanged. Final stale-context marker initialization/consumption
guards tested. Build and release ZIP include only our plugin binaries; proprietary
assets/images excluded, root Makefile and five HERO preserved. Source patch
baseline is final103 ZIP. Detailed results remain in CODEX_PROGRESS.md.

---

## rapporto-5g10-105

# TF1Effects 5G10.105 — Lua Set from own Hand/Graveyard

Added ctx:set_selected_spell_trap(), append-only opcode27. Own static Hand/GY
count1 native selector, optional kind filter; mandatory non-Field Spell or Trap,
owner/physical reference and free S/T slot checks. Duplicate Set in a worker
reply is rejected before submission using a guard shared with103. No implicit
shuffle or activation permission/lock is inherited; Deck103/104 remain separate.

Also hardened existing C SDK generic Set: new reusable checked selected getter
verifies the current descriptor's split physical serial, using existing
checked_selected_entry. A same-ID/different-key inconsistency is rejected before
native dispatch. This defensive case was demonstrated in a controlled host
fixture, not observed as a game regression. Existing unvalidated getter stays
compatible; public checked helper preserves output on failure.

REA verifies shared C440C native producer callers with Hand11/GY14. Those
examples pass face1; they are counterexamples to assuming all opcode41 requests
are covered Set. New method requests face0/flags0 through existing SDK. Native
producer packet tested in10240 original-instruction cases; queue consumer,
placement, animation and activation legality remain unproved. No emulator used.

Verification:16 real-Lua G0/G3/owner/zone/type combinations plus negatives;
48 actual SDK Set requests with x86 import stubs/all five first-free slots and
physical/type/owner/count/full-field/engine negatives. Original MIPS10240
packets with controlled CD700. Manifest/staging of opt-in reserved-ID demo PASS.
Final build/regressions/hashes are in docs/CODEX_HANDOFF/CODEX_PROGRESS.md.
Contract, REA IDs and exact command provenance:
docs/CODEX_HANDOFF/LUA_SET_SELECTED_SPELL_TRAP.md.

Changed product:include/tf1_lua_native.h,include/tf1_api.h,
src/tf1_lua_engine.c,src/tf1_lua_native.c,src/tf1_api.c,
src/tf1_authoring_protocols.c. Tests:new Lua/SDK/MIPS tests, shared fail-closed
stub, legacy authoring wrapper, runner. Example and handoff ledgers updated.
Default make all and five HERO preserved, no new GIM/proprietary resources.

Repro:
python3 tests/test_lua_spell_trap_set.py
python3 tests/test_selected_spell_trap_set_sdk.py
python3 tests/test_selected_spell_trap_set_mips.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all

Final verification: full sequential host suite PASS; final actual SDK/getter,
legacy authoring assertions, runtime/cost variants and example schema/staging
PASS. Root make all and extracted source ZIP make all PASS, no compiler warning/
error, byte-identical PRXs:
ae4c58fc8c8091145416d6b6dd09f1a3a9437b3bf425e6dfd16193718c225dba.
Original EU hash unchanged, prior104 build retained. Five default HERO intact;
ZIP root Makefile/sources/own PRXs only, no proprietary binaries/images/GIM.
Patch baseline final104 ZIP; final CRC/manifest/privacy validation documented
in build/evidence/5g10_105 and CODEX_PROGRESS.md. No game proof claimed.

---

## rapporto-5g10-106

# TF1Effects 5G10.106 — Selected off-field reveal request

Implemented ctx:reveal_selected(), opcode28. Existing own Hand/GY/Deck/Banished
count1 native selector, G0/G3 and physical identity reused; no raw ID/index or
fake field target. Optional native kind filters preserved. Actual C SDK now
uses105 checked selected getter, rejecting stale same-ID/different-key mappings.
No card movement, private dispatcher, permanent hand-visibility policy or
additional activation permission is introduced.

REA rechecked command table10A21C+2B*4 ->CDBAC ->D6580. The original handler
reads10D0C2 and forwards UI event36 with that parameter, then clears10D8CC.
Literal2B atA1438/CB9EC callsF7588 and atCFCF8 calls48688: distinct namespaces,
not command2B producers. Full evidence IDs and opcode/delay-slot details:
docs/CODEX_HANDOFF/LUA_REVEAL_SELECTED_OFFFIELD.md.

Tests:16 real-Lua G0/G3/player/zone positives plus reindex/filter/identity/owner/
counts/arity/phase and SDK-failure negatives; repeated requests, consecutive
same-ID/different-key copies. Actual SDK/base+checked getters with x86 import
stubs:16 requests, four zones, two players, physical/bounds/operand/engine guards.
Original D6580 executed for512 keys; UI endpoint captured, not rendering.
Dispatcher entry statically checked; full queue decoder and game admission not
executed. Historical user-reported C SDK reveal probe is not attributed to this
new Lua bridge or current PRX.

Changed production:include/tf1_lua_native.h,src/tf1_lua_engine.c,
src/tf1_lua_native.c,src/tf1_authoring_protocols.c. New Lua/API/handler tests,
fail-closed fixture stub, runner, optional demo and handoff ledgers updated.
Default five HERO and make all unchanged; no new GIM/proprietary assets.

Repro:
python3 tests/test_lua_reveal_selected.py
python3 tests/test_selected_reveal_sdk.py
python3 tests/test_selected_reveal_handler_mips.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all

Final results/build hashes:docs/CODEX_HANDOFF/CODEX_PROGRESS.md.
No PPSSPP/ISO/profile/saves used under current static-only scope.

Final verification: full sequential host suite PASS; focused Lua, actual SDK,
512 original-handler cases, legacy authoring and runtime/cost variants PASS.
Sample schema/staging PASS. Default make all and extracted source ZIP make all
PASS with no compiler warning/error, byte-identical PRXs:
3dfe62b8c91efa2f7a99a379120227b27d12b63b59eb95c3ea3f0bb166d712e6.
Original EU unchanged; five HERO intact, previous105 backup retained. Final ZIP
includes root Makefile/sources/own plugin, no game images/originals/new GIM.
Source patch baseline final105 ZIP. Native/UI/game proof boundaries unchanged.

---

## rapporto-5g10-107

# TF1Effects 5G10.107 — Mass Spell/Trap return and destruction

Implemented two Lua methods:

```lua
ctx:return_all_spells_traps_to_hand()
ctx:destroy_all_spells_traps()
```

Append-only operations29/30, RESOLVE-only/no arguments or selected target.
Both use unchanged C SDK: one native mask across both players' S/T and Field
zones5..10, excluding only a currently matching physical source. Same-ID copies
and source replacements are not conflated. Monster positions excluded. Empty
non-source set/missing engine stop following operations per existing SDK status.
Not a complete clone of original cards' activation conditions.

REA verifies original wrappers CA5FC->C9D80(ctx,mask,11,0) and
CA0C0->C9D80(ctx,mask,14,2), including delay slots. Original main rows4891
Tempesta Potente and4910 Ritorno Totale delegate through7837C/81EB0. Counterexample:
generic wrappers also accept zero/Monster masks; S/T selection comes from SDK/
caller, not guessed labels. Original callback returns0 despite lower result;
command acceptance does not mean all targets moved. No batch/animation/game
replacement proof is claimed.

The worker's existing read-only snapshot pointer is now set/cleared independently
of FIELD_QUERY, including protected-error and shutdown cleanup. A captured new
method cannot execute from CHECK. No pending-effect global or new scheduling
protocol. Existing opcodes/selection/event scopes and five HERO remain unchanged.

Tests:real Lua/registry + real SDK with controlled native batch; both policies,
G0/G3/both owners, Spell/Monster source, Field slots, same-ID replacement,
empty/engine/arity/phase and action-budget failures. Actual SDK/field/source
capture24 request cases with x86 native endpoints. Original two callbacks/
wrappers32 mask/policy/entry cases, collector andC9D80 controlled.

Contract, evidence IDs and repro:
docs/CODEX_HANDOFF/LUA_MASS_SPELL_TRAP_ACTIONS.md.
Final verification/build hashes:docs/CODEX_HANDOFF/CODEX_PROGRESS.md.

Changed production:include/tf1_lua_native.h,src/tf1_lua_engine.c,
src/tf1_lua_native.c. New Lua/actualSDK/MIPS fixtures, fail-closed mass SDK stubs,
runner, optional demo and handoff ledgers/report. No native hooks, G1 admission
changes, per-card MIPS patches, new game events or continuous player modifiers.
No PPSSPP/ISO/profile/saves interaction under current static-only scope.

Repro:
python3 tests/test_lua_mass_spells_traps.py
python3 tests/test_mass_spells_traps_sdk.py
python3 tests/test_mass_spells_traps_mips.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all

Final verification: full sequential host suite PASS; final Lua+SDK phase/budget
fixture, actual SDK24 requests, original wrappers/callbacks32 cases, legacy SDK,
runtime/cost variants and schema/staging PASS. Root make all and extracted
source ZIP make all PASS, no compiler warning/error, byte-identical PRXs:
33b887f0f191d04f67d1f4cf7818ee93ea08e55df23b28a2f8fe841804dcadf0.
Original EU unchanged; six REA records verified. Five HERO intact, prior106
backup retained. ZIP root Makefile/sources/own plugin only; no originals/images/
new GIM. Patch baseline final106 ZIP. Game/consumer limitations unchanged.

---

## rapporto-5g10-108

# TF1Effects 5G10.108 — Selected standard Special Summon request

Added ctx:special_summon_selected_facedown(), operation31. Own native Hand/GY/
Deck/Banished count1 selector, mandatory Monster and standard native capacity/
player/zone authorization. No ignore-conditions option, arbitrary destination,
proper Fusion/Ritual label or new EVENT. One such request per reply; duplicates
are rejected before dispatch. No shuffle or success-contingent follow-up receipt.

Existing SDK hardened: checked descriptor before/after queries, unchanged
physical identity/card/player/index/controller/owning effect. Pre-call reindex
accepted; a query-mutated selection or disappeared owner is rejected. Other
SDK Summon helpers were not silently migrated. Constructor status remains
request-only under its legacy contract, not successful field placement.

REA verifies full219D8 constructor, original82734 caller0/1/0, alternate21BE4
choice wrapper and native permission prefixes. Counterexamples: E0F04(4957)
nonzero forces face-up, negative slot exits before request construction, shared
backend/caller flags do not prove proper Summon provenance. GY source hint0x20
is documented without exposing event.summon_method. Original288 constructor
cases include controlled imports/next213DC boundary; no movement/game admission
or current Special-observer proof.

Actual built PSP object also checked with REA: base+219D8, t0=0,a3=1,a2=0,
a1=current descriptor, a0=destination in JALR delay slot. Object-relative offsets
are explicitly separated from original PRX offsets in the contract document.

Tests:16 real-Lua G0/G3/player/zone positives plus type/ref/phase/duplicate
negatives; actual SDK17 invocations and120 rejected/mutated cases; original
constructor288 cases, physical key/face/position/GY flags and saved registers.
Final host regressions, legacy SDK, flag variants/build hashes in
 docs/CODEX_HANDOFF/CODEX_PROGRESS.md. Contract/evidence:
docs/CODEX_HANDOFF/LUA_SELECTED_SPECIAL_FACEDOWN.md.

Product:include/tf1_lua_native.h,include/tf1_api.h,src/tf1_lua_engine.c,
src/tf1_lua_native.c,src/tf1_api.c. New Lua/API/MIPS fixtures, fail-closed stub,
runner, optional reserved-ID demo and handoff docs. Five default HERO preserved;
no new GIM, game hooks or per-card MIPS patches. No emulator/ISO/profile/saves.

Repro:
python3 tests/test_lua_selected_special_facedown.py
python3 tests/test_selected_special_facedown_sdk.py
python3 tests/test_selected_special_facedown_mips.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all

Final verification: final full sequential host suite PASS; Lua16 combinations,
actual SDK17 invocations/120 rejects, original288 constructor cases, legacy SDK,
runtime/cost variants and example schema/staging PASS. Root make all and fresh
extracted source ZIP make all PASS, no compiler warning/error, identical PRXs:
50e7c6b12112385374639d16c49a22ef780729da8a3b50d58782032cb2e85fde.
Original EU unchanged; eight REA records verified with correct artifact hashes.
Five HERO intact, prior107 backup retained; ZIP root Makefile/sources/own plugin,
no proprietary resources/images/GIM. Patch baseline final107 ZIP. Current entry
pointer updated in CODEX_START_HERE. No game/observer success proof added.

---

## rapporto-5g10-109

# TF1Effects 5G10.109 — Selected face-up Special Summon request

Added ctx:special_summon_selected(), opcode32, existing own Hand/GY/Deck/Banished
count1 selector. Lua uses standard native permission only.21BE4 receivesface1/
flags0 and requests original position policy2 through219D8; no parallel choice
UI, forced Attack/Defense argument or proper Fusion/Ritual label.

One shared private SDK seam now supplies108 physical/query/owner revalidation
and native gates to both face-up/facedown functions. Existing C advanced ignore
policy is retained and tested, not exposed to Lua. Mixed31/32 duplicates fail
before any request dispatch. Both methods remain request-only; constructor/UI/
placement result is not a success receipt. Candidate pools are type-filtered,
not a new Special-Summon legality/activation-feasibility enumerator.

REA verifies exact native wrapper and zero-flags caller7C180; counterexample
7AB3C passesflags1 in its delay slot, despite an earlier zero belonging to a
different call. Built PSP object also verifies actual EABI output pointers,
base+21BE4 target,face1/flags0 and SDK return independent of constructor result.
Object-relative and original offsets/hashes remain separate.

Tests:real Lua16 positives plus filters/physical/query/arity/phase and mixed
31/32 negatives; actual SDK17 standard +1 legacy C ignore invocation,120
rejected/mutated cases; original wrapper+constructor288 cases.108 compatibility
regressions retained. Full host/legacy/flag/build results and hashes:
docs/CODEX_HANDOFF/CODEX_PROGRESS.md.
Contract/evidence IDs:docs/CODEX_HANDOFF/LUA_SELECTED_SPECIAL_FACEUP.md.

Product:include/tf1_lua_native.h,include/tf1_api.h,src/tf1_lua_engine.c,
src/tf1_lua_native.c,src/tf1_api.c. New Lua/API/MIPS tests, fail-closed stub,
runner, optional demo and handoff docs. Default five HERO preserved; no new GIM,
hooks, event family, per-card native patch or emulator/ISO/profile/saves access.

Repro:
python3 tests/test_lua_selected_special_faceup.py
python3 tests/test_selected_special_faceup_sdk.py
python3 tests/test_selected_special_faceup_mips.py
python3 tests/test_selected_special_facedown_sdk.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all

Additional original caller slices:7C168..7C198 executed for both players with
provided stack/cursor, through wrapper/constructor, and return0 with restored
frame. Extended native test288+2 cases PASS; full entry/admission excluded.

Final verification: full sequential host suite PASS, new Lua/SDK/mixed-policy
cases PASS, extended native288+2 PASS,108 compatibility/legacy SDK/runtime
variants and demo schema/staging PASS. Root make all and fresh source ZIP
make all PASS, no compiler warning/error, byte-identical PRXs:
a2f45a3909cef6c85d5babff7fdce1e1570a8a177f303c5007bbf14f26cea233.
Original EU unchanged; five REA artifacts verified with appropriate hashes.
Five HERO retained, previous108 backup kept. Final ZIP root Makefile/sources/
own plugin only, no proprietary assets/GIM/images; patch baseline final108 ZIP.
Current documentation pointer now109. No new game-success proof claimed.

---

## rapporto-5g10-110

# TF1Effects 5G10.110 — Deck Summon / shuffle native sequences

Added resolve={native="special_summon_deck_and_shuffle"} and facedown alternate
special_summon_deck_facedown_and_shuffle. Strict own Deck/count1/kindmonster,
G0/G3, standard native permissions, no cost/condition/on/observe or extra keys.
No Lua callback replay or arbitrary coroutine. Source player captured before
SDK invocation; per-context pending/completion states prevent duplicate requests.

Shared104 Deck-sequence resolver now supports Set2/faceup3/facedown4. Set stays
80->7F->0; new Summon sequences80->7F(shuffle)->7E->0. The extra completion
call follows an actual original timing pattern:82734/8275C returns120, native
phase120 dispatches82784 shuffle and returns100, next phase100 completes0.
No native global phase write/private scheduler. Request acceptance is not
arrival/queue-drain proof; SDK ignores constructor return, no success receipt.

Native provenance: main4915->82460 and candidate4915->AE25C linked; original
AE25C reads Deck array3A0/count10 and insertszone13. Source-specific Monster/
ATK/attribute/mode1/exclusion filters are compared, not inherited by new standard
mode0 Lua procedure. Native raw routing XOR/suppression flags not labeled as
universal controller/negation rules. No proper Fusion/Ritual/event labels.

Tests:both faces/G0-G3/both controllers, one request/shuffle across repeated
phases, stale markers/reindex, same-ID different-key copied contexts, controller
mutation, SDK/shuffle/phase/descriptor/engine failures.104 legacy sequence kept.
Original32 phase chains and12 Deck enumerator cases execute original code with
controlled imports/command endpoints. Full host suite and runtime variants pass;
final build/results in docs/CODEX_HANDOFF/CODEX_PROGRESS.md.
Contract/evidence IDs:docs/CODEX_HANDOFF/LUA_DECK_SUMMON_AND_SHUFFLE.md.

Product:include/tf1_lua_native.h,src/tf1_lua_engine.c,src/tf1_lua_native.c.
New sequence/native tests, runner, optional reserved-ID demo and handoff docs.
Default five HERO intact, no new GIM/hooks/per-card native patches. No emulator/
ISO/profile/saves interaction; current game/position UI remains unproved.

Repro:
python3 tests/test_lua_special_deck_shuffle.py
python3 tests/test_native_deck_summon_shuffle_phases.py
python3 tests/test_lua_set_shuffle.py
python3 tests/test_5g5_runtime_context.py
bash scripts/codex/run_checks.sh --full
make all


### 5G10.110 final verification (2026-11-17)

PASS: full sequential host runner, focused extended original-MIPS test
(32 construction/phase chains and 12 enumerator cases), both Lua Deck procedures,
legacy Set/shuffle regression and runtime-context build variants.
PASS: default `make all`, no compiler warnings, five HERO staged; extracted
source archive rebuilt with `make all` and its PRX is byte-identical.
PRX SHA-256: `79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Build logs: `build/evidence/5g10_110/make-all.log`,
`make-clean-source.log`; test logs in the same evidence directory.
Eight local REA original-binary records retained; original EU hash unchanged.
No PPSSPP/runtime proof, no ISO or profile interaction. Native endpoint mocks
and instruction execution do not prove game admission, queue drain or arrival.
Release: `build/distributions/TF1Effects_5G10_110_DECK_SUMMON_SHUFFLE.zip`;
patch against packaged109: `build/distributions/TF1Effects_5G10_110.patch`.
Next: extend instant operations/typed sequencing from native evidence while
keeping unknown summon provenance unknown; continuous player/monster policies
and complete event coverage remain incomplete.

---

## rapporto-5g10-111

# TF1Effects 5G10.111 — reverse del consumer shuffle


## 5G10.111 — native Deck shuffle consumer and RNG

CMD54 table->CDE3C->D5568, UI wait, packet seed, DF794 permutation,
DE650 original COP1 descriptor swap and47884/478B8 original RNG now tested.
144 scenarios+2 unknown-stage negatives PASS;36 unmocked-RNG scenarios
(24 reach RNG), opposite player/tail/physical descriptors protected.
No new Lua operation; C/SDK contract unchanged. UI controlled, isolated MIPS
consumer execution is not game/outer-dispatcher proof. Initial24KC COP1 trap
resolved by24KF/CU1 for unchanged original instructions. Details:
[NATIVE_DECK_SHUFFLE_CONSUMER.md](../CODEX_HANDOFF/NATIVE_DECK_SHUFFLE_CONSUMER.md).

Test, byte, campi, prove REA e limiti nel documento collegato.

Full sequential host regression PASS; final focused consumer test PASS:
144 scenarios,2 unknown-stage negatives,40 raw-word swaps,2 replay counterexamples.
`make all` PASS, no warnings; five HERO intact. Product PRX unchanged110:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
No new C/Lua product feature or runtime verification claimed.
Release ZIP contains source/Makefile/tests/docs and own plugin; no originals.

---

## rapporto-5g10-112

# TF1Effects5G10.112 — ciclo della coda nativa


## 5G10.112 — action queue lifecycle and integrated shuffle

REA verified CD700 admission (mode3 suppression/count<256/halfword payload),
CE07C FIFO fetch/compaction/reset, CD8C4 real dispatch and CMD54 consumer.
Five two-command scenarios, global/consumer busy retries, full256 compaction,
bit3 completion handshake, no replay, count/mode/truncation negatives PASS.
Original RNG/swap execute; UI/copy/packet-callback endpoints controlled.
No product changes or game proof. Alternate transport not covered. Details:
[NATIVE_COMMAND_QUEUE_LIFECYCLE.md](../CODEX_HANDOFF/NATIVE_COMMAND_QUEUE_LIFECYCLE.md).

No new product C/Lua feature; new integrated original-MIPS tests and native evidence.

PASS full sequential host runner (exit0), final integrated focused test and
`make all` (no warnings). Five HERO retained, original EU SHA unchanged.
Product PRX SHA-256 remains
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Runtime not executed; packet/copy/UI endpoints controlled.
Source/release archive and patch available in build/distributions/.

---

## rapporto-5g10-113

# TF1Effects5G10.113 — consegna alternativa dei comandi


## 5G10.113 — alternate action mailbox and framing

REA+original-MIPS tests cover CD870->CE07C/CDF90->dispatcher/consumer,
outgoing header7, completion8 and original EF8DC/EFA80/EF910 framing/counter.
10 received+6 outgoing cases, busy/handshake/no replay, local FIFO preservation,
mailbox overwrite/truncation and96 counter cases PASS. Product unchanged;
transport/UI endpoints controlled, no network/game proof. Details:
[NATIVE_ALTERNATE_ACTION_DELIVERY.md](../CODEX_HANDOFF/NATIVE_ALTERNATE_ACTION_DELIVERY.md).

No new product feature. Detailed evidence, offsets, limits and commands in linked document.

PASS full sequential host suite (exit0), final focused delivery/framing test,
and default `make all` (no warnings, five HERO retained). Product PRX unchanged:
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
No emulator/runtime or network proof. No new Lua operation in113.
Archive and patch in build/distributions; no proprietary originals included.

---

## rapporto-5g10-114

# TF1Effects5G10.114 — pescata nativa e identità fisica


## 5G10.114 — native draw movement and physical trigger subject

REA+original MIPS: BEBFC/BE2B8 request,CMD55/D4CBC consumer,DFAD0/DF934
Deck pop,E9E0C Hand append,DE644 word copy.192 consumer combinations,
40 producer cases,prevention/shortfall/property/redirect negatives PASS.
Watapon6092 group2 record and9A8BC/DF088 physical-key resolver:16 cases PASS.
Collector25 is prepared before movement, not arrival receipt; admission controlled.
No generic custom draw trigger/API added; product unchanged. Details:
[NATIVE_DRAW_TRANSFER_AND_SUBJECT.md](../CODEX_HANDOFF/NATIVE_DRAW_TRANSFER_AND_SUBJECT.md).

Detailed offsets, exact arguments, REA evidence and test limitations in linked document.


114 final verification (2026-11-17): full sequential runner PASS(exit0);
192 consumer+40 producer scenarios in full run. Extended16 Watapon resolver
cases PASS in final focused run, after full runner had passed this test.
Default `make all` PASS/no warnings, five HERO preserved. Product unchanged:
PRX SHA256 `79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged;10 REA records complete/exit0/unchanged artifact.
Evidence/test/build logs: `build/evidence/5g10_114/`.
No PSP/PPSSPP/ISO/profile interaction; no generic draw admission or arrival proof.
Archive: `build/distributions/TF1Effects_5G10_114_NATIVE_DRAW.zip`, patch
`TF1Effects_5G10_114.patch` against final113 source archive. CRC/manifest/privacy/
rootMakefile/five HERO checked. Product matches110 verified clean rebuild;
no new114 clean rebuild claimed. Next: collector25 admission/registry and
Watapon native condition/prepare, preserving physical subject vs effect owner.

---

## rapporto-5g10-115

# TF1Effects5G10.115 — ammissione e preparazione della pescata


## 5G10.115 — draw eligibility and native Watapon admission/prepare

Original65AE0->654B0->49520->678B8/6779C tested with real group2 row;
72 cases preserve event25/location16/key/payload and XOR effectiveplayer.
Shared5C4D8 prepare phases, exact0/1/FFFFFFFF returns and A8C30 callback
covered. Notification eligibility25 exhaustively limited to IDs4947/5404.
Lookup/gates/UI controlled; no custom Group1 draw trigger or game proof.
[NATIVE_DRAW_ADMISSION_AND_PREPARE.md](../CODEX_HANDOFF/NATIVE_DRAW_ADMISSION_AND_PREPARE.md).

No new Lua operation; original-code analysis/test coverage only.


115 final verification (2026-11-17): full sequential host runner PASS(exit0),
including expanded8192-ID eligibility test; final focused native test PASS
after strict resource-boundary cases and actual-condition cancellation update.
Default `make all` PASS/no warnings, five HERO preserved. Product C/Lua
unchanged; PRX SHA256
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged. No game/PPSSPP/ISO/profile interaction.
No generic custom Group1 draw admission or native full lookup/insertion proof.
Archive: `build/distributions/TF1Effects_5G10_115_DRAW_ADMISSION.zip`; patch
`TF1Effects_5G10_115.patch` against final114 archive. Manifest/CRC/privacy,
root Makefile and five HERO checked. Same product as110 verified clean build;
no new115 clean rebuild claimed. Next: native registry lookup/insertion for
group2 request, or independent remaining instant primitives/event subjects.

---

## rapporto-5g10-116

# TF1Effects5G10.116 — registro originale e inserimento richieste


## 5G10.116 — real registry lookup and pending draw request insertion

48D74 binary search tested across65536 group/event/ID combinations; native
lookup bounds are last indices (765/455/176/214 actual rows). Group2/event35
routesgroup0.72 original49E40->admission->lookup->condition->49BB0 cases
and2 same-ID queue sequences preserve full24-byte context/key/payload.
No simulated lookup/insertion on this path; native resource/gate/zeroing imports
remain controlled. No new custom Group1 event or game proof.
[NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md](../CODEX_HANDOFF/NATIVE_REGISTRY_LOOKUP_AND_DRAW_QUEUE.md).

Research/tests only; product unchanged. Offsets/evidence/limitations in linked document.


116 final verification (2026-11-17): full sequential host suite PASS(exit0),
including65536 original registry lookups and72 native admission/insertion
cases. Final focused test PASS after removing unrelated helper/allow-ranges.
Default `make all` PASS/no warnings; five HERO preserved. Product unchanged:
PRX SHA256 `79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged;2 new REA records+reused71 insertion evidence.
No PSP/PPSSPP/game/ISO/profile interaction. No custom Group1 draw trigger.
Archive `build/distributions/TF1Effects_5G10_116_REGISTRY_QUEUE.zip`;
patch `TF1Effects_5G10_116.patch` against final115 archive. CRC/manifest/privacy,
rootMakefile/five HERO checked. Product matches110 verified clean rebuild;
no new116 clean rebuild claimed. Next:0/1 serial normalization and queued
entry promotion/resolve association; keep actor/owner separate.

---

## rapporto-5g10-117

# TF1Effects5G10.117 — seriali nativi e identità fisica


## 5G10.117 — native serial0/1 fallback identity

DEDA4 real ID-table search:preferred side first,then other;lowest matching
index per side,no location/liveness proof.1024 direct searches+96 queue
cases and boundary/duplicate cases PASS.49E40/49BB0 can derive twice and
no-match0 may still insert under allowed gates. Rawplayer vs route-XOR
condition separated. No native permissive fallback adopted for custom identity.
[NATIVE_SERIAL_NORMALIZATION.md](../CODEX_HANDOFF/NATIVE_SERIAL_NORMALIZATION.md).

Research/test-only milestone; no new Lua operation. Evidence/limits in linked document.


117 final verification (2026-11-17): full sequential host suite PASS(exit0),
including new serial test. Final focused extension PASS:1024 searches,96
serial0/1 queue cases,14 mask-boundary cases and7 bulk-promotion boundaries,
plus duplicate/empty-table comparisons; full24-byte context equality asserted.
Promotion/last context assertions were added after full runner's serial test;
verified by final focused execution, not claimed as a repeated full suite.
Default `make all` PASS/no warnings; five HERO preserved. Product unchanged:
PRX SHA256 `79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged; new REA normalization record+reused71 queue/
promotion and116 epilogue evidence. Logs: `build/evidence/5g10_117/`.
No PSP/PPSSPP/game/ISO/profile interaction. No new Lua operation/trigger.
Archive `build/distributions/TF1Effects_5G10_117_SERIAL_PROMOTION.zip`;
patch `TF1Effects_5G10_117.patch` against final116 archive. CRC/manifest/privacy,
rootMakefile/five HERO checked. Same product as110 verified clean rebuild;
no new117 clean rebuild claimed. Next: filtered promotion and exact queued
entry-to-resolver association with independent physical subjects.

---

## rapporto-5g10-118

# TF1Effects5G10.118 — dalla coda al resolver fisico


## 5G10.118 — promoted draw entry to physical resolver

Actual49E40/admission/lookup/insertion->4DE54->49744->9A8BC/DF088
verified with two same-ID requests and separate keys/payloads.18 cases include
reorder between resolutions,missing/replaced cards,player routing and gates.
Four filtered4DF78 cases show at most one selected entry/call. Constructor/
queries/copy/filter predicate controlled; full scheduler/game not executed.
[NATIVE_DRAW_QUEUE_TO_RESOLVER.md](../CODEX_HANDOFF/NATIVE_DRAW_QUEUE_TO_RESOLVER.md).

Research/test-only; no new Lua operation. Exact evidence/limitations in linked document.


118 final verification (2026-11-17): full sequential host suite PASS(exit0),
including18 two-copy resolver scenarios and4 filtered-promotion cases. Final
focused run PASS after helper cleanup and filter-call prefix assertion.
Default `make all` PASS/no warnings; five HERO preserved. Product unchanged:
PRX SHA256 `79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged;new local REA dispatch record, prior matched
queue/lookup/Hand/promotion evidence reused. Logs in `build/evidence/5g10_118/`.
No PSP/PPSSPP/game/ISO/profile interaction; no new Lua event/API.
Archive `build/distributions/TF1Effects_5G10_118_QUEUE_RESOLVER.zip`; patch
`TF1Effects_5G10_118.patch` against final117 archive. CRC/manifest/privacy/
rootMakefile/five HERO checked. Product matches110 verified clean rebuild;
no new118 clean rebuild claimed. Next: full outer-frame selection, gate/reentry
and completion of actual native active entry; no generic Group1 draw claim.

---

## rapporto-5g10-119

# TF1Effects5G10.119 — frame nativo della richiesta di pescata


## 5G10.119 — original outer-frame selected stages

Real4BA48 frame prologue selects last activeentry, passes previouspointer;
stages5/6 ownership/phase/Watapon resolution linked to constructed queue.
12 two-entry cases+2 preflight negatives,101 pop/empty102/103 barrier/104
default PASS. Earlier0..4 and7..100 explicitly fixture-skipped;4AC60 outer
selector only statically inspected. No full scheduler or game/custom-event proof.
[NATIVE_DRAW_OUTER_FRAME_STAGES.md](../CODEX_HANDOFF/NATIVE_DRAW_OUTER_FRAME_STAGES.md).

Research/test-only; no new Lua operation. Explicit skipped states detailed in linked document.


119 final verification (2026-11-17): full sequential host suite PASS(exit0),
including12 two-entry selected-stage frame cases+2 negatives. Final focused
run PASS after removing unused filtered-promotion endpoint/allow-range.
Default `make all` PASS/no warnings; five HERO preserved. Product C/header/
assembly sources byte-identical to packaged118 (build .d/.o excluded).
PRX SHA256 `79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged;2 new REA records+matched87/95 evidence.
Logs `build/evidence/5g10_119/`. No PSP/PPSSPP/game/ISO/profile interaction.
Archive `build/distributions/TF1Effects_5G10_119_OUTER_FRAME.zip`; patch
`TF1Effects_5G10_119.patch` against final118 archive. CRC/manifest/privacy/
rootMakefile/five HERO checked. Same product as110 verified clean rebuild;
no new119 clean rebuild claimed. No new Lua event/API or full scheduler proof.
Next: actual4AC60 selector/earlier stage contract and source obligations in
missing7..100. Keep explicit fixture transitions out of product code.

---

## rapporto-5g10-120

# TF1Effects5G10.120 — selettore attivo originale e preparazione

REA locale e istruzioni MIPS originali:16 prove mirate degli stadi0..3 e
16 sequenze naturali a due richieste attraverso0..8. Il cursore avanza nel
codice originale; le richieste scartate vengono rimosse/compattate e quelle
con esito positivo conservano chiave fisica,payload e flag per richiesta.
Le sequenze terminano prima dello stadio11 o all'uscita con tutte scartate.

Correzione documentale115:111CB4 non è dimostrato essere semplicemente
busy. Il chiamante originale interpreta1 positivamente eFFFFFFFF come
esito negativo. I risultati numerici già misurati restano validi; nessuna
modifica ai sorgenti del plugin o nuova API Lua.

Verificati anche blocker e quattro handoff terminali arrangiati dal test.
UI acquisizione,gate/bookkeeping e invio CMD12 sono controllati; nessuna
prova di scheduler completo o di comportamento nel gioco.

Indirizzi,prove REA,contratti,correzioni,comandi riproducibili e limiti:
[Analisi](../CODEX_HANDOFF/NATIVE_DRAW_ACTIVE_SELECTOR.md).
[Registro completo](../CODEX_HANDOFF/CODEX_PROGRESS.md).


120 final verification (2026-11-17): first full sequential suite PASS; final
full suite repeated after natural0..8 extension PASS(exit0),including both
16-case selector subtests and115 regression. Focused tests also PASS.
Default `make all` PASS/no warnings; five HERO preserved. Product C/header/
assembly sources byte-identical to packaged119; PRX SHA256
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged;6 new REA records+119 entry evidence reused.
Logs:`build/evidence/5g10_120/full-checks-final.log`,`native-selector-final.log`,
`watapon-prepare-regression.log`,`make-all.log`. No game/ISO/profile interaction.
Archive `build/distributions/TF1Effects_5G10_120_ACTIVE_SELECTOR.zip`; patch
`TF1Effects_5G10_120.patch` against final119 archive,including115 documentation/
test-comment semantic correction. CRC/manifest/privacy/rootMakefile/five HERO
checked. Same product as110 verified clean rebuild;no new120 clean rebuild.
No new Lua event/API or full scheduler proof. Next:natural11..14 and final
frame handoff,then missing frame/source stages.

---

## rapporto-5g10-121

# TF1Effects5G10.121 — passaggio naturale al frame


## 5G10.121 — natural late-selector handoff to frame0

32 sourceplayer/routebit/turnplayer/outcome combinations follow original
selector0..8/11..15 to frame0 or all-rejected exit. Actual4A524/4A800
entry/earlyreturn; fixed routeword1 and controlled responsequery0. Field scan
turnplayer order separate from opposite/self response query order. Key/payload
preserved. No arranged cursor/terminal/frame phase in natural test.
[NATIVE_DRAW_NATURAL_HANDOFF.md](../CODEX_HANDOFF/NATIVE_DRAW_NATURAL_HANDOFF.md).

Research/test-only; no new Lua operation. Exact evidence and controlled boundaries in linked document.


121 final verification (2026-11-17): full sequential host suite PASS(exit0),
including32 natural-selector handoff cases. Final focused run PASS after
removing unused capture helper;scope/results unchanged. Default `make all`
PASS/no warnings;five HERO preserved. Product sources unchanged120;PRX SHA256
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged;six local REA records+matched120 evidence.
Logs:`build/evidence/5g10_121/full-checks.log`,`native-handoff-final.log`,
`make-all.log`. No PSP/PPSSPP/game/ISO/profile interaction.
Archive `build/distributions/TF1Effects_5G10_121_NATURAL_HANDOFF.zip`;patch
`TF1Effects_5G10_121.patch` against final120 archive. CRC/manifest/privacy/
rootMakefile/five HERO checked. Same product as110 verified clean rebuild;
no new121 clean rebuild or new Lua API/event claimed. Next:actual frame0..4
and7..100 source obligations;positive reactions/other routes remain open.

---

## rapporto-5g10-122

# TF1Effects5G10.122 — ingresso naturale nel primo resolver


## 5G10.122 — natural selector to first frame resolver

64 sourceplayer/routebit/turnplayer/outcome/Hand-order combinations connect
actual selector to actual4BA48 stages0..6,real dispatcher/Hand lookup,reach7
without arranged phases/cursor. Zero-target/source-unmarked path,controlled
66ED0/486FC/65BF0/constructor and other query/UI boundaries remain explicit.
All-negative exit andlast-retained key/payload/previouspointer verified.
[NATIVE_DRAW_NATURAL_FRAME_ENTRY.md](../CODEX_HANDOFF/NATIVE_DRAW_NATURAL_FRAME_ENTRY.md).

Research/test-only;no new Lua operation. Exact controlled boundaries and evidence in linked document.


122 final verification (2026-11-17): full sequential host suite PASS(exit0),
including64 natural frame-entry cases;final focused run PASS. `make all`
ran AFTER full suite and PASS/no warnings,five HERO preserved. Product
C/header/assembly unchanged121;PRX SHA256
`79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538`.
Original EU digest unchanged;two new local REA records+prior matched evidence.
Logs:`build/evidence/5g10_122/full-checks.log`,`native-frame-natural-final.log`,
`make-all.log`. No game/PSP/PPSSPP/ISO/profile interaction.
Archive `build/distributions/TF1Effects_5G10_122_NATURAL_FRAME_ENTRY.zip`;
patch `TF1Effects_5G10_122.patch` against final121 archive. CRC/manifest/
privacy/rootMakefile/five HERO checked. Same product as110 verified clean
rebuild;no new122 clean rebuild claimed. No new Lua event/API or full
helper/frame/game proof. Next:frame7 and intermediate source/target
obligations,then original completion/pop without phase arrangements.

---

## rapporto-5g10-123

# TF1Effects5G10.123 — primo dei tre passi

Stadio7 originale collegato naturalmente al percorso122:64 casi PASS,
transizione diretta7->100,identità/payload/prevpointer preservati.
Gruppo2/zero bersagli/FC108=0 controllato;nessuna nuova API Lua.
Dettagli:[analisi](../CODEX_HANDOFF/NATIVE_DRAW_FRAME_STAGE7.md).
Verifiche complete/build nel registro CODEX_PROGRESS.md.

Step1 checkpoint: focused64 cases PASS;full sequential host suite PASS;
`make all` PASS,five HERO staged. Helper snapshot retained locally under
build/evidence/5g10_123/native_draw_completion_fixture.checkpoint.py.
No product source change or game proof. Proceeding to step2/3.

---

## rapporto-5g10-124

# TF1Effects5G10.124 — secondo dei tre passi

64 casi naturali PASS:attesa100 ripetuta senza duplicare il resolver,poi101
con richiesta e contatori ancora integri.47D40 eseguito realmente nel ramo
locale con snapshot controllati. Nessun pop ancora dichiarato in questo passo.
[Analisi](../CODEX_HANDOFF/NATIVE_DRAW_COMPLETION_BARRIER.md).

Step2 checkpoint:64 focused barrier cases PASS;step123 regression PASS;
full sequential host suite PASS;`make all` PASS,five HERO staged. Helper
snapshot retained under build/evidence/5g10_124/. Proceeding to step3/3.

---
