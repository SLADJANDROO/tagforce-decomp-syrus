# Deferred command staging and external boundary — 5G10.72

Evidence: original EU binary/static, plus algebraic host checks. No MIPS
execution, runtime tracing or PPSSPP. Original SHA256:
6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91.

## Observations

F68AC preserves input pointer/length in s3/s2. It zeroes a256-byte staging area
at stack+20hex (F68E4/8), assigns envelope type6 at+4 and obtains routing data
through F04C8 and imported helpers. One routing branch returns0 at F694C/50;
submission is not unconditional. The meaning of each routing category remains
unresolved: do not rename them players/owners from integer values alone.

At F69C4 it copies input bytes into staging+16, stores their length at+12,
then calls FC858 with pointer staging+4 and length input+12 (F69CC..F69D4).
For the deferred G1 command14, input is14 bytes (2-byte command plus12-byte
serialized arguments), so submitted envelope length is26. This is a copy to
local staging, not yet proof of storage beyond this function. F69D8 returns1
after the import call without testing its return value. Thus even this lower
wrapper's1 is not a durable-storage acknowledgement.

F69F8 reads four imported snapshots via FC868, copying260 bytes per slot into
111E40+260*i. F66C8 chooses a slot; a negative index returns0. Selected snapshot
is copied into111D30, then length at slot+12 bytes is copied from slot+16 to the
caller's output (F6A8C..F6A9C). These are four **readback slots**, not proof that
only four commands can be queued. The send buffer is256 bytes while snapshots
are260 bytes; preserve this distinction. No generic author size limit is
invented, and native arbitrary-length safety is not established.

## Exact external boundary

PSP import descriptor at FC934:
libehsys, version0048, attributes0001, entry length6 words,1246 function imports,
2 variables. NID table FCE1C, function stub base FA218.

| Local stub | Function index | Imported NID | Observed caller role |
|---|---:|---|---|
| FC858 |1224|0CEF10F0|submission of assembled envelope|
| FC868 |1226|82249188|one of four snapshot pointers|

Both on-disk stubs are `03E00008 00000000` (jr ra/nop), filled by loader binding;
these words are not the imported implementations. Do not conclude that native
send/read are no-ops. Their names/semantics beyond caller evidence are unknown.
All22 supplied originals/gmodule PRX export tables were scanned locally; none
exports libehsys. EBOOT is absent in the supplied reference selection according
to BINARY_PROVENANCE.md. No ISO was accessed under current binary-only scope.
The complete provider implementation therefore remains outside this bounded
local investigation. Other event/primitive research can proceed independently.

## Evidence and reproduction

Actual local REA6.9.0, read-only PSPDEV objdump, network disabled in reader:

- F6800..F6B00, `build/evidence/5g10_72/rea-command-storage.json`,
  ev_fd36649f6dc97e86a4da2944cdfda836e287f520e75ce12296c0acfc68e3a6e8.
- FC780..FC900, `rea-command-backend.json`,
  ev_746567285aad98ebd2db3d99f3a2fa48dd2db1ce16bd5c468cd91364c8f17f7b.

Both complete exit0, no truncation, original hash unchanged. Local22-module
export inventory with per-file hashes:local-export-inventory.json in that folder.

```
python3 scripts/codex/audit_deferred_command_storage.py --original originals/gmodule/libduel_eng.prx
python3 tests/test_deferred_command_storage.py
```

Audit validates34 exact instruction words, original mapped import descriptor,
NID indices and stub words. Test rejects wrong/truncated originals and checks
8198 actor/payload halfword roundtrips, including bit31 and identical low halves.
These are algebraic transport tests, not a replacement implementation of the
native queue, nor gameplay proof. No plugin hook or command layout was changed.
