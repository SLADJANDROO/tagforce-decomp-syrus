# Native G1 queue identity and lifetime — 5G10.71

Evidence level: static original EU instructions. No gameplay/runtime observation.
Reference SHA256:6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.
Addresses below are module-relative, not relocated RAM pointers.

## Observed contract

`49E40(actor,code,payload)` calls admission65AE0 at49E8C. Its delay slot
49E90 passes the original payload in a2. On rejection49E94/49E98 return0;
on success49EA8 calls insertion49BB0 with a0=0 in delay49EAC, then49EB0
returns1. The result is a boolean, not a stable queue-entry handle.
Insertion zeroes24 bytes at49CD4/49CD8 (F7644, a1=24), then stores payload
at entry+20 at49DB0. Existing constructor paths can defer work through the
native command queue; the bounded insertion range does not prove a universal
capacity check or a synchronous lifetime for every producer.

Pending base10C9E0, active base10CCE0 (delta300), entry stride18 hex.
Pending count10CE70 and active count10CE60 are separate. Promotion4DE54
resets active count and copies entries using native F7650 with length24
at4DE8C/4DE90. The active count limit16 is tested at4DEA4. Its branch
4DEA8 still executes the count store4DEAC. Pending compaction copies24
bytes at4DF0C/4DF10 and writes the reduced pending count at4DF40.

The capacity-bound branch skips index increment4DEB0. Thus reaching active16
retains the last copied pending index in the subsequent compaction. This is
observed native control flow, not justification for a repair or for assuming
all entries are consumed exactly once. Preserve it until its larger scheduler
contract is understood.

## Counterexample to one universal promotion loop

The separate4DF78 path calls DBB0C on the descriptor at pending entry+0
(4DFAC/4DFB0). The false branch skips that entry and increments its index
in delay4DFB8. A matching entry is copied to the active array at4DFF0,
then later pending entries shift by24 at4E028; pending count decreases
at4E054. This path therefore does not behave like unconditional bulk promotion.
The ordinary scheduler calls4DE54 at4E108 only after checking other work.
The full meaning of DBB0C and all callers of the selective path remain open.

## Consequence for summon-origin work

A queue-address-keyed sidecar would become stale when promotion copies an
entry and when compaction reuses its address for another request.49E40 does
not return a token to fix that association. This evidence rejects that design;
it does not provide an alternative lifetime protocol. No global last_summoned,
queue replacement, new origin tag or native queue patch has been introduced.
The existing per-request actor/owner separation remains required.

## Actual REA records and reproducibility

Local REA6.9.0 + read-only PSPDEV objdump, network disabled in reader:

| Local evidence file under build/evidence/5g10_71 | Range | Evidence ID |
|---|---|---|
| rea-queue-insertion.json |49BB0..49EC0|ev_c38a5e63c4bc9c6aa4186b97bddb9410dfd06fa80690b28dcee1862938aeb287|
| rea-queue-promotion.json |4DE54..4DFD0|ev_ba55878f05f4b997bdb5b833e5b9b9262054af1c83a221b4d1773e01bde64ac0|
| rea-queue-admission.json |65AE0..65F90|ev_25444c6534f9eb3565098c4da2b1c4ce62cd2f61a20952a37edf13b564c22356|
| rea-queue-filtered-promotion.json |4DF78..4E220|ev_3b7c158ef425622327eb2f0453c447b6393e429b0ab9a070253cffc7bd1021fa|

All four records complete exit0, no truncation, unchanged original hash.
`python3 scripts/codex/audit_g1_queue_lifetime.py --original originals/gmodule/libduel_eng.prx`
checks36 exact original words with hash/ELF mapping validation.
`python3 tests/test_g1_queue_lifetime.py` adds malformed/reference rejection.
These are instruction checks, not execution of the original queue or a capacity
fuzzer. Deferred command14 handling and consumer/resolve identity lifetime are
next research dependencies before adding origin transport.

## Deferred command14: serialization and re-entry proven

Further real REA bounded reads establish the missing transport step:

- Under the observed insertion gate (111C7C nonzero and selected10C088 table
  word==2),49C58..49C78 call EFA80(command14, -1, stack+24hex,12).
- Six little-endian halfwords: insertion mode, actor low16, actor high16,
  payload low16, payload high16, native code. Payload is not merely a pointer
  to the caller's stack.
- EFA80 copies the12 bytes to its own command staging stack at EFAD8 with
  F7650, prefixes the command halfword (a1=-1 omits an optional halfword),
  then submits14 total bytes to F68AC at EFAFC. Durable storage inside F68AC
  remains a separate next dependency; this is the observed submission ABI.
- Native command table10A5D0 slot14 at10A620 binds EFEE0. Consumer loads
  mode from10C6D2, actor halves10C6D4/6, payload halves10C6D8/A,
  code10C6DC; reconstructs actor/payload and calls49BB0 at EFF1C with
  payload OR in delay EFF20. It does not call49E40 again at this site.

This proves a deferred re-entry boundary where a hook on49E40 alone cannot
observe queue materialization time, and preserves the exact32-bit payload
through halfword serialization. It does not prove an available extra origin
field or complete scheduler lifetime. No command format has been expanded.

REA files (complete exit0, no truncation, unchanged original hash):
`rea-command-payload-copy.json`,EFA80..EFE00,
`ev_d2a715644d2a3eb427450edadb90e819cadd6e48445666bb195ac41480f75d02`;
`rea-command14-consumer.json`,EFEE0..EFF90,
`ev_9a6cb7d2a13b6c04dc3bdcb70f1a15cfca456634077f0dbeff1c06c5078bbdbc`.
Audit/test now check54 exact instructions plus the original table binding.
The earlier36-word count describes the prior bounded promotion audit.
