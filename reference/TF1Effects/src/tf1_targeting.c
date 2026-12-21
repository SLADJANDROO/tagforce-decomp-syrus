#include "tf1_targeting.h"
#include "tf1_engine.h"
#include "constants.h"
static int gate(Tf1EffectContext *ctx,int p,int pos,int destroy)
{
 typedef int (*Gate)(Tf1EffectContext *,int,int);typedef int (*Destroy)(Tf1EffectContext *,int,int,int);
 Gate applies,eligible;Destroy legal;Tf1FieldIdentity target;int kind;
 if(!ctx||p<0||p>1||pos<5||pos>=11||!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-TF1_DUEL_EFFECT_DESTROY_LEGALITY_OFFSET)return 0;
 if(tf1_capture_field_identity(p,pos,&target)!=TF1_STATUS_OK)return 0;
 kind=get_card_kind(target.card_id);if(kind!=13&&kind!=14)return 0;
 /* The original MST gate excludes the activating physical source serial. */
 if(target.serial==((ctx->runtime_flags>>6)&511u))return 0;
#ifdef TF1_HOST_TEST
 extern int tf1_host_st_applies(Tf1EffectContext *,int,int);
 extern int tf1_host_st_eligible(Tf1EffectContext *,int,int);
 extern int tf1_host_st_destroy(Tf1EffectContext *,int,int,int);
 applies=tf1_host_st_applies;eligible=tf1_host_st_eligible;legal=tf1_host_st_destroy;
#else
 applies=(Gate)tf1_engine_address(TF1_DUEL_SOURCE_CLASS_APPLICABILITY_OFFSET);
 eligible=(Gate)tf1_engine_address(TF1_DUEL_TARGET_ELIGIBILITY_OFFSET);
 legal=(Destroy)tf1_engine_address(TF1_DUEL_EFFECT_DESTROY_LEGALITY_OFFSET);
#endif
 return applies(ctx,p,pos)==0&&eligible(ctx,p,pos)!=0&&(!destroy||legal(ctx,p,pos,1)!=0);
}
int condition_is_targetable_spell_trap(Tf1EffectContext *c,int p,int n){return gate(c,p,n,0);}
int condition_is_destroyable_spell_trap(Tf1EffectContext *c,int p,int n){return gate(c,p,n,1);}
