# 5G10.114 — native draw producer, consumer and physical subject

Local REA/readonly objdump and original MIPS execution (Unicorn24KF/CU1).
No new C/Lua product operation; existing draw primitive gets deeper evidence.
No PSP/Allegrex/game execution. EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.

## Exact paths and separated namespaces

| Address | Verified behavior |
|---|---|
| BEBFC `0802F8AE`; BEC00 `24060001` | tailjump BE2B8 with delay a2=1 |
| BE2B8..BEBF8 | core/player/request policy, queued commands and trigger preparation |
| BE454 `0C0335C0`, delayBE458 zeroa3 | enqueue CMD55 with a1=(policy>0),a2=1,a3=0 |
| BE4DC `0C02A7A5`, delayBE4E0 a0=25 | native collector A9E94(25,packed physical subject) |
| table10A21C+55hex*4 | CDE4C; `0C03532F`, NOP delay ->D4CBC |
| D4CBC..D4FF8 | asynchronous draw consumer phases0/1/2 |
| D4E14 `0C037991` | DE644 copies top descriptor to scratch10D8D8 |
| D4E1C `0C037EB4`, delay moves player | DFAD0(player) transfers first Deck descriptor |
| DFAD0 ->DF934 ->E9E0C | pop Deck index0, append descriptor to Hand policy |
| DE644/648/64C | COP1 word load, JR, delay-slot word store; no float arithmetic |

CMD55hex, collector25decimal and queued descriptor3250xxxx are distinct
namespaces. No EVENT.DRAW or raw numeric Lua event is introduced. BEC04 is
an adjacent different procedure producing CMD56, not fall-through from BEBFC.
Initial exploratory request range contained both; follow the tail jump.

## Producer and trigger preparation

BEBFC forces effect policy1, overwriting incoming a2. BE2B8 checks native
queries DADC0(player,11,4667/6284/6357), builds flags, compares Deck count
with request and exits0 for signed nonpositive request. Other policy branches
and named-card behavior are not generalized by this update.

For tested111C6C!=0 path, E1220(1-player,6027) nonzero calls
BD210(1-player,6027), returns0 before enqueue. No instruction patch or
parallel custom prevention implemented. Other prevention branch DB044/6277
not executed here. C08C4/C0A10 batch boundaries are controlled endpoints.

Ordinary successful requests enqueue one8-byte packet per requested card:
`[55hex|(player<<15),1,1,0]` as halfwords. Actual CD700 executes and stores
packets, F7468 callback controlled. Request does not execute draw consumer.

Before movement, for each requested Deck index BE4DC calls A9E94 with
code25decimal and packed payload: bits0..8 physical key,bit9 player,bit10
(policy>0); unspecified higher bits are not declared a new public contract.
Same printed IDs retain distinct physical keys. If request exceeds Deck
count, the producer still schedules all requested one-card commands, returns0
and skips these per-card collectors entirely. A passing SDK dispatch result
is neither draw count nor proof of native acceptance. No Deck writes occur
in these producer tests. This ordering is not post-arrival notification.

Native6092 (Watapon) has a direct queued-trigger path BE750..78C when policy
nonzero:49E40(32500000|(player<<31)|6092,physical_key,payload). Ordinary6312
is a negative comparison. Actual main record at file108354, virtual1082F4:
`[6092,9A8BC,0,678B8,5C4D8,A8C30]`, main group2. Record bytes asserted
in loaded ELF rather than treating file offset as virtual address. Admission
49E40 is controlled with returns0/1; no insertion/admission proof. Do not
call this generic Group1 custom support simply because49E40 was invoked.

## Consumer and descriptor movement

Command bit15 selects player;10D0C4 halfword is remaining draw count.
Phase10D8D0=0: zero remaining clears active10D8CC with no movement. Empty
Deck sets player-base+20hex (virtual10E50C+FAC*p) to1 and clears active;
this is a native shortfall flag, not a tested game-loss result. Otherwise phase
advances1 and normally callsF7588(63,player,remaining,...). Special111C6C==7
UI suppression path untested, not silently folded into normal behavior.

Phase1 waits F75D0(63). If Deck became empty, sets same shortfall flag and
finishes. Otherwise copies top full descriptor to10D8D8, DFAD0 pops index0
viaDF934, which decrements count and compacts live Deck words unchanged.
E9E0C appends at player-base+120hex+4*Handcount and increments count under
normal property branch. Deck tail beyond live count is not zeroed.

E9E0C checks printed-ID nonzero,FC160 andFC110. Controlled FC160 nonzero
skips append; controlled FC110==3 callsDF730 with descriptor-derived side.
These branches demonstrate pop is not universally Hand arrival; their full
property semantics/redirect destination are not established here.

D7C70(player,11,Handcount-1) contributes destination visibility bit14.
F7588(24,key,26|player,22|player|(Handindex<<6)|(visibility<<14)) receives
full9-bit physical key and source/destination packed locations. UI endpoint
controlled; no rendering or disclosure proof. Phase becomes2. Next invocation
decrements remaining; positive returnsphase1 for another card,zero clears
active. Thus one direct CMD55 packet can represent multiple cards, although
BEBFC schedules individual count1 packets. End-path110444 bit2/D7FD0 not
covered; no generic game-completion guarantee.

## Watapon resolver: physical identity and limits

Original9A8BC reads controller fromctx+2 and physical key fromctx+4 packed
field, calls originalDF088 to scan live Hand keys, returns0 if missing.
It then gates E2BB0(player) andD8574(player), computes pointer to actual
Hand index and invokes21BE4(player,descriptor,1,6092<<16), returns0.
Two same-ID descriptors at different keys/indices are discriminated by real
lookup. Constructor is controlled; no special-summon arrival or proper Fusion/
Ritual provenance. Callback context is synthetic: full queue construction and
condition/prepare678B8/5C4D8/A8C30 are still unexecuted.

## Tests and reproducibility

`python3 tests/test_native_draw_consumer_mips.py` PASS:
192 consumer combinations (2players x4 Deck lengths0/1/2/5 x6 requests
0/1/2/3/5/6 x2 initial Hand sizes0/2 x2 visibility results), busy retries,
full-word same-ID descriptors/keys1/2/3/258/511, Deck compaction, Hand order,
untouched opposite player and shortfall/zero/unknownphase negatives. Four
property/redirect negatives and2 unknown-stage negatives separately.

40 original producer scenarios, 2 prevention cases,4 native6092 queued-trigger
cases (2players x admission-return0/1), ordinary6312 negative comparisons.
16 resolver/physical lookup scenarios:2players x2 matching indices x4 cases
(allowed/no-zone/no-permission/missing key). Original instructions unpatched;
imports/queries/UI/batch/trigger admission/constructor controlled as above.

Initial key fixture used bit28 as unrelated flag; exact key decoding showed
that bit participates in physical key. Corrected to flagbit30 and keys through
511. Initial registration assert confused file108354 with virtual1082F4;
corrected via actual ELF section mapping. These were test-fixture corrections,
not product regressions. Final focused run PASS.

Use full sequential `bash scripts/codex/run_checks.sh --full`, `make all`.
Native tests require private original, excluded from release ZIP. Existing SDK
draw returnsOK after routing, irrespective of native producer result; no new
receipt API or universal rollback added.

## REA evidence

Complete exit0 records, original digest unchanged; stored locally under
`build/evidence/5g10_114/`. No game bytes sent to remote services.

| Record | Evidence |
|---|---|
|rea-deck-pop.json|`ev_a0201d27a3d7c2360a6e6943cfc44716ea79e2858f0813fd916ad8dbbe6eda0a`|
|rea-descriptor-copy.json|`ev_a0139cd62819516a1d99bbf072b9985b49405b4029259a786068407c4fe80329`|
|rea-draw-consumer.json|`ev_c7958e1bdef65da9e36fc8ea79ed0417eef25ccc5166661889ea18001e05e111`|
|rea-draw-core-tail.json|`ev_c88a27dcd2eab4c0ae09067d4f1cf93d44718d7dea23bfe13af6a29d9f41b1c5`|
|rea-draw-core.json|`ev_7bef81d37034e3cc4a141321cbdfa7baf630c5f8751caf14b80b9f634519cdc8`|
|rea-draw-movement.json|`ev_51cffa10f0648582f226d9e8f8084de39c9ec511f679e847e68db30553293c1d`|
|rea-draw-request.json|`ev_3ef1a7fab70c2a7c19b72b4177376f62f0e467c2f7cfb82e6d27829932cac674`|
|rea-hand-insert.json|`ev_4f90a3d306ef1b68efde92bbd5c20a710260b2e4a4932ef2859257001b411773`|
|rea-hand-key-lookup.json|`ev_81721dc0aa55943f82e3d39d5f32a332d638c18146f98423563eb9117cca1864`|
|rea-watapon-resolver.json|`ev_fbd09caa68ded532b00c80be45ecb31454accdacc812f6106b53f8f2eb1ea3b9`|

Next: audit collector25 registry/admission and native Watapon condition/prepare
before any custom draw trigger, or follow another instant consumer independently.

## 5G10.263 — Evento Lua dopo la pescata effettiva

`EVENT.DRAW` usa il codice di pescata originale `0x19`
(25 decimale) e viene consegnato dopo il trasferimento del
CMD `0x55`. Il sito opzionale `0xD4E1C` chiama
`0xDFAD0`, con delay slot `0x02202021` e lato in a0.
Il wrapper conserva la chiamata originale. Verifica che
la mano abbia una nuova entry e che questa abbia l'ID
e la chiave fisica della carta in cima al Deck letta
prima della chiamata. La condizione Lua può leggere
`event.card` dalle sottoscrizioni dei mostri scoperti
del giocatore che pesca. Le sottoscrizioni avversarie
non ricevono l'identità di una carta appena entrata in
una zona privata. La pubblicazione originale `0xBE4DC`
resta al suo posto prima del trasferimento.

Evidenze REA e log in `build/evidence/5g10_263/`.
Riproduzione con `python3 tests/test_native_draw_consumer_mips.py`,
`python3 tests/test_native_attack_custom_admission_mips.py`
(otto G1 nativi con codice `0x19` e Hand già popolata),
`python3 tests/test_5g10_67_scoped.py --original originals/gmodule/libduel_eng.prx`
e `make all`. I test C/Lua coprono copertura dei due
lati, Deck vuoto, append soppresso e isolamento della
mano avversaria. PPSSPP non eseguito.

## 5G10.264 — Osservatori di entrambi i giocatori

Il producer `0xD4E1C` consegna `EVENT.DRAW` agli
osservatori scoperti di entrambi i lati. Nella condizione,
`event.player` è il lato assoluto del giocatore che
ha pescato (0 o 1). L'osservatore dello stesso lato
riceve `event.card`. Per il lato opposto il payload G1
contiene solo il tag e il bit del lato, senza ID o chiave.
In Lua `event.card` vale nil. `event.card_id` mantiene
il significato precedente, l'ID del titolare dell'effetto.
Il broker e la costruzione dello snapshot verificano il
lato prima di accettare il payload.

La fixture C/Lua verifica due pescate, una per lato,
sei osservatori totali e il payload privato prima della
coda. I casi di Deck vuoto e ingresso soppresso restano
coperti. Otto casi MIPS aggiuntivi invocano `0x49E40`
con payload senza identità e verificano che il callback
controllato e la pending queue conservino esattamente
quel valore. Log e REA in `build/evidence/5g10_264/`.
