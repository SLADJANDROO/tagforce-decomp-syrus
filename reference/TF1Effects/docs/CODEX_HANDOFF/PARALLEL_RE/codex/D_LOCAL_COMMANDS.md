# Lotto D · Consumer locali 0B, 1B e 1F

Milestone 5G10.815. Coordinate virtuali della sezione .text del PRX EU,
SHA-256 `6867fb17d48479a429cb71b660daa7ebb8e4be90e0a63c2f4c619ceaa54bcf91`.
REA 6.9.0, adapter objdump.command con PSPDEV in sola lettura
e rete disabilitata. Evidenze locali in `build/evidence/5g10_815/`.

| Sito | Transizione verificata | Contrasto e limite |
|---|---|---|
| `0xCD9AC → 0xD64FC` | `0xD6530` (`ac431c68`) copia `0x111C64` in `0x111C68` quando stadio e secondo halfword sono zero. Poi `0xD653C → 0xF7588` pubblica UI 0x3D. | Argomenti 1 e 0xFFFF presentano UI senza cattura. Attesa e rilascio sono provati nel replay esistente con la UI controllata. La cattura prepara il confronto LP e non pubblica un esito. Producer ancora aperto. |
| `0xCDAAC → 0xCEAFC` | Lato dal bit 15, slot dal secondo halfword. Terzo halfword zero raggiunge `0xCEC44` (`aca30000`) e azzera il solo bit 22 della word a `0x10E52C + lato*0xFAC + slot*20`. Terzo halfword nonzero chiama il setter comune `0xCEB58 → 0xE7400` con slot già caricato e lato assegnato nel delay slot. | Replay con slot 0 e 4 su entrambi i lati, tag 0/1/2, conservazione del bit 19 e dello slot adiacente. Lookup ID controllato. Gli ID 4006/4007/4088 hanno branch aggiuntivi di lookup e inserimento record. Il quarto halfword può chiamare `0xD95C8`. Equivalenza con ATTACK_NEGATED (CMD 0x20), provenienza e payload fisico ancora aperti. Il numero 0x1B del comando locale è distinto dal raw code dell'evento di movimento. |
| `0xCDAEC → 0xCEE44` | `0x42BCC` inoltra (0,0) a `0x41910`. Il ramo `0x41A84 → 0xEB5A8` prepara dati per due record di lavoro indicizzati per lato, base `0x10C5CC`, stride 56. Prime scritture da `0x41AC8`. Il callee raggiunge anche modifiche successive ai record. Dopo il ritorno il consumer assegna stadio 9. | Il replay esistente controlla callee e argomenti, stadio 9 contro CMD 0x16/0x17 e assenza della chiamata a 0x42DFC. Sostituisce 0x41910 e quindi non convalida i modificatori o la corrispondenza con BATTLE_PARTICIPANT_BUFFERED. La traccia statica del callee esclude l'ipotesi che faccia soltanto avanzare lo stadio. |

REA `ev_65e3d80b70f6ee3c9a1d515b299503c008dc8efb7c185aff0c6cd04216d33afc`
(CMD 0B), `ev_a114404a556604946ba7c90b1ff9d080197723179089f5674744240a0ff36fd8`
e `ev_09aa1db6d5bf85b6f7eb195c00a8d769c0d88b0ee7e246bce030631b59614782`
(CMD 1B), `ev_9b12630900ded36a4bae99940fe9eb4a0fd90caa7328c0bc6b8d0b8536beb269`
e `ev_12fba0c821f8bece09c437d6eae2671f654e99052b14eafeca0b18873f26363a`
(helper CMD 1F). I range REA sono riproducibili via
`scripts/codex/psp_objdump_readonly.sh` come indicato nel
[manuale locale](../../REA_MCP_2026_11_15.md).

Replay riproducibili dalla radice con
`python3 tests/test_native_duel_result_commands_mips.py`,
`python3 tests/test_native_attack_negation_producer_mips.py` e
`python3 tests/test_native_battle_damage_completion_mips.py`.
PPSSPP non eseguito.

Stato della matrice per il lotto (3 siti): 0 completi, 0 parziali,
0 mancanti, 3 sconosciuti, 0 esclusi. Le tre righe ora distinguono
ciascun commit. Nessun nuovo evento Lua accertato. I prossimi discriminanti
sono i caller del producer per 0B/1B e un replay in cui 1F esegue almeno
la costruzione dei record originali con identità fisiche distinte.

## 5G10.816 · Replay del prefisso del CMD 1F

Il nuovo replay entra da `0xCD8C4` e attraversa il consumer originale,
`0x41910`, `0xEB5A8` e il getter ID `0xDF3F0`. La prova si arresta a
`0x41B74`, prima delle regole successive e prima dello stadio 9. Gli
slot 5 e 6 esercitano il ramo nativo senza calcolo delle statistiche dei
mostri. I record da `0x10C5CC` sono indicizzati per lato assoluto, con
stride 56. Il seriale fisico a offset 12 deriva dai bit 22–29 e 13
del descrittore. L'ID effettivo è a offset 16.

Sedici casi incrociano i due ordini dei partecipanti, il lato del
pacchetto, il flag a `0x10C5A8` e lo slot presente o vuoto. Due copie
dello stesso ID conservano i seriali 258 e 259. Se il flag è attivo,
`0x41B68` azzera l'ID del partecipante opposto al primo e preserva
lato, slot e seriale. Il ramo non implica un'uscita dal terreno.
Il resto del calcolo, il commit finale e l'equivalenza con i trigger
Lua rimangono aperti.

REA `ev_773fc9b09128ea56573051d90a25c622adca352c4eb3a46ad0c344241c305bd4`
per il ramo `0xEB61C–0xEB634`, insieme alle evidenze del costruttore
riportate sopra. Riproduzione con
`python3 tests/test_native_battle_record_prefix_mips.py`.
