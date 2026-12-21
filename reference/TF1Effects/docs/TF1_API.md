# TF1 Effects C API

Include:

```c
#include "tf1_api.h"
```

The author-facing layer uses gameplay concepts. Raw MIPS addresses, private
movement flags and the native `slot0..slot4` record are backend details.

## Naming contract

| Prefix | Meaning | Side effects |
|---|---|---|
| `get_*` | reads effect/duel/card state | none |
| `condition_*` | reusable predicate or legality question | none |
| `candidates_*` | emits native selectable candidates from a card-owned enumerator | candidate-list mutation |
| `cost_*` | pays an activation cost | yes |
| `select_*` | runs native UI/CPU selection and persists operands | yes |
| `effect_*` | changes duel state during resolution | yes |

`Tf1Status` distinguishes invalid arguments, unavailable engine state and a
selected card that has become stale/illegal.

## Context and players

```c
int      condition_is_valid_player(int player);
int      get_opponent(int player);
int      get_effect_controller(const Tf1EffectContext *context);
int      get_effect_opponent(const Tf1EffectContext *context);
uint16_t get_effect_card_id(const Tf1EffectContext *context);
int      get_effect_event_code(const Tf1EffectContext *context);
int      get_source_runtime_serial(const Tf1EffectContext *context);
unsigned get_selected_card_count(const Tf1EffectContext *context);
int      get_lifepoints(int player);
int      get_effect_controller_lifepoints(const Tf1EffectContext *context);
uint16_t get_field_card_id(int player, int position);
```

Never retain a raw `Tf1EffectContext *` after a callback returns. Persisted
CardRefs/physical identities are the stable bridge between selection and
resolution.

## CARD_Prop queries

```c
int get_card_base_type(uint16_t card_id);
int get_card_base_attribute(uint16_t card_id);
int get_card_base_level(uint16_t card_id);
int get_card_icon(uint16_t card_id);
int get_card_kind(uint16_t card_id);
int get_card_base_atk(uint16_t card_id);
int get_card_base_def(uint16_t card_id);
int condition_card_is_monster(uint16_t card_id);
```

ATK/DEF use the sentinel-preserving native getters and convert unknown `?`
(`0xFFFF`) to `-1`. Numeric predicates should therefore reject negative values
before comparing a maximum/minimum. This prevents unknown ATK/DEF from being
silently treated as zero.

## Field candidate conditions

```c
int condition_is_targetable_monster(ctx, player, position);
int condition_is_destroyable_monster(ctx, player, position);
int condition_is_opponent(ctx, player);
int condition_is_opponent_targetable_monster(ctx, player, position);
int condition_is_opponent_destroyable_monster(ctx, player, position);
int condition_target_still_accepted(ctx, target);
```

`condition_is_destroyable_monster` composes occupied Monster Zone, source
applicability, target eligibility and destruction legality. `targetable` is
intentionally weaker because non-destruction moves must not inherit destruction
semantics.

## Costs

```c
int condition_can_discard(context, count);
int condition_discard_cost_is_feasible(context, count);
int cost_discard(context, count);

int condition_can_pay_lifepoints(context, amount);
int condition_lifepoint_cost_is_feasible(context, amount);
int cost_pay_lifepoints(context, amount);

int condition_can_release(context, count);
int condition_release_cost_is_feasible(context, count);
int cost_release(context, count);
```

The `*_cost_is_feasible` wrappers understand TF1's activation-proxy query and
belong in `Tf1Effect.check_feasibility`. LP payment follows TF1's strict rule:
current LP must be greater than the amount paid.

## Field selection and persistence

```c
int       select_target(current, previous);
Tf1Status get_selected_target(context, index, &target);
Tf1Status get_revalidated_target(context, index, &target);
```

`get_revalidated_target` recovers the persisted physical field target and then
re-runs the current effect's `accept_candidate` callback against live state.

## Off-field zones

```c
typedef enum Tf1OffFieldZone {
    TF1_ZONE_HAND        = 0x0B,
    TF1_ZONE_FUSION_DECK = 0x0C,
    TF1_ZONE_DECK        = 0x0D,
    TF1_ZONE_GRAVEYARD   = 0x0E,
    TF1_ZONE_BANISHED    = 0x0F
} Tf1OffFieldZone;
```

A card may now own its candidate enumerator instead of borrowing the carrier's
vanilla Card-ID callback:

```c
static void enumerate(
    int requesting_player,
    uint32_t effect_card_id,
    uint32_t parameter
)
{
    (void)effect_card_id;
    (void)parameter;
    candidates_add_from_zone(
        requesting_player,
        TF1_ZONE_DECK,
        condition_card_is_monster
    );
}

TF1_DEFINE_VANILLA_OVERRIDE_WITH_CANDIDATES(
    4344, "Deck search", effects, enumerate
);
```

Public helpers:

```c
unsigned candidates_add_from_zone(
    int source_player,
    Tf1OffFieldZone zone,
    Tf1CardPredicate predicate
);

int condition_off_field_selection_is_feasible(
    Tf1EffectContext *context,
    int query_argument
);
int condition_has_off_field_candidates(context, minimum_count);
int select_off_field_cards(current, previous);
uint32_t get_selected_card_identity(context, index);
Tf1Status get_selected_off_field_card(context, index, &card);
Tf1Status get_selected_off_field_card_in_zone(
    context, index, expected_zone, &card
);
```

The plugin does not relocate TF1's native CandidateEnumeratorRegistry and does not keep any candidate/list hook installed. Custom feasibility is computed directly from the card-owned C enumerator. During a custom `select_off_field_cards()` call only, `A45F8` call sites `A466C/A46CC` are redirected; inside the A46CC branch only, `470F0(mode=6)` call sites `47158/5A34` are redirected. Each scope restores the original `jal` words before returning. Vanilla/UI paths therefore always use `B8B58`, the original 364-row table, and pristine generic list code.

Selection still uses native `A45F8`; persistence uses the engine's physical
identity, and `get_selected_off_field_card*` re-resolves that identity through
`DEA14`. Code must not keep the original list index as a permanent reference.

## Selected off-field movement

```c
Tf1Status effect_move_selected_to_hand(
    context,
    operand_index,
    expected_source_zone
);
```

The current safe profiles are:

- Deck -> Hand through `C4248`;
- Graveyard -> Hand through `C3C08`;
- Banished -> Hand through `C3E40`.

The selected physical identity is re-resolved before movement. Hand/Fusion
Deck -> Hand and arbitrary raw destination/reason combinations are not exposed
as fake generic operations.

## Special Summon

```c
typedef enum Tf1SpecialSummonAuthorization {
    TF1_SPECIAL_SUMMON_STANDARD_EFFECT = 0,
    TF1_SPECIAL_SUMMON_IGNORE_SUMMONING_CONDITIONS = 1
} Tf1SpecialSummonAuthorization;

int condition_can_special_summon_to_player(int player);

unsigned candidates_add_special_summon_from_zone(
    int destination_player,
    int source_player,
    Tf1OffFieldZone zone,
    Tf1CardPredicate predicate,
    Tf1SpecialSummonAuthorization authorization
);

Tf1Status effect_special_summon_selected(
    context,
    operand_index,
    expected_source_zone,
    authorization
);
```

These are **semantic authorization profiles**, not a public integer passed to a
raw engine flag:

- `STANDARD_EFFECT` keeps global capacity/permission gates and ordinary native
  card/zone summon authorization (`D85B8` for Hand/Deck, `E9A88` for GY,
  `E9C9C` for Banished);
- `IGNORE_SUMMONING_CONDITIONS` keeps global capacity/permission gates but
  deliberately omits ordinary card-specific/procedure authorization.

Resolution rechecks current location, global gates and the selected profile,
then uses native `21BE4`. That wrapper retains TF1's ordinary position policy.
Explicit position/provenance/history controls are a later API and must not be
modelled by exposing guessed raw `219D8` flags.

Fusion Deck Special Summon is not yet a published profile.

## One-shot field operations

```c
Tf1Status effect_draw(context, count);
Tf1Status effect_draw_for_player(player, count);
Tf1Status effect_gain_lifepoints(context, amount);
Tf1Status effect_gain_lifepoints_for_player(player, amount);
Tf1Status effect_destroy(context, target);
Tf1Status effect_banish(context, target);
Tf1Status effect_return_to_hand(context, target);
Tf1Status effect_return_to_deck_top(context, target);
Tf1Status effect_return_to_deck_bottom(context, target);
Tf1Status effect_send_to_graveyard(context, target);
```

Destruction, sending to GY, banishing and returning are intentionally distinct
semantic operations.

## Example: constrained Deck Special Summon

```c
static int candidate(uint16_t card_id)
{
    int atk = get_card_base_atk(card_id);
    return condition_card_is_monster(card_id)
        && atk >= 0
        && atk <= 1700
        && get_card_base_level(card_id) <= 4;
}

static void enumerate(int player, uint32_t card_id, uint32_t parameter)
{
    (void)card_id;
    (void)parameter;
    candidates_add_special_summon_from_zone(
        player, player, TF1_ZONE_DECK, candidate,
        TF1_SPECIAL_SUMMON_STANDARD_EFFECT
    );
}
```

## Intentionally not public yet

- raw movement reason/destination flags;
- raw `219D8` arguments;
- explicit Special Summon position/provenance/history manipulation;
- stable generic Fusion Deck movement/summoning profiles;
- continuous/passive RuntimeEffectRecord authoring;
- secondary autonomous/CPU policy tables.

The rule is deliberate: a public function is added only when its gameplay
contract is understood well enough that card code does not need native magic
numbers.


## Off-field feasibility return contract

For a card-owned enumerator, `condition_off_field_selection_is_feasible()` performs candidate validation directly in C. On success it returns `2`, not `1`: in the native slot2 contract this marks candidate validation as already handled and prevents the activation path from immediately re-validating the custom carrier through the vanilla CandidateEnumeratorRegistry. Zero still means unavailable. Vanilla cards retain the native feasibility wrapper.

## Uscita da una zona fuori campo

I seguenti eventi si possono combinare nello stesso `on = { ... }`.
`event.player` identifica il lato della zona sorgente e
`event.source_zone` contiene il codice della zona.

| Simbolo Lua | `event.source_zone` | `event.card` |
|---|---:|---|
| `EVENT.HAND_DEPARTURE` | 11 | `nil` |
| `EVENT.FUSION_DECK_DEPARTURE` | 12 | `nil` |
| `EVENT.DECK_DEPARTURE` | 13 | `nil` |
| `EVENT.GRAVEYARD_DEPARTURE` | 14 | Riferimento alla carta rimossa |
| `EVENT.BANISHED_DEPARTURE` | 15 | Riferimento solo se `event.face_up == true` |

L'evento osserva la rimozione effettiva. Un eventuale arrivo
si osserva con il trigger della zona di destinazione. Il
riordino del Deck segue `EVENT.DECK_REORDERED`.
[Confini nativi e verifiche](CODEX_HANDOFF/NATIVE_EVENT_REQUEST_AUDIT.md#5g10607--contratto-lua-delle-zone-sorgente)

`EVENT.FIELD_DEPARTURE_COMMITTED` osserva lo svuotamento
di uno slot del terreno nel trasferimento nativo.
`event.player` identifica il lato sorgente.
`event.card` è disponibile quando `event.face_up` è true.
`EVENT.FIELD_DEPARTURE` osserva la notifica anteriore e
può esporre la destinazione richiesta.

Per il commit sul terreno, `event.source_field_zone` vale
`"monster"` o `"spell_trap"` in base allo slot lasciato.
Il campo è disponibile anche con la carta coperta.

`EVENT.DECK_GRAVEYARD_EXCHANGED` viene consegnato una volta
per lato. `event.deck_count` ed `event.graveyard_count`
sono i conteggi di `event.player` al termine dello scambio.

`EVENT.DRAW_SHORTFALL` osserva il momento in cui il motore
registra una richiesta di pescata che il Deck non riesce
a soddisfare per intero. `event.player` identifica il lato
della richiesta. La consegna in un duello che termina
subito dopo il flag resta da verificare in gioco.

Per `EVENT.DRAW_SHORTFALL`, `event.missing_count` conta
le carte rimaste da pescare quando il motore registra
lo shortfall.

Nel replay MIPS del percorso terminale, lo shortfall
ferma il selettore Group1 prima del prepare anche con
richieste già in coda. La notifica osserva il commit
del flag, con risoluzione soggetta alla finestra nativa.

`EVENT.DRAW_REQUEST_ADMITTED` segnala ciascun pacchetto
ammesso nel FIFO dai producer di pescata agganciati.
`event.player` è il lato della richiesta e
`event.draw_count` è il numero di carte del pacchetto.
La carta pescata, se arriva in Mano, è osservabile con
`EVENT.DRAW`.

`EVENT.DRAW_BATCH_COMPLETED` espone `event.player` quando
il consumer nativo esaurisce il residuo del pacchetto e
libera il comando. L'arrivo effettivo di ciascuna carta
in Mano si osserva con `EVENT.DRAW`.

`EVENT.DRAW_REDIRECTED_TO_FUSION_DECK` espone il lato
della pescata in `event.player` e quello del Deck
Fusione destinatario in `event.destination_player`.
L'identità della carta rimane privata.

`EVENT.COUNTERS_CHANGED` espone `event.card`,
`event.player`, `event.counter_channel` e
`event.counter_increased` per variazioni effettive
dei segnalini su mostri scoperti via CMD `0x3C`.
`event.counter_delta` contiene la variazione con segno
nei canali 0 e 1, per variazioni di uno o due record
in qualsiasi canale e per variazioni da 3 a 64 record
nei canali 2–1023. Per variazioni multiple al di fuori
di questi limiti il delta è `nil`. Il canale integrale
e `event.counter_increased` rimangono disponibili.

`EVENT.COUNTERS_CLEARED_ON_SET` espone
`event.player`, `event.position` (0–4) ed
`event.cleared_count` quando la pulizia di un
mostro coperto azzera il contatore diretto.
`event.card` è `nil`.

`EVENT.SPELL_TRAP_FACE_CHANGED` espone `event.player`,
`event.position` (slot fisico 5–10) ed `event.face_up`
dopo il cambio di faccia della stessa carta via CMD `0x35`.
`event.card` è disponibile se la carta è tuttora scoperta
e ha lo stesso seriale. Il cambio di faccia e l'attivazione
hanno trigger distinti.

`EVENT.POSITION_CHANGED` espone `event.previous_position`
ed `event.position` con valori `"attack"` o `"defense"`.
Quando un osservatore avversario riceve soltanto il lato
di un mostro coperto, entrambi i campi sono `nil`.

`EVENT.RELATION_REMOVED` espone `event.source_player` e
`event.source_position` per lo slot sorgente registrato
nel legame, e `event.card` per il bersaglio ancora presente
e scoperto. La sorgente può aver lasciato il campo e
`event.source` è `nil`. Un CMD `0x37` che rimuove più
record di classe 10 o 11 per la stessa coppia genera una
sola notifica.

`RELATION_REMOVED` copre anche la pulizia dei legami in
uscita quando il motore copre la sorgente via CMD `0x34`
o `0x35`, con una notifica per bersaglio scoperto.

`EVENT.RELATION_ESTABLISHED` espone `event.source`,
`event.card` ed `event.relation_class` (10 oppure 11)
dopo la scrittura del legame nel CMD `0x42`.

Nella condizione di `RELATION_REMOVED`, `event.relation_classes`
è una lista ordinata delle classi effettivamente rimosse
per la coppia, per esempio `{10}` oppure `{10, 11}`.

`RELATION_REMOVED` copre anche il ramo nativo di
CMD `0x34` che scollega i legami quando la sorgente
passa in difesa scoperta.

`EVENT.TRIBUTE_REQUEST_ADMITTED` espone `event.player`
e `event.card` quando il producer nativo di rilascio
accoda il movimento di un mostro dal terreno. Per
un mostro coperto, l'avversario riceve soltanto il lato.
Il trigger osserva l'ammissione in coda, prima
dell'eventuale trasferimento. Per il commit di partenza
è disponibile il distinto `FIELD_DEPARTURE_COMMITTED`.

`EVENT.TRIBUTE_COMMITTED` espone `event.player` e
`event.card` dopo la rimozione effettiva del mostro dal
terreno per un rilascio tracciato nella FIFO locale.
Per un mostro coperto il riferimento è `nil`. L'arrivo
in una zona ha i propri trigger di commit.

I due trigger di Tributo espongono
`event.source_field_zone == "monster"` per il terreno
oppure `event.source_zone == 11` per la Mano. Nella
via dalla Mano `event.card` è `nil` per entrambi i lati.

Nel rilascio dalla Mano, entrambi i trigger di
Tributo espongono anche `event.requested_destination_zone`.
È la zona nel pacchetto nativo dopo le sostituzioni
applicate dal producer. Il campo descrive la richiesta
e il commit di partenza rimane distinto dall'arrivo.

Un osservatore di `EVENT.SPECIAL_SUMMON` può leggere `event.summon_method == "valkyrion"` per il risultato
della procedura verificata di Valkyrion dalla Mano. Lo scope
`self` consegna il risultato alla copia evocata quando ha un
effetto Lua registrato. `other` e `any` seguono le normali
regole di identità fisica. Se la
provenienza è sconosciuta, `event.summon_method` è `nil`.
Il campo usa il risultato nativo, quindi si distingue da
`event.tribute_origin`, che descrive il rilascio del materiale.

Per il resolver Rituale condiviso verificato, gli osservatori `other`
e `any` di `EVENT.SPECIAL_SUMMON` ricevono
`event.summon_method == "ritual"` al risultato di un'azione locale.
`summon_type(event, "ritual")` riconosce la stessa provenienza.
`summon_type(event, "special")` continua a riconoscere l'evento
Special anche quando il metodo è identificato.

Gli osservatori `other` e `any` di `EVENT.SPECIAL_SUMMON`
ricevono `event.summon_method == "fusion"` nei percorsi locali
verificati di Polimerizzazione, Cancello della Fusione, Vincolo di
Potere, Zona di Connessione Vehicroid, Fusione Futura, Fusione
Miracolo, Specchio del Drago e Fusione Sovraccarico.
`summon_type(event, "fusion")` riconosce lo stesso metodo.

Gli stessi osservatori ricevono `event.summon_method == "revival"`
per il ramo dal Cimitero del resolver condiviso da Sepoltura Prematura
e per il ritorno dei materiali tramite Defusione.
Il ramo verificato di Discesa Miracolosa dalla zona bandita espone
`event.summon_method == "banished_return"`. Il valore
`event.summon_method == "deck"` copre i due percorsi di
Germe Gigante dal Deck. `summon_type` accetta tutti e tre i valori.

Con `EVENT.COPIED_SPELL_RESOLUTION_ENDED`, `event.card`
identifica la copia fisica di Magia in Serie e `event.player`
ne indica il lato. `event.copied_spell_id` identifica la routine
Magia eseguita. Il trigger parte al ritorno terminale del resolver
quando il titolare era identificabile e scoperto sul terreno.
Il dispatch differito resta in attesa fino al ritorno terminale.

Con `EVENT.FUSION_MATERIALS_RECORDED`, `event.player` indica
il lato del comando e `event.material_count` il numero di materiali
registrati dal consumer nativo. Il payload espone questi due dati.
Il risultato dell'Evocazione arriva separatamente con
`EVENT.SPECIAL_SUMMON`.

Nei due trigger di Tributo, `event.tribute_origin == "normal_summon"`
identifica il rilascio richiesto dal ramo nativo dell'Evocazione Normale.
`event.tribute_origin == "ritual"` identifica i materiali dalla Mano
o dal terreno richiesti dal resolver verificato di Black Luster Ritual.
`event.tribute_origin == "valkyrion"` identifica il rilascio dalla Mano
o dal terreno nel percorso verificato di Valkyrion Guerriero Magnetico.
Il campo è `nil` quando la provenienza del rilascio è sconosciuta.
Per un materiale dalla Mano, `event.card` resta assente.
Il filtro riguarda il materiale rilasciato. L'esito dell'Evocazione si osserva con i suoi trigger.

### Esito finale del duello

In `effect.lua` il callback facoltativo `on_duel_result(event)` osserva
l'esito terminale pubblicato dal motore EU. Viene chiamato dal worker al
massimo una volta per generazione del duello, mentre `tf1.duel_active()`
è ancora vero. La tabella contiene:

| Campo | Valore |
|---|---|
| `kind` | `"on_duel_result"` |
| `generation`, `card_id` | Generazione attiva e ID dello script |
| `outcome` | `1` vittoria del lato di turno, `2` vittoria del lato opposto, `3` pareggio |
| `turn_player` | Lato di turno, `0` o `1` |
| `winner` | Lato vincitore, `nil` in caso di pareggio |
| `reason` | Codice nativo. Tra i casi verificati, `1` indica LP a zero, `2` pescata insufficiente e `9` decisione per confronto LP. I comandi terminali possono fornire altri valori |

Il callback è di sola osservazione, senza contesto `ctx`. In una carta
a file multipli puoi dichiararlo in un file dedicato, ad esempio
`effects/duel-result.lua`, oppure accanto a un trigger nativo nello
stesso file. Ogni file che lo dichiara riceve una propria tabella.
I callback del ciclo di vita non occupano una registrazione G1.
`on_duel_end(event)` continua a segnalare
lo scaricamento del modulo, anche dopo un abbandono senza esito pubblicato.
La consegna dipende da una lettura coerente prima dello scaricamento.
[Mapping nativo e verifiche](CODEX_HANDOFF/NATIVE_EVENT_REQUEST_AUDIT.md#5g10699--pubblicazione-dellesito-finale-del-duello).

### Uscita dal cleanup di battaglia

`EVENT.BATTLE_CLEANUP_COMPLETED` segnala la transizione verificata dallo
stadio 11 della sequenza di battaglia. `event.player` è il lato passato
al dispatcher originale. L'evento non porta un riferimento a una carta.

| `event.continuation` | Destinazione |
|---|---|
| `"attack_selection"` | Stadio 1, ritorno alla selezione |
| `"additional_attack"` | Stadio 2, ramo dell'attacco aggiuntivo |
| `"phase_end"` | Stadio 12, ingresso nel percorso di fine Battle Phase |

`"phase_end"` indica la scelta della destinazione. L'evento separato
`BATTLE_PHASE_END` conserva la sua temporizzazione originale.
[Mapping nativo](CODEX_HANDOFF/NATIVE_EVENT_REQUEST_AUDIT.md#5g10706--commit-lp-dellarena-e-uscite-dallo-stadio-11).

### Conteggio dei tributi in un'Evocazione Normale

In `condition(ctx, event)`, `EVENT.NORMAL_SUMMON` può esporre
`event.tribute_count` da 0 a 3. Il valore proviene dal conteggio
del motore. Due operandi adiacenti uguali vengono contati una volta.
Per esempio, `(event.tribute_count or 0) >= 2` seleziona gli eventi
con almeno due tributi riconosciuti. Quando il payload o il percorso
non permettono di verificare il conteggio, il campo vale `nil`.

Il campo funziona con gli scope Normal esistenti. Per self il motore
passa il conteggio nel payload nativo, che viene confrontato con
lato, slot e seriale della richiesta. Per other il collector trasferisce
conteggio e identità fisica nel payload dell'osservatore dopo aver
riconosciuto l'azione Normal. Il broker conserva una sola
registrazione per carta.
[Mapping nativo](CODEX_HANDOFF/NATIVE_EVENT_REQUEST_AUDIT.md#5g10710--conteggio-tributi-nel-payload-lua-normal).

### Provenienza dal terreno in ADDED_TO_HAND

`EVENT.ADDED_TO_HAND` espone `event.source_field_zone` con valore
`"monster"` o `"spell_trap"` quando l'append in Mano è confermato
per il trasferimento CMD `0x40` verificato sul motore EU. `event.source_player` identifica
il lato sorgente e può differire da `event.player`. Il campo zona
vale `nil` negli altri percorsi. `event.player` identifica il
destinatario. La carta in Mano è visibile agli effetti dello stesso
lato. Gli osservatori avversari ricevono la zona e il lato senza
identità della carta.
[Mapping nativo](CODEX_HANDOFF/NATIVE_EVENT_REQUEST_AUDIT.md#5g10713--provenienza-del-ritorno-in-mano-nel-lua).

Lo stesso percorso CMD `0x40` valorizza `event.source_zone` per
le sorgenti fuori campo verificate. I valori sono `12` (Deck Fusione),
`13` (Deck), `14` (Cimitero) e `15` (zona bandita).
Il campo resta `nil` per i trasferimenti dal terreno o con
provenienza non verificata. La zona di provenienza è disponibile
anche agli osservatori avversari. La relativa identità resta privata.

Per i movimenti dal terreno sullo stesso lato, i percorsi verificati
di CMD `0x31` e `0x46` espongono gli stessi campi quando il seriale
del pacchetto coincide con quello della carta inserita in Mano.
La provenienza descrive il trasferimento. La causa si osserva
attraverso gli eventi dedicati.

I percorsi CMD `0x31` e `0x46` espongono anche `source_zone`
per Deck Fusione, Deck, Cimitero e zona bandita sullo stesso lato,
con la stessa verifica di corrispondenza del seriale.

Il percorso CMD `0x41` espone `source_player` e la zona
sorgente anche nei trasferimenti fra lati opposti, con
confronto del seriale trasportato dal comando.

Quando CMD `0x32` trasferisce in Mano un descrittore dal
buffer di battaglia, `event.from_battle_buffer` è `true`
e `event.source_player` indica il lato del record. In
questo percorso `source_zone` e `source_field_zone`
sono `nil`. Negli altri percorsi `from_battle_buffer`
è `nil`.

### Provenienza da Cimitero in SPELL_TRAP_SET

Nel piazzamento coperto tramite CMD `0x41` da Cimitero,
`event.source_zone` indica il Cimitero (14) e
`event.source_player` indica il lato di provenienza.
Gli osservatori del lato opposto al destinatario ricevono
la provenienza con `event.card == nil`. Per gli altri
percorsi di posa, i due campi di provenienza sono `nil`.

### Attivazione fuori campo ammessa

`EVENT.OFF_FIELD_EFFECT_REQUEST_ADMITTED` segnala
l'inserimento di una richiesta nativa nel pool
pendente dal dispatcher fuori campo. Lua riceve
`event.type == "off_field_effect_request_admitted"`,
`event.player`, `event.source_player` e
`event.source_zone`. I valori di zona sono 12
(Deck Fusione), 13 (Deck) e 14 (Cimitero).
`event.card` è `nil` per tutti gli osservatori.

Il broker emette l'evento quando il nuovo record
ha gruppo 2, codice nativo raw 0 e lo stesso ID,
lato e seriale selezionati. Un seriale normalizzato
verso un'altra copia lascia la richiesta nativa
intatta e non produce l'evento Lua.
