# 5G10.160–179 — post-move Special admission, source arrays and native FIFO

Evidence:local official REA6.9.0/readonly PSP objdump plus original MIPS32
under Unicorn24KF/CU1. Original EU SHA:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Addresses/offsets hex; IDs,count,slots decimal; action codes explicitly hex.
No game/Allegrex/VFPU execution,product C/Lua change,new EVENT or public API.
Binary files remain private; released tests require the user’s local originals.

## Twenty steps

| Step | Original boundary | Focused cases |
|---|---|---:|
|160|E0B38 / field_admission|264|
|161|1F938 / phase9_gate|16|
|162|1FD34..200A8 / special_predicates|48|
|163|68FB8 / native_condition|12|
|164|49E40 /65AE0 /49520 / actual_g1|11|
|165|E9118 /E9078 / gy_delete|24|
|166|E9770 /E96C0 / banish_delete|24|
|167|DFB10 / deck_delete|24|
|168|DF9F4 / extra_delete|24|
|169|E0650 / multi_remove|32|
|170|D90E4 / reference_cleanup|16|
|171|D7BA0 /D7C70 / source_flags|56|
|172|DADC0 /DAAC8 / record_exists|192|
|173|E0620 /D8E90 / clear_record|4|
|174|D8C38 / location_cleanup|48|
|175|DE84C / st_place|48|
|176|DAB78 / filtered_record|144|
|177|CB5D4 / arrival_consumer|32|
|178|CD700 /CE07C / fifo_move|2|
|179|percorso composto / integrated_sources|20|

Total1041. Shared fixture:tests/native_after_move_cases.py; twenty wrappers
are in sequential run_checks.sh --full. The first complete run had1033 cases;
169 then gained eight alias counterexamples. Final verification must include
that updated wrapper. No original instructions/data tables are patched.

## 160–164 — producer, field gate, native condition and real pending G1

160:264 cases run E0B38. It accepts nonzero field halfword+38 while field word+40
bit1 is clear. Unlike other eligibility helpers,it does NOT reject bit5 here.
Both players,all11 field slots,halfwords0/1/2,flags0/2/32/34 are checked.
This is a narrow gate,not physical identity or a generic legal timing check.

161:16 phase9 cases execute original1F324. 1F938 calls controlled66700;
nonzero holds phase9,zero continues. Its implementation is NOT executed and
must not be named simply “busy” from this caller alone. ActualE0B38 and
controlled queue endpoint show request/no-request for active/status combinations;
zero66700 advances10 even when the field gate rejects. No collector resolve.

162:48 cases execute native per-card comparisons and capture49E40 input.
1FD40:0C0382CE callsE0B38;1FD48 rejection skips request. Positive native6550
and unmatched6092 illustrate that movement alone does NOT guarantee a request.
Other bounded comparisons:5879 needs flags20hex;6802 needs matching origin;
6410 needs matching origin and no20hex flag;6734 needs low flag1;
6661 requires origin6668. These are original branches,not a plugin dictionary
and NOT Fusion/Ritual/revival enums. Call at200A0:0C012790 carries physical9-bit
key separately from header/controller/slot/cardID; payload low9 bits also retain
key. Checks cover both players and keys258/511. This step still controls enqueue.

163:12 cases execute original6550 callback68FB8. It asks controlledD8914
(player,opposite),then if nonzero asks controlledB8C28(player,cardID,0).
Final result is true when that second signed result is positive. Callback
body is native; underlying game predicates are NOT established by this test.
No real-game promise that6550 always activates in an empty-field duel.

164:11 cases enable actual49E40->65AE0->654B0/49520->48D74->68FB8->49BB0
pending insertion. Original registry row for6550 at Group1 table is used;
condition leaves remain controlled. Four player/key positives and four
condition negatives check pending counts and stored physical keys. Two LP0
negatives reject before callback. Original655C0 requires cost<LP:initial fixture
LP0/cost0 was rightly rejected; corrected positive fixture to8000LP. This was
not a product defect. One further case inserts two6550 instances with keys258/
511 at different slots; two pending entries remain distinct. Native condition
passing/enqueue is host evidence,not PPSSPP admission/callback/resolve proof.

## 165–169 — native array deletion, counts and a pointer-alias boundary

165:24 cases test E9118 reverse search plus E9078 index deletion on GY array
(count+14,array+710).166:24 cases test E9770/E96C0 on banish(+1C/+A80),including
compaction of parallel halfwords at+DF0.167:24 cases test DeckDFB10(+18/+620);
168:24 cases test ExtraDF9F4(+10/+3A0). Each covers both players,counts0/1/2/5,
every removal index plus missing descriptor. OriginalDE664 full-word equality
andDE644 copies execute. These four paths leave uncounted tail data stale,
unlike Hand tail clearing; callers must obey current count.

169:24 composition cases execute nativeE0650/D761C plus deletion for those
four sources,with actualD90E4 on empty reference state. Eight additional cases
show aliasing for GY/banish:wrapper retains pointer to the source array cell,
deletes/compacts,then passes that same pointer to D90E4. Removing first258 from
[258,511] means cleanup now reads511; removing last511 leaves stale511 there.
Controlled free endpoint captures selection of record keyed511 in both cases.

Evidence sites:E0670 callsD761C;E06E0/E06F8 call GY/banish removal;
E06E8/E0700 callD90E4 AFTER compaction. The test observes which physical key
selects cleanup,not actual record release or gameplay reachability. Do not call
this a confirmed game bug or silently patch original behavior. Future wrappers
must understand descriptor ownership/aliasing before promising stable cleanup
or rollback; no “source pointer remains immutable” assumption is supported.

## 170–176 — reference selection, source state, query and destination contracts

170:16 D90E4 selection cases. Active field4968 in S/T can select tag3 records
matching key. The source-owner common root also selects eligible tag<6 records
from original ID comparisons (test6815) with matching record value+4. Mismatch,
inactive source and tag6 negatives retained. Actual D8AE0 release is controlled;
this proves traversal/selection/call arguments,not allocator/free side effects.

171:56 cases execute D7BA0/D7C70. Field paths return raw halfwords+6/+8,
not generic booleans. Deck visibility path0,GY1;Hand same-current player true,
otherwise controlledEA4DC. Banish uses sidecar codes:80hex false,40hex checks
bit1 of highbyte,other tested0 true. Extra route’sDAF0C remains controlled in
composition. No zone enum or public visibility permission invented.

172:192 tests run DADC0->DAAC8. Wrapper reads head at field+3A,returns boolean
for exact rule match with low tag<6; high tag nibble is ignored. Both players,
positions0/5/11,tags0..7 and high nibble0/F. It differs from176 filter.

173:4 chain lengths0/1/2/5 run E0620->actualD8E90,which preserves next before
calling controlledD8AE0,then calls controlledF7644(ptr,20). Traversal/call order
is native; zeroed memory is the imported primitive’s host model,not native
memset execution. No real free-pool rollback or record deallocation proof.

174:48 cases run D8C38 scanning both players/all12 heads. Tag>=6 reference
whose record halfword0 equals(player|(slot<<8)) selects controlledD8AE0;tag5 or
wrong location does not. This is location-based cleanup,distinct from170’s
physical key comparison. Again free endpoint is controlled.

175:48 cases execute nativeDE84C throughE07F8 for S/T slots5..10. Original
copy,timestamp,generation andD8044 updates are checked for both players,two keys,
face0/1. Field+6 becomes0,+8 gets face;flags include owner difference,bit20 when
face0,bit7 when face1. Imported typeFC0F0=0 excludes the separate5008 branch;
no real card classification/legality claim. Zero20 remains controlled.

176:144 DAB78 cases return first record with tag1/2,zero high nibble,matching
rule and matching value (negative filter accepts any value). This differs from
DAAC8/DAB1C. Tags0..7,high nibble0/1/F,rule mismatch,data7/8/wildcard tested.
No arbitrary index bounds/cycle-detection or public raw-head API proven.

## 177 — original action0x45 consumer updates state before phase9

Original table maps45->CDD4C->CB5D4.32 cases cover player/current-player,
flags0/1/4/5 and field halfword0/1. ActualD8044 clears field word+40 bit1.
Flag mask4 sets field bits00040008hex;native counters use original48508/
48688. Current side increments counter25 for that branch,otherwise21 in tested
low-aux0 path. Flag mask1 also sets descriptor bit14 and current-side per-key
metadata bit7; it calls original486CC with controlled22D68 predicate. Native
consumer clears10D8CC and emits controlledF7588(24hex,0,0,0). No UI rendering.
These flags/counters are observations,not an arbitrary custom duration model.

## 178 — actual FIFO replaces the manual packet handoff

ActualCD700,CE07C,CD8C4,CC428 and source/destination helpers run for two queued
moves per player. Pending storage/compaction,active packet,consumer phases and
completion handshake are native. Descriptor reindex is a controlled state
change after enqueue and before delivery; correct keys reach slots2/3. Global
busy holds both queued packets untouched. Final empty pump retries do not
repeat mutation. Copy8,F7468 callback and UI/busy providers remain controlled.
This integrates known112 FIFO mechanics with the new move consumer;does not
rediscover the previously proven shuffle FIFO. Local mode only,no networking.

## 179 — five source arrays -> native FIFO/consumers -> native G1 pending

Twenty integrations:two players,five sources(Hand,GY,banish,Deck,Extra),keys258/
511. Both source descriptors have printed ID6550. Original constructor and
Special scheduler produce action sequence0x22,0x60,0x2D,0x45. All four are now
queued through actualCD700 and drained through actualCE07C/dispatcher/consumers:
D5D50,CBE20,CC428,CB5D4. No manual delivery/injection of active packets in179.
CBE20 emits controlled UI calls and has its native two-stage completion;
actual graphics are not rendered. Field/source mutations and per-player flags
are native,whereas memory zero/copy imports remain explicitly controlled.

Source array is reversed after0x2D enqueue,before pump delivery. Native locator
finds requested physical key anew;source count2->1,other same-ID copy remains,
destination slot2 holds requested key.0x45 actually runs and clears the field
gate’s bit1. Native phase9 then executes original producer,registry,broker and
6550 callback body,leaving one correct G1 pending request at phase10. No G1
resolver/Lua effect execution or overall action completion is claimed.

Controlled boundaries:DB/classification,66700 gate,D8914/B8C28 condition leaves,
other record/rule predicates,F7468 and UI/busy/zero/copy/transport imports. Thus
this is a provider-selected host instruction path,not an observed legal game
Summon of6550 from every zone. In particular placing6550 in Extra is a data
fixture,NOT Fusion proof or a valid recipe. No Fusion/Ritual method labels.
Other/self/any observers and unmatched cards still face original per-card
admission;6092 is a negative for this producer,not a newly fixed observer.

## Retained REA evidence

Official local rea-agents6.9.0 CLI,readonly/network-none PSPDEV objdump reader.
Every new record:complete,exit0,untruncated,EU digest unchanged. Provider version
unknown in metadata;no decompiler/Ghidra result claimed. FIFO pump112 retained
records are reused unchanged;new CD700,animation and consumer records below.
Exploratory66700 is partial and unexecuted here;its historical filename does not
establish a semantic “busy” function name.

- `build/evidence/5g10_160/rea-field-admission.json`: `ev_c4c699f0126cbdbd9f5c332c8e9fceb74ce340bd0ccd02bdb9d5b0492999e32e`.
- `build/evidence/5g10_161/rea-busy-gate.json`: `ev_8cd53e9d827c85aa063a325b5bb40b743f307d029e6b3f4913c676fc2097b287`.
- `build/evidence/5g10_162/rea-special-phase9.json`: `ev_8fc419a4099142806de2c374db61888e6980b4ab3f4dd61c537cf6ce0af8130f`.
- `build/evidence/5g10_163/rea-self-condition.json`: `ev_206a0139081c3e40a127d0b0514f6e00c485b7f28881914ce72c57ce921fa48d`.
- `build/evidence/5g10_164/rea-g1-admission.json`: `ev_94715548cc85cc78e0535e02c7e9ba9a79fd19606c42e637001d2cb26fb500b6`.
- `build/evidence/5g10_165/rea-gy-delete.json`: `ev_b90907806b87c2b80047284f34e56280fb31f0364638cd84bb6a84f04877d4cd`.
- `build/evidence/5g10_165/rea-gy-remove-index.json`: `ev_234add1ba59e22d2adf0dee8f5d93dd7fea04bcd3ea37c6bc47737889bd0ba96`.
- `build/evidence/5g10_166/rea-banish-delete.json`: `ev_ed7b98a659631ba8c173b4fdd5391ac735ab22e50db3eaeeae65d840fd96a71d`.
- `build/evidence/5g10_166/rea-banish-remove-index.json`: `ev_daad3a45c5d51591d95ab78bc4b4b740493356c9afef09b33ff78f8aa376cca9`.
- `build/evidence/5g10_167/rea-deck-delete.json`: `ev_cb4ded11456a600debbc5ab10d71c981ddd33eb162d5a99d2dc98e489cd3013b`.
- `build/evidence/5g10_167/rea-deck-return.json`: `ev_a3e5b9911abbda114342f288491da5ed173784972ab0db8cb8c7bb17c43669c3`.
- `build/evidence/5g10_168/rea-delete-tails.json`: `ev_927924f0550697d034caad78da86fae9c57d0271458817c7e53f8f1e3abd190f`.
- `build/evidence/5g10_168/rea-extra-delete.json`: `ev_256bb6e9bd7d74d6c80f46451ce87979cf11116872a702f28ff35815a7721311`.
- `build/evidence/5g10_170/rea-grave-links.json`: `ev_38af5eb3e869f689d8a386c7ad97d1a3d60da5a255a357cc3a838240e66f7a81`.
- `build/evidence/5g10_170/rea-links-tail.json`: `ev_fa8fecd26b20f099836b48589c941c6b19c6a42cca178b7d3fa459b9bdc0b7bb`.
- `build/evidence/5g10_171/rea-field-flag-tail.json`: `ev_6920117174e86f1186366915be383ebcfc51fd2962467d94a41c2e8464f07447`.
- `build/evidence/5g10_171/rea-source-flags.json`: `ev_c79fe36b76275d50fd750514557bd05b8653ed9d3d6014303a32783fdc48f3b5`.
- `build/evidence/5g10_172/rea-banish-query.json`: `ev_7fb32f36513b8a2f8225ae24d9b5731800b941c820ed0f9bf4243a96f9d8fa97`.
- `build/evidence/5g10_173/rea-clear-links.json`: `ev_41b79ee880534b9cbc5f03f5c17b45077cea195f0524d3647a4ff28791dfb124`.
- `build/evidence/5g10_173/rea-field-clear.json`: `ev_51c26424c7c445da098a87d90e1cfacb0f7998401e91843780f43d44d8137f78`.
- `build/evidence/5g10_174/rea-field-unlink.json`: `ev_d0f35cfaddff4ca270b72aaa6935e65338c7e794892a43c10b8ea116a01dff0e`.
- `build/evidence/5g10_174/rea-unlink-body.json`: `ev_d0f35cfaddff4ca270b72aaa6935e65338c7e794892a43c10b8ea116a01dff0e`.
- `build/evidence/5g10_175/rea-st-place-end.json`: `ev_39531a9310ed3a5a42b809c6a732d016a075c7a4e791b3a6e608fced2d642b95`.
- `build/evidence/5g10_176/rea-record-predicate.json`: `ev_420152058708d3d770a44e58882b27eb3e1857bba0d4b09c0c4c1d7d0a87ef9e`.
- `build/evidence/5g10_177/rea-arrival45.json`: `ev_c4ec932bd6ed1c96cbf8fac754fc96975f02e29d2bc99b353286d67bc003ed80`.
- `build/evidence/5g10_177/rea-counter-advance.json`: `ev_d65c27375b11211957c3b16b7fac3b300eb7759d37b801ec2bf2e6eee6a30674`.
- `build/evidence/5g10_178/rea-queue-entry.json`: `ev_cdf917a6b6e71ff17a2934654540bdb83f5d5a85c3740f628c6907afee134e87`.
- `build/evidence/5g10_179/rea-animation60.json`: `ev_c3d3faf60d34a1e426d70c014729ac8d106a653a8621c15e9e9141f1be72138a`.

## Reproduce

```bash
python3 tests/test_native_after_field_admission_mips.py
python3 tests/test_native_after_phase9_gate_mips.py
python3 tests/test_native_after_special_predicates_mips.py
python3 tests/test_native_after_native_condition_mips.py
python3 tests/test_native_after_actual_g1_mips.py
python3 tests/test_native_after_gy_delete_mips.py
python3 tests/test_native_after_banish_delete_mips.py
python3 tests/test_native_after_deck_delete_mips.py
python3 tests/test_native_after_extra_delete_mips.py
python3 tests/test_native_after_multi_remove_mips.py
python3 tests/test_native_after_reference_cleanup_mips.py
python3 tests/test_native_after_source_flags_mips.py
python3 tests/test_native_after_record_exists_mips.py
python3 tests/test_native_after_clear_record_mips.py
python3 tests/test_native_after_location_cleanup_mips.py
python3 tests/test_native_after_st_place_mips.py
python3 tests/test_native_after_filtered_record_mips.py
python3 tests/test_native_after_arrival_consumer_mips.py
python3 tests/test_native_after_fifo_move_mips.py
python3 tests/test_native_after_integrated_sources_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

REA example:

```bash
tf1_rea_home="$HOME/.local/share/tf1-rea-tools-6.9.0/node_modules"
TF1_OBJDUMP_START=0x1F938 TF1_OBJDUMP_STOP=0x200D0 \
REA_OBJDUMP_COMMAND="$PWD/scripts/codex/psp_objdump_readonly.sh" \
"$tf1_rea_home/node/bin/node" "$tf1_rea_home/rea-agents/scripts/rea.mjs" \
 inspect-with-objdump "$PWD/originals/gmodule/libduel_eng.prx" \
 disassemble --format json
```

Next meaningful work:replace controlled game-condition/free/refresh helpers,
continue pending G1 to original condition/prepare/resolve with owner and actor
separate,and evaluate observer checkpoint independent of native card ID. Keep
alias cleanup and array tail semantics explicit. All-event/all-primitive and
continuous lifecycle remain incomplete. No original binary redistribution.

Verifica finale160–179: `bash scripts/codex/run_checks.sh --full` PASS
sequenziale, inclusi tutti i20 wrapper aggiornati (1041 casi mirati);
`make all` reale PSPDEV/Docker PASS con staging dei cinque HERO.
Log cumulativi: `build/evidence/5g10_179/full-checks-final.log` e
`build/evidence/5g10_179/make-all-final.log`. Questi sono controlli finali
dell’intero batch, non venti ricostruzioni pulite indipendenti.
Integrità:28 osservazioni REA locali con digest EU coerente,186 file del prodotto
invariati rispetto a159,PRX invariato. Nessun test PPSSPP eseguito,come richiesto.
