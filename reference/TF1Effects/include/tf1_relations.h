#ifndef TF1_RELATIONS_H
#define TF1_RELATIONS_H
#include "tf1_api.h"
/* Snapshot of a physical field source, including Spell/Trap positions. This
 * is not a native CardRef operand and must be revalidated before each use. */
typedef struct Tf1FieldIdentity {
    uint16_t card_id;
    uint16_t serial;
    uint8_t player;
    uint8_t position;
} Tf1FieldIdentity;
Tf1Status tf1_capture_field_identity(int player, int position, Tf1FieldIdentity *out);
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *identity);
/* Capture the field source named by a native effect context, checking both
 * card ID and its recorded serial against the current occupant. Off-field or
 * replaced sources fail; output is unchanged on failure. */
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *context,
    Tf1FieldIdentity *out);
/* Snapshot the current occupant of the target reported by the source's native
 * relation. Source is revalidated first; no relation/invalid coordinates/empty
 * target fail without changing output. Does not prove relation legality or
 * the target's historical identity when the relation was created. */
Tf1Status tf1_capture_related_target_identity(const Tf1FieldIdentity *source,
    Tf1FieldIdentity *out);
typedef enum Tf1RelationKind {
    TF1_RELATION_EQUIPMENT = 0,
    TF1_RELATION_UNION = 1
} Tf1RelationKind;
/* Dispatches the native relation command after revalidating both instances.
 * Uses the shared native helper, including its existing card-specific source
 * and target branches. It is not a neutral allocator or complete custom Equip
 * legality/movement/modifier/Union procedure. Live validation pending. */
Tf1Status effect_create_card_relation(const Tf1EffectContext *context,
    const Tf1FieldIdentity *source, const Tf1FieldIdentity *target,
    Tf1RelationKind kind);
/* Emit the native relation command and relation-established event directly,
 * without C1884's legacy per-card setup/target branches. Both instances are
 * revalidated. OK means dispatch, not completion/allocation. Authors supply
 * legality, source setup and modifiers; native command animation is retained. */
Tf1Status effect_attach_card_relation(const Tf1EffectContext *context,
    const Tf1FieldIdentity *source, const Tf1FieldIdentity *target,
    Tf1RelationKind kind);
/* Moves an existing relation to a new live target through the native helper,
 * retaining its class. A source without a relation is rejected rather than
 * accepting the helper's implicit default Equipment creation. */
Tf1Status effect_retarget_card_relation(const Tf1FieldIdentity *source,
    const Tf1FieldIdentity *new_target);
/* Removes all native source-bound records on this target for this source,
 * including the relation and its dependent modifiers (native class >=6).
 * Does not destroy/move either card and does not remove other sources. */
Tf1Status effect_remove_source_bound_records(const Tf1FieldIdentity *source,
    const Tf1FieldIdentity *target);
/* Read-only discovery: exactly one native Equipment Spell (relation class10) on this player field.
 * Does not pick arbitrarily when multiple sources exist. */
/* Validated class10 Equipment Spell source; supports selection among many. */
Tf1Status tf1_get_equipment_target(const Tf1FieldIdentity *,Tf1FieldIdentity *);
Tf1Status tf1_find_unique_equipment(int player,Tf1FieldIdentity *source,Tf1FieldIdentity *target);
#endif
