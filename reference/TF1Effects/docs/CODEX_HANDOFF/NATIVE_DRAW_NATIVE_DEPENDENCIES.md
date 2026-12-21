# 5G10.126–129 — four native dependencies in the original draw-frame cycle

Status: local REA disassembly and host execution of original MIPS32 instructions
under Unicorn24KF. No product C/Lua changes, game execution or new Lua API.
The loaded EU binary is gated by SHA256
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Addresses and structure offsets are hexadecimal; card/rule IDs, positions,
classifications and returned statuses are decimal.
No code bytes are patched. This extends125 by replacing four host return-value
substitutions with actual routine bodies. It does not claim all dependencies
are native or that arbitrary effect paths are complete.

## 126: real preflight in the natural cycle

Original `65BF0 ->49808 ->48D74` now runs inside the same64-case outer-pump
matrix as125. All ordinary retained group2/6092 requests complete the cycle.
Caller `4D1A4:0C0196FC` calls65BF0 with delay-slot NOP.
Original49808 requires an actual registry row and nonnull slot0 at row+4;
it does not call that slot or establish the effect condition itself.

Additional64 context cases vary player, classification0/2/3/4, group0/2,
physical key257/258 and context byte4 bit1. Contexts are data fixtures,
not claims that all combinations are produced by game code.
Group0 uses original card6825 at final group0 row104DE4; group2 uses6092.
For classification2/3/4 the ordinary group0 branch compares the full9-bit
key with field identity; group2 bypasses that final comparison. Classification0
accepts after registry checks. Bit1 rejects before lookup/classification.
Separate negatives: synthetic null slot0 in the data row rejects; missing
6092/group0 row rejects before classification. Original row data restored.
Total126:64 cycles +66 boundary cases. FC108 classification is still controlled.

Initial negative-test assumption that6092 could use group0 was disproved by
actual lookup (no row). Corrected test to6825 and retained6092 as explicit
counterexample; no product defect or binary modification was involved.

## 127: real bookkeeping, including writes

Original486FC now runs in addition to native preflight. Caller
`4D198:0C0121BF`, delay `2445FFFF`, passes current context and activecount-1.
Entry checks `10C084 == ((byte2&1) XOR ((byte3>>6)&1))`.
Classification via importedFC0F0 remains controlled.192 full-cycle cases cover
numeric classification0,22,23 independently (64 each). In this group2 fixture,
matching player/route gate and22 sets bit3 at10C380;23 sets bit4; gate mismatch
or0 preserves the sentinel. Original48574 writer executes; no fake write.
Group2 skips group0 counters; no new claim about their increments. Those have
separate91 tests. Tests check the packed result, not only a call-entry hit.

## 128: real state snapshot and its guards

Original47BB0 replaces controlled0 in the cycle. Original47D40 calls it at
`47D90:0C011EEC` (delay8C44C084, current player) and
`47DA4:0C011EEC` (delay38440001, opposite player).
Actual47A90 and47B1C guards also execute. Their query providers remain controlled.
64 complete-cycle cases pass with normal snapshots.24 additional cases cover
both players and the following original precedence ladder:

| Controlled state/query condition | Return |
|---|---:|
|Opposite player base+20 nonzero|2|
|Own base+20 nonzero after opposite test|0|
|All five EA298 queries4023..4027 positive|3|
|E0C90 query5224 and four E0988 queries5271..5274 nonnegative|4|
|DAF9C rule5406 positive, E2354 positive|6|
|Same5406 rule, E2354 zero|0|
|DAF9C rule5788 positive|7|
|Own base+28 nonzero|8|
|Opposite LP zero|1|
|111C64 >=111C68+4 and opposite LP lower than own|9|
|Normal fixture or late equal LP|0|

The5406 branch writes110454=1 even when E2354 yields0. Early base+20
branches call no query provider. These are numeric statuses and observed
conditions, not newly assigned event names. No assumption that status5 exists.
Nonzero snapshots are tested directly, not through all47D40 consumer branches.

## 129: real source-policy body

Native66ED0 now runs with all three previous native dependencies in64 complete
outer-pump cases. Caller `4BC64:0C019BB4`, delay `02A02021`, supplies current
context. Current bounded route fixes importedFC150=1 andFC158=0,FC0F0=0;
this selects671D0 then67234. Group2/position16 skips field-only checks;
E0F04 rule5533 absent yields native0. This is a controlled DB/query route,
not proof that real6092 DB values take it. The original body is now executed;
its external dependencies have not disappeared.

19 separate source-policy cases: two players, positions11/14/16/31, rule6073
absent/present (16); only group2/position14 queries6073 and returns1 when
present. Three additional5533 cases execute original relationship branching:
rule presence with zero controlledDDB88 relationship returns0; relationship1
and E0C90 disallow returns1; relationship1 and E0C90 allow returns0.
DDB88 is explicitly controlled; it is not a newly verified native relationship
implementation. Context bytes remain unchanged. FC158-positive source paths,
field-only checks and actual import providers remain open.

## Shared test and regression contract

`tests/native_draw_completion_fixture.py` retains default DEPENDENCY_LEVEL=0
for historical123–125 tests. New wrappers enable levels1..4 cumulatively.
Strict allowed instruction regions/write ranges remain; visited interior
instructions and side effects prove execution beyond intercepted entry points.
Each cycle matrix varies sourceplayer, routebit, currentplayer, four prepare
outcomes and two Hand orders. Native pending insertion, promotion, selector,
frame, physical Hand lookup, dispatcher, pop, cleanup and outer pump remain
as125. Constructor21BE4 is still captured without mutation. UI/command,
source DB/classification, query, busy-barrier and zero/copy endpoints remain
controlled. Empty target/field/reaction configuration is unchanged.

In total:384 full-cycle cases +109 boundary cases =493 focused scenarios.
All four new wrappers are in sequential `run_checks.sh --full`; historical
wrappers remain and use their unchanged default contract. Product hashes and
five-HERO staging are verified separately. No custom Group1 draw admission,
Fusion/Ritual provenance or generic event coverage inferred.

```bash
python3 tests/test_native_draw_native_preflight_cycle_mips.py
python3 tests/test_native_draw_native_bookkeeping_cycle_mips.py
python3 tests/test_native_draw_native_snapshot_cycle_mips.py
python3 tests/test_native_draw_native_source_cycle_mips.py
bash scripts/codex/run_checks.sh --full
make all
```

## Local REA records

Provider: official installed rea-agents6.9.0 CLI, objdump.command with project
readonly PSP objdump Docker wrapper (network none). The CLI record retains
provider version as unknown; no unsupported Ghidra/decompiler claim. Each
listed result has exit0, complete/untruncated output and unchanged EU digest.
Binary/artifact data stays local and out of the public release package.
FC108 was inspected separately: it is an import stub (`03E00008;00000000`),
not a local implementation. Executing the unlinked stub would not replace the
provider and is deliberately not counted as native classification execution.

- `build/evidence/5g10_126/rea-category.json`: `ev_b3179fe5f1a97470f2ac533a4efc5905ff408a7226af1db118ed164166a9ebf2`.
- `build/evidence/5g10_126/rea-physical-validity.json`: `ev_15c087c282a4b54557b52b111f2f166e7a04215f7e64efc2c9b0e371aa04f9e4`.
- `build/evidence/5g10_126/rea-preflight.json`: `ev_64eb07bf9c66fc4a879750ae62d98149be4977ee4b0b853abd3989c8152d3140`.
- `build/evidence/5g10_127/rea-bookkeeping.json`: `ev_2ee46665b47d0cdd8dbff7d703cbf569062cce9ef237ed1d8b0a95801ba016b6`.
- `build/evidence/5g10_128/rea-snapshot-guards.json`: `ev_9231753b495da4a53ed2c647c29779b1ffcca063470af7229d43213094bd9fa8`.
- `build/evidence/5g10_128/rea-snapshot.json`: `ev_4affc7ee92626ac47a46816f9ea434da1c2494983f9f2ab77d7d8ad40d1f3b5a`.
- `build/evidence/5g10_129/rea-source-tail.json`: `ev_69bc234175fa9dacc9221fb83df0de8472848ef193897e87216b28e75d0dd332`.
- `build/evidence/5g10_129/rea-source.json`: `ev_de1a21306dd47c8f9c3de1105d05e992056da605f7e69a1e4536a8b61693db51`.

Reused original caller records:87/rea-native-frame-entry.json and
87/rea-native-resolver-frame.json;95/rea-frame-pop-side-effects.json.
Prior isolated setup/preflight findings90/91 are linked in
NATIVE_RESOLVER_COMMAND_REPLAY.md and NATIVE_RESOLVER_SETUP_AND_SOURCE_CLEANUP.md.
These four steps integrate those bodies into the draw cycle and add snapshot
and source-policy boundaries; they do not rediscover their earlier isolated tests.

Next useful independent boundary: identify actual imported classification and
rule-query providers, or execute constructor/movement and nonempty frame
branches with equally explicit ownership/evidence. Avoid adding more nominal
frame stages to a cycle already closed. All-event/all-primitive goal remains open.

REA reproduction example (local installed official CLI; no game upload):

```bash
tf1_rea_home="$HOME/.local/share/tf1-rea-tools-6.9.0/node_modules"
TF1_OBJDUMP_START=0x65BF0 TF1_OBJDUMP_STOP=0x65EE4 \
REA_OBJDUMP_COMMAND="$PWD/scripts/codex/psp_objdump_readonly.sh" \
"$tf1_rea_home/node/bin/node" "$tf1_rea_home/rea-agents/scripts/rea.mjs" \
 inspect-with-objdump "$PWD/originals/gmodule/libduel_eng.prx" \
 disassemble --format json
```
Other recorded ranges:FC080..FC1F0,49808..49930,486FC..48900,
47BB0..47D40,47A90..47BB0,66ED0..67100 and67100..67430.


Final cumulative checkpoint126–129: PASS all493 focused scenarios; PASS
sequential full host suite (`build/evidence/5g10_129/full-checks.log`),
including handoff verification, staging, make dry-run, legacy67 Lua/observer
checks and historical native tests. PASS `make all` (`make-all.log`), no
compiler warning/error text; five HERO staged. Build is incremental; product
PRX unchanged79e4caa1082af69b5126a45cb26549773c48f9d3854a7698ead5db65a40a7538.
All186 product C/header/assembly files byte-identical to125 release; original
EU SHA unchanged. Python compile checks PASS. No PPSSPP/ISO/profile touched.
Deliverable: TF1Effects_5G10_129_NATIVE_DEPENDENCIES.zip and cumulative patch
against125 under build/distributions; Makefile root, five HERO, private game
assets excluded. Full-suite validation is cumulative after the four steps;
focused logs are separate per step. No individual clean rebuild claim.
