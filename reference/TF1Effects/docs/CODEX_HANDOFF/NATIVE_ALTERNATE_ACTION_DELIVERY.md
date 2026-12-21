# 5G10.113 — alternate action delivery and packet framing

Scope: local REA/readonly PSP objdump plus original-code Unicorn MIPS32
24KF/CU1 tests. Product C/Lua unchanged. No PSP/Allegrex/network/game execution.
Original EU SHA256:
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
This closes specific alternate-path gaps recorded112; it is not a general
transport-stack implementation or proof of concurrency safety.

## Received action mailbox

CD870 stores four halfwords at10C9D4..DA, sets10C9D0 bit2, sets delivery
byte10C9DC=0, tailcallsF7468(pointer10C9D4) with delay slotCD8C0.
It neither appends to local FIFO10D0C8 nor increments10D8C8. High parameter
words are truncated. Other status bits are preserved. A second CD870 call
before consumption overwrites the same packet: not a received FIFO.

CE07C tests global UI busyF75D0(0) first. If111C7C!=0 and status bit2 is
set, it delegatesCDF90. The main FIFO stage111CF4 and pending packets are
not consumed by this branch. CDF90 uses byte10C9DC:

* stage0: F7650(10D0C0,10C9D4,8), active10D8CC=1, consumer10D8D0=0;
  advance delivery byte to1, immediately call originalCD8C4 dispatcher.
* stage1: dispatch active packet repeatedly while10D8CC remains set.
  CMD54 follows the original UI wait/permutation/RNG from111.
* once consumer clears10D8CC, delivery byte advances to2; EF8DC(8,0,0,0)
  builds completion packet, clears status bit2. Main FIFO stage remains intact.

Byte remains2; normal CE07C delegation ends because bit2 was cleared. This
is not a reason to directly call CDF90 stage2 repeatedly: that entry resends
completion. New CD870 delivery resets byte0, as the native producer specifies.
No conclusion about nested deliveries while an existing main command is busy
or active-packet restoration. Both paths share10D0C0/10D8CC/10D8D0; do not
create nested custom scheduling based on these tests.

## Outgoing local FIFO path

With111C7C!=0 and no received bit2, CE07C fetches normally, invokes
EFA80(7,-1,10D0C0,8), then clears status bit3. Consumer runs locally.
After completion main stage2 waits for external bit3 to be set; no resend or
second permutation on three waits. Test sets bit3 to model the external
handshake; does not execute its receiver or imply transport acknowledgement.

## Original framing and counter

EF8DC stores a0..a3 as halfwords in32-byte stack frame; calls
EFA80(a0,-1,&stack_arg1,6), so (8,0,0,0) becomes8 bytes `[8,0,0,0]`
(four halfwords). The first halfword stored locally atSP+18hex is not copied
into the6-byte payload twice.

EFA80 uses272-byte frame, writes header atSP+10hex, conditionally appends
a1 when notFFFFFFFF, then payload byte count a3. It rounds payload to
halfwords via(a3+1)>>1, calls EF910(header&FFFF,1), then
F68AC(pointerSP+10hex,halfword_count*2). Thus header7 plus8-byte action
payload becomes10 bytes; completion8 plus6 zero bytes becomes8 bytes.
Only these even lengths and a1=-1 paths exercised; no arbitrary-size safety
claim or Lua access to packet construction. F68AC return is controlledA5A5,
not treated as a receipt. Packet target behavior remains unexecuted.

EF910 recognizes a set of packet headers including7/8 and adjusts status
word10C9D0 bits15..18 modulo16. a1 nonzero increments; zero decrements.
Tests cover7/8 and unsupported1, all16 initial counts and both directions:
96 cases preserving all other status bits. Do not rename this field as a
reliable pending-message count without tracing all increment/decrement callers.

## Tests and corrections

`python3 tests/test_native_alternate_command_delivery_mips.py` PASS:
10 received cases(2players x lengths0/1/2/40/80),6 outgoing cases
(2players x lengths0/2/40), original consumer/RNG/descriptor swaps and
EF8DC/EFA80/EF910 executed. Three consumer-busy retries, global busy,
packet content, local FIFO preservation, main-stage preservation, no replay,
external bit3 waits, mailbox overwrite, parameter truncation and96 counter
cases checked. Initial fixture cleared only the low status byte; a failed
counter assertion exposed stale high bits. Corrected fixture initializes the
whole status word; no product change was needed.

F7650(copy),F7468(packet callback),F7588/F75D0(UI) and F68AC(transport
endpoint) controlled. No transport driver/receiver/network admission, native
frame scheduling/G1, arbitrary reentrancy, new events or summon-method proof.
Native tests require private original PRX, never bundled with source ZIP.

## REA evidence

Reuse112 exact opcode evidence for CD870,CDF90 and CE07C:

| Record | Evidence |
|---|---|
|112/rea-command-lifecycle.json|`ev_11c0e5ca42b4ca357c4a2222c13795dc5090ff144752603d4bd298a60cbc7fe1`|
|112/rea-command-pump.json|`ev_d6343e448de1e91fc9d638646f3aca73798b8a89540273e6f7aee52dcb6c2de1`|
|113/rea-completion-endpoint.json|`ev_6af3bd730a8f65f41e89d14cd3f309a854d14a107eb466d41c99fcbcb516c79b`|
|113/rea-packet-endpoint.json|`ev_4963af2086c1f71c1a5d370a5f6ea32b1f2f0ab821ddd2e0f4c4b9a564bc06a4`|

Local evidence path: `build/evidence/5g10_113/`. New records complete, exit0,
original digest unchanged; provider readonly/network-none. No source bytes
uploaded. Reproduce focused test, `bash scripts/codex/run_checks.sh --full`,
`make all`. Next: return to additional instant-command consumer semantics;
retain rejection/handshake limits before richer Lua sequencing.
