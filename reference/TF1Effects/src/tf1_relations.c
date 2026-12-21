#include "tf1_relations.h"
#include "tf1_engine.h"

/* Original C1884 ABI: notification/controller flag, source coordinates,
 * target coordinates, native relation class. This stays backend-private. */
#define TF1_NATIVE_CREATE_RELATION_OFFSET 0x000C1884u
#define TF1_NATIVE_RETARGET_RELATION_OFFSET 0x000C1AD0u
#define TF1_NATIVE_FIND_RELATED_TARGET_OFFSET 0x000DA350u
#define TF1_NATIVE_SOURCE_BOUND_CLASS_OFFSET 0x000DA1DCu
#define TF1_NATIVE_REMOVE_SOURCE_BOUND_OFFSET 0x000C15C4u

static uint32_t field_reference(const Tf1FieldIdentity *identity)
{ return identity->player | ((uint32_t)identity->position << 8); }

Tf1Status tf1_capture_field_identity(int player, int position, Tf1FieldIdentity *out)
{
    const volatile unsigned char *entry;
    unsigned first, second;
    Tf1FieldIdentity result;
    if (!out || player < 0 || player > 1 || position < 0 || position >= 11)
        return TF1_STATUS_INVALID_ARGUMENT;
    if (!g_tf1_duel_text_addr) return TF1_STATUS_ENGINE_UNAVAILABLE;
    entry = (const volatile unsigned char *)(tf1_engine_address(TF1_DUEL_PLAYER_STATE_OFFSET)
        + (unsigned)player * TF1_DUEL_PLAYER_STATE_STRIDE
        + TF1_DUEL_FIELD_CARD_ARRAY_OFFSET + (unsigned)position * TF1_DUEL_FIELD_CARD_STRIDE);
    first = entry[0] | ((unsigned)entry[1] << 8);
    second = entry[2] | ((unsigned)entry[3] << 8);
    result.card_id = (uint16_t)(first & TF1_CARD_ID_MASK);
    if (!result.card_id) return TF1_STATUS_TARGET_UNAVAILABLE;
    /* Same serial reconstruction as native scanner 10DE4..10E08. */
    result.serial = (uint16_t)((((second >> 6) & 255u) << 1) | ((first >> 13) & 1u));
    result.player = (uint8_t)player;
    result.position = (uint8_t)position;
    *out = result;
    return TF1_STATUS_OK;
}

Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *identity)
{
    Tf1FieldIdentity current;
    Tf1Status status;
    if (!identity || !identity->card_id || identity->serial > 511u)
        return TF1_STATUS_INVALID_ARGUMENT;
    status = tf1_capture_field_identity(identity->player, identity->position, &current);
    if (status != TF1_STATUS_OK) return status;
    return current.card_id == identity->card_id && current.serial == identity->serial
        ? TF1_STATUS_OK : TF1_STATUS_TARGET_UNAVAILABLE;
}

Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *context,
    Tf1FieldIdentity *out)
{
    Tf1FieldIdentity current;
    Tf1Status status;
    unsigned player, position, serial;
    if (!context || !out || !context->card_id) return TF1_STATUS_INVALID_ARGUMENT;
    player = context->source_event & 1u;
    position = (context->source_event >> 1) & 31u;
    if (position >= 11u) return TF1_STATUS_TARGET_UNAVAILABLE;
    serial = (context->runtime_flags >> 6) & 511u;
    status = tf1_capture_field_identity((int)player, (int)position, &current);
    if (status != TF1_STATUS_OK) return status;
    if (current.card_id != context->card_id || current.serial != serial)
        return TF1_STATUS_TARGET_UNAVAILABLE;
    *out = current;
    return TF1_STATUS_OK;
}

static Tf1Status validate_pair(const Tf1FieldIdentity *source,
    const Tf1FieldIdentity *target)
{
    Tf1Status status;
    if (!source || !target || (source->player == target->player
        && source->position == target->position)) return TF1_STATUS_INVALID_ARGUMENT;
    status = tf1_revalidate_field_identity(source);
    return status == TF1_STATUS_OK ? tf1_revalidate_field_identity(target) : status;
}

Tf1Status tf1_capture_related_target_identity(const Tf1FieldIdentity *source,
    Tf1FieldIdentity *out)
{
    typedef uint32_t (*FindRelated)(int, int);
    FindRelated find_related;
    Tf1Status status;
    uint32_t reference;
    if (!out) return TF1_STATUS_INVALID_ARGUMENT;
    status = tf1_revalidate_field_identity(source);
    if (status != TF1_STATUS_OK) return status;
#ifdef TF1_HOST_TEST
    {
        extern uint32_t tf1_host_find_related(int, int);
        find_related = tf1_host_find_related;
    }
#else
    find_related = (FindRelated)tf1_engine_address(TF1_NATIVE_FIND_RELATED_TARGET_OFFSET);
#endif
    reference = find_related(source->player, source->position) & 0xffffu;
    if (reference == 0xffffu || (reference & 0xffu) > 1u
        || (reference >> 8) >= 11u) return TF1_STATUS_TARGET_UNAVAILABLE;
    return tf1_capture_field_identity(reference & 0xffu, reference >> 8, out);
}

Tf1Status effect_create_card_relation(const Tf1EffectContext *context,
    const Tf1FieldIdentity *source, const Tf1FieldIdentity *target,
    Tf1RelationKind kind)
{
    typedef void (*CreateRelation)(int, uint32_t, uint32_t, int);
    CreateRelation create;
    Tf1Status status;
    int native_kind;
    uint32_t source_ref, target_ref;
    if (!context || !source || !target
        || (kind != TF1_RELATION_EQUIPMENT && kind != TF1_RELATION_UNION))
        return TF1_STATUS_INVALID_ARGUMENT;
    status = validate_pair(source, target);
    if (status != TF1_STATUS_OK) return status;
    source_ref = field_reference(source);
    target_ref = field_reference(target);
    native_kind = kind == TF1_RELATION_EQUIPMENT ? 10 : 11;
#ifdef TF1_HOST_TEST
    {
        extern void tf1_host_create_relation(int, uint32_t, uint32_t, int);
        create = tf1_host_create_relation;
    }
#else
    create = (CreateRelation)tf1_engine_address(TF1_NATIVE_CREATE_RELATION_OFFSET);
#endif
    create(context->source_event & 1u, source_ref, target_ref, native_kind);
    return TF1_STATUS_OK;
}

Tf1Status effect_attach_card_relation(const Tf1EffectContext *context,
    const Tf1FieldIdentity *source, const Tf1FieldIdentity *target,
    Tf1RelationKind kind)
{
    typedef void (*EmitCommand)(unsigned, unsigned, unsigned, unsigned);
    typedef void (*NotifyEvent)(unsigned, unsigned);
    EmitCommand emit;
    NotifyEvent notify;
    Tf1Status status;
    unsigned source_ref, target_ref;
    if (!context || (kind != TF1_RELATION_EQUIPMENT && kind != TF1_RELATION_UNION))
        return TF1_STATUS_INVALID_ARGUMENT;
    status = validate_pair(source, target);
    if (status != TF1_STATUS_OK) return status;
    source_ref = field_reference(source);
    target_ref = field_reference(target);
#ifdef TF1_HOST_TEST
    {
        extern void tf1_host_emit_relation_command(unsigned, unsigned, unsigned, unsigned);
        extern void tf1_host_notify_relation_event(unsigned, unsigned);
        emit = tf1_host_emit_relation_command;
        notify = tf1_host_notify_relation_event;
    }
#else
    emit = (EmitCommand)tf1_engine_address(0xCD700u);
    notify = (NotifyEvent)tf1_engine_address(0xA9E94u);
#endif
    emit(0x42u | ((context->source_event & 1u) << 15), source_ref, target_ref,
        kind == TF1_RELATION_EQUIPMENT ? 10u : 11u);
    notify(0x18u, source_ref | (target_ref << 16));
    return TF1_STATUS_OK;
}

Tf1Status effect_retarget_card_relation(const Tf1FieldIdentity *source,
    const Tf1FieldIdentity *new_target)
{
    typedef uint32_t (*FindRelated)(int, int);
    typedef void (*Retarget)(uint32_t, uint32_t);
    FindRelated find_related;
    Retarget retarget;
    Tf1Status status;
    uint32_t old_target;
    status = validate_pair(source, new_target);
    if (status != TF1_STATUS_OK) return status;
#ifdef TF1_HOST_TEST
    {
        extern uint32_t tf1_host_find_related(int, int);
        extern void tf1_host_retarget_relation(uint32_t, uint32_t);
        find_related = tf1_host_find_related;
        retarget = tf1_host_retarget_relation;
    }
#else
    find_related = (FindRelated)tf1_engine_address(TF1_NATIVE_FIND_RELATED_TARGET_OFFSET);
    retarget = (Retarget)tf1_engine_address(TF1_NATIVE_RETARGET_RELATION_OFFSET);
#endif
    old_target = find_related(source->player, source->position) & 0xffffu;
    if (old_target == 0xffffu || (old_target & 0xffu) > 1u
        || (old_target >> 8) >= 11u) return TF1_STATUS_TARGET_UNAVAILABLE;
    if (old_target != field_reference(new_target))
        retarget(field_reference(source), field_reference(new_target));
    return TF1_STATUS_OK;
}

Tf1Status effect_remove_source_bound_records(const Tf1FieldIdentity *source,
    const Tf1FieldIdentity *target)
{
    typedef int (*SourceBoundClass)(int, int, int, int);
    typedef void (*RemoveSourceBound)(int, int, uint32_t, int);
    SourceBoundClass get_class;
    RemoveSourceBound remove;
    Tf1Status status = validate_pair(source, target);
    if (status != TF1_STATUS_OK) return status;
#ifdef TF1_HOST_TEST
    {
        extern int tf1_host_source_bound_class(int, int, int, int);
        extern void tf1_host_remove_source_bound(int, int, uint32_t, int);
        get_class = tf1_host_source_bound_class;
        remove = tf1_host_remove_source_bound;
    }
#else
    get_class = (SourceBoundClass)tf1_engine_address(TF1_NATIVE_SOURCE_BOUND_CLASS_OFFSET);
    remove = (RemoveSourceBound)tf1_engine_address(TF1_NATIVE_REMOVE_SOURCE_BOUND_OFFSET);
#endif
    if (!get_class(target->player, target->position, source->player, source->position))
        return TF1_STATUS_TARGET_UNAVAILABLE;
    remove(target->player, target->position, field_reference(source), 1);
    return TF1_STATUS_OK;
}

Tf1Status tf1_get_equipment_target(const Tf1FieldIdentity *s,Tf1FieldIdentity *out)
{Tf1FieldIdentity t;Tf1Status status;typedef int (*Class)(int,int,int,int);Class cls;
 if(!s||!out)return TF1_STATUS_INVALID_ARGUMENT;
 status=tf1_revalidate_field_identity(s);if(status!=TF1_STATUS_OK)return status;
 if(s->position<5||s->position>=11||get_card_kind(s->card_id)!=13||get_field_face_state(s->player,s->position)!=TF1_FACE_STATE_UP)return TF1_STATUS_TARGET_UNAVAILABLE;
 status=tf1_capture_related_target_identity(s,&t);if(status!=TF1_STATUS_OK)return status;
#ifdef TF1_HOST_TEST
 extern int tf1_host_source_bound_class(int,int,int,int);cls=tf1_host_source_bound_class;
#else
 cls=(Class)tf1_engine_address(0xDA1DCu);
#endif
 if(cls(t.player,t.position,s->player,s->position)!=10)return TF1_STATUS_TARGET_UNAVAILABLE;
 *out=t;return TF1_STATUS_OK;}

Tf1Status tf1_find_unique_equipment(int player,Tf1FieldIdentity *source,Tf1FieldIdentity *target)
{
 int pos;unsigned count=0;Tf1FieldIdentity s,t,found_s,found_t;
 if(player<0||player>1||!source||!target)return TF1_STATUS_INVALID_ARGUMENT;
 for(pos=5;pos<11;++pos){
  if(tf1_capture_field_identity(player,pos,&s)!=TF1_STATUS_OK)continue;
  if(get_card_kind(s.card_id)!=13)continue;
  if(tf1_capture_related_target_identity(&s,&t)!=TF1_STATUS_OK)continue;
  {
   typedef int (*Class)(int,int,int,int);Class cls;
#ifdef TF1_HOST_TEST
   extern int tf1_host_source_bound_class(int,int,int,int);cls=tf1_host_source_bound_class;
#else
   cls=(Class)tf1_engine_address(0xDA1DCu);
#endif
   if(cls(t.player,t.position,s.player,s.position)!=10)continue;
  }
  found_s=s;found_t=t;if(++count>1)return TF1_STATUS_TARGET_UNAVAILABLE;
 }
 if(count!=1)return TF1_STATUS_TARGET_UNAVAILABLE;
 *source=found_s;*target=found_t;return TF1_STATUS_OK;
}
