# 5G10.111 — original Deck shuffle consumer and RNG

Scope: binary RE through local REA/readonly PSP objdump, original-instruction
execution under Unicorn MIPS32 24KF. This is not PSP/Allegrex or game execution.
Original EU SHA-256 remains
`6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
No product C/Lua changes in this milestone: strengthens the native basis for
existing shuffle operations and110 procedures.

## Verified chain and fields

* Virtual table `0x10A21C + 0x54*4` contains `0xCDE3C`. Instruction
  `0x0C03555A` at CDE3C JALs D5568; CDE40 is NOP delay slot.
* D557C reads command halfword10D0C0; bit15 selects player. D5584/D5594
  read low/high seed halves10D0C2/10D0C4. Other packet data is unused here.
* Stage word10D8D0==0: own Deck count10E4FC+player*FAC <2 clears
  10D8CC without seed change, UI or swaps. Otherwise F7588(19,player,0,0),
  increment10D8D0 to1; no seed/permutation yet.
* Stage1: F75D0(19) busy/nonzero returns without mutation. Zero reinstalls
  packet seed at111C58, calls DF794(player), issues F7588(20,player,13,0),
  clears10D8CC. This function leaves stage10D8D0 at1: do not invent an
  idempotence guarantee or call it repeatedly without the outer dispatcher.
* Unknown stage2 is inert. No inferred user-visible meaning for UI19/20
  beyond exact call arguments and busy branch.
* DF794 masks player to1, reads count+10 relative player base10E4EC+FAC*p;
  visits i=count-1 down to0, including bound1. Calls478B8(i+1) for j and
  DE650(base+3A0+4*i,base+3A0+4*j). All four descriptor bytes exchanged.
* DE650 uses LWC1/SWC1, including final store in JR delay slot; it is a
  word swap, no floating point arithmetic.24KC lacks the FPU required by
  these original instructions; initial test trapped.24KF with CU1 enabled
  executes them unchanged. No patched instructions/emulated swap endpoint.
* 47884 updates seed=(seed*0x343FD+0x269EC3) mod2^32 and returns
  bits16..30.478B8 returns (bound*value)>>15 using low32-bit product.
  Tested bounds<=80; do not generalize overflow/untrusted count behavior.

## Tests and boundaries

`python3 tests/test_native_shuffle_consumer_mips.py`:144 scenarios
(2 players x6 Deck lengths0/1/2/3/40/80 x3 seeds x4 RNG policies), plus2
unknown-stage negatives. Each non-short case includes idle request, busy UI
retry and ready completion. Three RNG policies return first/last/middle valid
indices; fourth executes original47884/478B8.36 unmocked-RNG scenarios,
24 actually reach RNG (12 are short-Deck negatives).

Checks exact output order/seed, untouched opposite player's80 descriptors,
unchanged Deck count, unchanged tail outside live count, same-ID physical keys,
restored S0/S1/SP, and restricted write regions.40 additional direct original
COP1 swap cases preserve arbitrary words (including NaN-shaped bits) and aliasing.
Two additional ready-stage replay counterexamples execute the permutation again,
confirming absence of consumer-level idempotence. UI endpoints remain mocks.
No claim of random uniformity, outer dispatcher lifecycle, enqueue consumption
in a game, uninterrupted queue drain or Special Summon arrival.110 constructor
request success still is not an arrival receipt. The old queue boundary remains
a limit; we now execute the command consumer/permutation itself in isolation.

## Retained REA records

JSON files stay local in `build/evidence/5g10_111/`; no original game bytes
are included in release archives. Each record returned complete/exit0 and
unchanged EU digest. First dispatch-window record was an adjacent exploratory
window; exact CMD54 mapping uses the dedicated record and table/opcode asserts.

| Record | Evidence |
|---|---|
| rea-bounded-rng-wrapper.json | `ev_c5d9a9028923214627cf4495a91580d207fe11fcce0bde96ce58f89649de7895` |
| rea-command-dispatch.json | `ev_6350f15df85ef669af03547e1c06d02458173faf8b3804a9597696ceb99a95c7` |
| rea-command54-dispatch.json | `ev_496a8bd775e8e3152a2dda90c249f15cd1000f48d4f44946ff48289501c8ff52` |
| rea-deck-permutation.json | `ev_2c9b22f452363a740bc7a199006867ec529f42193f227668ebfe451b6470d04f` |
| rea-descriptor-swap.json | `ev_bfd486f4c6e35bdb792b67fee6377b38e4f3a635c7627779b4d4ade096234b8e` |
| rea-rng-state.json | `ev_89ac9ea379f57cedd1c7052d8216be1f7dbadad32ca0d6d3aa382bba86f06127` |
| rea-shuffle-handler.json | `ev_fe8cdefad55dd33ce1329233faeb5eca4de7290dbcde797e7314ba3e3eaa7d6d` |

## Reproduce

```bash
python3 tests/test_native_shuffle_consumer_mips.py
python3 tests/test_native_deck_summon_shuffle_phases.py
bash scripts/codex/run_checks.sh --full
make all
```
Full native tests require the private original PRX, excluded from archives.
Next: follow outer command lifecycle and instant-operation consumers, then
implement only newly established contracts; no new event or summon-method tag.

## 5G10.288 — Rimescolamento completato per Lua

`EVENT.DECK_SHUFFLED` usa il codice `0x24`. REA
mostra la pubblicazione di questo codice a `0x8AAB8`
dopo la richiesta `0xC05F8`. Il plugin si aggancia
alla JAL `0xCDE3C → 0xD5568` del CMD `0x54`.
La fase 1 entra con comando attivo. Al ritorno,
la sua cancellazione segnala il completamento del
ramo che invoca il rimescolamento; il ramo busy lo
lascia attivo. I Deck con meno di due carte escono
in fase 0. Una permutazione identica può comunque
essere un rimescolamento completato.

La condizione Lua riceve `event.player` e
`event.card == nil`. Le maschere delle
sottoscrizioni e degli errori passano a 64 bit,
anche per i bundle. Il test bundle verifica che
un errore nella callback `0x24` venga isolato.
La coda e il contesto G1 usano già sei bit.
REA e log in `build/evidence/5g10_288/`.
