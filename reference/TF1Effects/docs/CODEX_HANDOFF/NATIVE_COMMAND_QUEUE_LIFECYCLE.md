# 5G10.112 — native action queue lifecycle through shuffle

Binary RE through local REA/readonly PSP objdump, supplemented by original-code
instruction tests under Unicorn MIPS32 24KF/CU1. Not game/Allegrex execution.
EU libduel_eng SHA-256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
Product C/Lua/SDK unchanged. This extends111 from isolated consumer to native
FIFO admission, dequeue/compaction, real dispatch and consumer completion.

## Native call chain

`CD700 -> pending8-byte packets -> CE07C -> CD8C4 -> CDE3C -> D5568
 -> DF794 -> 478B8/47884 + DE650`

The first arrow is data transport, not a direct synchronous call. CD700 returns
after queuing, without executing consumer. Aligned JAL inventory over original
.text finds direct CD8C4 calls atCE004 (CDF90 alternate path) andCE224
(CE07C queue pump). This bounded search says nothing about indirect callers.

## Admission evidence

* CD70C reads mode10C088; mode3 exits atCD7D0 without a pending record.
* Count10D8C8 is unsigned-compared below256 (CD724/728). Full orFFFFFFFF
  counts skip insertion. No boolean result is established on rejected path.
* Pending storage10D0C8+8*count; command/three parameters stored as four
  halfwords atCD740/75C/778/798. High16 bits are truncated.
* F7468 receives pointer to the new packet atCD7B0/delayCD7B4; test controls
  this endpoint and captures its packet, without asserting its hidden purpose.
  CD7C8 increments count. Do not treat an SDK dispatch result as enqueue receipt.
* CD7D8 is an alternate insertion entry without the mode3/F7468 path, not
  exercised or recommended as a bypass by this test.

## Pump stages and native handshake

CE07C first callsF75D0(0); nonzero returns1 before dequeue. With111C7C!=0
and10C9D0 bit2 it delegates to alternateCDF90 (not covered here). Main pump
uses111CF4:0=fetch,1=dispatch active command,2=completion handshake.

Stage0 with count0 returns0. With pending packets, CE124 callsF7650 for8-byte
copy of first packet10D0C8 to active10D0C0, decrements count and copies each
remaining packet one slot left (CE148..184). Test models F7650 as an8-byte
copy; real loop/address calculations execute unchanged, including255 copies
when starting with256 packets. Last unused storage need not be cleared.

CE1A8 sets10C9D0 bit3; CE1B0 sets active flag10D8CC=1. Optional transport
pathEFA80 when111C7C!=0 is excluded from current fixture. CE204/20C reset
consumer phase10D8D0 and auxiliary10D8D4 before111CF4 advances to1.
Then CE224 calls original CD8C4. CD8E0 masks command to12 bits and CD8E4
bounds104. InvalidFFF followsCDF7C, clears10D8CC without a consumer.

When shuffle consumer remains busy,10D8CC stays1 and pump returns1 in stage1.
Once D5568 clears it, CE250 increments pump stage to2. If10C9D0 bit3 is
clear, pump stays2/returns1 without redispatch. If bit3 is set, CE274 resets
111CF4 to0. It returns1 if more queued commands remain, or0 for empty queue
in tested mode0. It does not fetch another command in that same invocation.
Mode3 empty-queue path48178 and alternate transport require separate analysis.

Thus111 consumer-level replay counterexample and112 integrated no-replay are
consistent: active command is dispatched repeatedly while busy; after completion
the pump switches stages, then resets consumer phase for the NEXT queued packet.
Never clear/overwrite native queue or phases from Lua to imitate this lifecycle.

## Automated tests

`python3 tests/test_native_command_queue_lifecycle_mips.py` PASS:

* Five two-command FIFO scenarios, Deck lengths0/1/2/40/80; player0 then1,
  different seeds, same-ID different-key descriptors. Original producer, pump,
  dispatcher, consumer, permutation, RNG and COP1 swaps all execute.
* Global UI busy prevents dequeue; three consumer busy retries preserve both
  Decks and pending second command. Packet order, queue shift, consumer reset,
  final full Deck order and seed checked. Three empty-pump retries do no work.
* Enqueue counts0/255/256/FFFFFFFF; four-halfword truncation and mode3 reject.
* Full256 invalid-command queue compacts exactly255 packets in native loop.
* Cleared bit3 holds finished command atstage2 across three retries; setting
  it allows completion without a second permutation.

External UI F7588/F75D0, copyF7650 and packet-callbackF7468 are controlled.
No UI rendering, networking, game-frame scheduling, concurrent/reentrant
insertion, invalid corrupt oversized dequeue count, G1 resolution/admission or
Special Summon arrival proof. Existing110 continuation is not a new receipt API.
No new Lua operation, event or Fusion/Ritual provenance claimed.

## REA retained evidence

Local JSON under `build/evidence/5g10_112/`; all complete/exit0/unchangedEUhash.
Original bytes remain private, excluded from source/release packages.

| Record | Evidence |
|---|---|
| rea-command-lifecycle.json | `ev_11c0e5ca42b4ca357c4a2222c13795dc5090ff144752603d4bd298a60cbc7fe1` |
| rea-command-pump.json | `ev_d6343e448de1e91fc9d638646f3aca73798b8a89540273e6f7aee52dcb6c2de1` |

Additional bounded `.text` JAL inventory: `dispatch-callers.json` in same folder.
Reproduce: native test above, `bash scripts/codex/run_checks.sh --full`, `make all`.
Native tests need private original PRX (not included in ZIP).
Next: alternate transport and other instant-command consumers; retain exact
queue admission limits when designing richer multi-operation procedures.
