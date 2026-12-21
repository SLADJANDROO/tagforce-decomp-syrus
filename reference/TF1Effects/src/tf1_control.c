#include "tf1_control.h"
#include "tf1_engine.h"
#define CONTROL_GATE 0xE7B58u
#define RECORD_PRODUCER 0xC14B4u
#define CONTROL_POLICY 4817u
static int eligible(Tf1EffectContext *ctx, const Tf1FieldIdentity *target)
{
    typedef int (*Gate)(int,int);
    Gate gate;
    int controller, pos, room=0;
    if (!ctx || !target || target->player>1 || target->position>=5
        || !g_tf1_duel_text_addr || g_tf1_duel_text_addr>UINT32_MAX-CONTROL_GATE)
        return 0;
    controller=get_effect_controller(ctx);
    if (controller<0 || controller>1 || target->player==controller) return 0;
    if (tf1_revalidate_field_identity(target)!=TF1_STATUS_OK) return 0;
    for(pos=0;pos<5;++pos) if (!get_field_card_id(controller,pos)) {room=1;break;}
    if (!room) return 0;
#ifdef TF1_HOST_TEST
    { extern int tf1_host_control_gate(int,int); gate=tf1_host_control_gate; }
#else
    gate=(Gate)tf1_engine_address(CONTROL_GATE);
#endif
    return gate(target->player,target->position)!=0;
}
int condition_can_take_control(Tf1EffectContext *ctx,int player,int position)
{
    Tf1FieldIdentity target;
    return tf1_capture_field_identity(player,position,&target)==TF1_STATUS_OK
        && eligible(ctx,&target);
}
static Tf1Status request_control(Tf1EffectContext *ctx,
    const Tf1FieldIdentity *target,unsigned duration_class)
{
    typedef void (*Producer)(int,int,unsigned,unsigned,unsigned);
    Producer produce;
    Tf1Status status;
    if (!ctx || !target || target->player>1 || target->position>=5)
        return TF1_STATUS_INVALID_ARGUMENT;
    if (!g_tf1_duel_text_addr || g_tf1_duel_text_addr>UINT32_MAX-CONTROL_GATE)
        return TF1_STATUS_ENGINE_UNAVAILABLE;
    status=tf1_revalidate_field_identity(target);
    if(status!=TF1_STATUS_OK) return status;
    if(!eligible(ctx,target)) return TF1_STATUS_TARGET_UNAVAILABLE;
    /* Final identity guard after native eligibility. Native helper receives
     * coordinates, so the captured serial must still name that occupant. */
    status=tf1_revalidate_field_identity(target);
    if(status!=TF1_STATUS_OK) return status;
#ifdef TF1_HOST_TEST
    { extern void tf1_host_control_record(int,int,unsigned,unsigned,unsigned); produce=tf1_host_control_record; }
#else
    produce=(Producer)tf1_engine_address(RECORD_PRODUCER);
#endif
    produce(target->player,target->position,CONTROL_POLICY,duration_class,(unsigned)get_effect_controller(ctx));
    return TF1_STATUS_OK;
}

Tf1Status effect_request_temporary_control(Tf1EffectContext *c,const Tf1FieldIdentity *t)
{return request_control(c,t,1u);}
Tf1Status effect_request_persistent_control(Tf1EffectContext *c,const Tf1FieldIdentity *t)
{return request_control(c,t,5u);}
