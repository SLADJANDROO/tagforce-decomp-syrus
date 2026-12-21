#include "tf1_invocation.h"
#include "tf1_chain.h"
#include "tf1_engine.h"
#include "tf1_deck_tools.h"
#include <string.h>
typedef union Storage {uint64_t align;unsigned char bytes[128];} Storage;
typedef struct Slot {uint16_t token,id,event,serial;unsigned size;Storage data;} Slot;
static Slot slots[32];static unsigned generation;static uint32_t engine;
void tf1_invocation_reset(void){memset(slots,0,sizeof slots);generation=0;engine=0;}
static int ready(void)
{if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x112910u)return 0;if(engine!=g_tf1_duel_text_addr){tf1_invocation_reset();engine=g_tf1_duel_text_addr;}return 1;}
static int matches(const Slot *s,const Tf1EffectContext *c)
{return c&&s->token&&s->token==c->operand[4]&&s->id==c->card_id&&s->event==c->source_event&&s->serial==((c->runtime_flags>>6)&511u);}
Tf1Status tf1_invocation_get(Tf1EffectContext *c,unsigned size,void **out)
{unsigned i;if(!c||!out||!size||size>128||c->cardref_count>4||c->operand_count>4)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 i=c->operand[4]&31u;if(!matches(&slots[i],c)||slots[i].size!=size)return TF1_STATUS_TARGET_UNAVAILABLE;
 *out=slots[i].data.bytes;return TF1_STATUS_OK;}
void tf1_invocation_end(Tf1EffectContext *c)
{unsigned i;if(!c)return;i=c->operand[4]&31u;if(matches(&slots[i],c))memset(&slots[i],0,sizeof slots[i]);c->operand[4]=0;}
Tf1Status tf1_invocation_begin(Tf1EffectContext *c,unsigned size,void **out)
{
 unsigned i,j;int active;
 if(!c||!out||!size||size>128||c->cardref_count>4||c->operand_count>4)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
 active=get_active_chain_count();if(active<0)return TF1_STATUS_ENGINE_UNAVAILABLE;
 tf1_invocation_end(c);
 for(i=0;i<32;++i)if(slots[i].token){int found=0;for(j=0;j<(unsigned)active;++j)if(matches(&slots[i],get_active_chain_context(j))){found=1;break;}if(!found)memset(&slots[i],0,sizeof slots[i]);}
 for(i=0;i<32;++i)if(!slots[i].token)break;
 if(i==32)return TF1_STATUS_TARGET_UNAVAILABLE;
 if(generation>=2047)return TF1_STATUS_TARGET_UNAVAILABLE;
 ++generation;
 slots[i].token=(uint16_t)((generation<<5)|i);slots[i].id=c->card_id;slots[i].event=c->source_event;slots[i].serial=(c->runtime_flags>>6)&511u;slots[i].size=size;
 c->operand[4]=slots[i].token;*out=slots[i].data.bytes;return TF1_STATUS_OK;
}
Tf1Status tf1_move_receipt_capture(Tf1EffectContext *c,unsigned operand,Tf1OffFieldZone zone,Tf1MoveReceipt *out)
{
 Tf1OffFieldCard t;Tf1Status s;if(!out)return TF1_STATUS_INVALID_ARGUMENT;
 s=get_selected_off_field_card_in_zone(c,operand,zone,&t);if(s!=TF1_STATUS_OK)return s;
 if(t.identity>511)return TF1_STATUS_TARGET_UNAVAILABLE;
 *out=(Tf1MoveReceipt){t.card_id,(uint16_t)t.identity,t.player,(uint8_t)zone};return TF1_STATUS_OK;
}
Tf1Status tf1_move_receipt_observe(const Tf1MoveReceipt *r,Tf1OffFieldZone zone)
{
 typedef uint32_t (*Resolve)(unsigned);Resolve resolve;uint32_t physical,raw;unsigned p,index;uintptr_t entry;int count;
 if(!r||!r->card_id||r->serial>511||r->owner>1||zone<TF1_ZONE_HAND||zone>TF1_ZONE_BANISHED)return TF1_STATUS_INVALID_ARGUMENT;
 if(!ready())return TF1_STATUS_ENGINE_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 extern uint32_t tf1_host_receipt_resolve(unsigned);resolve=tf1_host_receipt_resolve;
#else
 resolve=(Resolve)tf1_engine_address(TF1_DUEL_RESOLVE_PHYSICAL_IDENTITY_OFFSET);
#endif
 physical=resolve(r->serial);p=physical&255u;index=physical>>16;
 if(p!=r->owner||((physical>>8)&255u)!=(unsigned)zone)return TF1_STATUS_TARGET_UNAVAILABLE;
 count=get_off_field_zone_count(p,zone);if(count<0||index>=(unsigned)count)return TF1_STATUS_TARGET_UNAVAILABLE;
 switch(zone){case TF1_ZONE_HAND:entry=TF1_DUEL_HAND_ARRAY_OFFSET;break;case TF1_ZONE_DECK:entry=TF1_DUEL_DECK_ARRAY_OFFSET;break;case TF1_ZONE_GRAVEYARD:entry=TF1_DUEL_GRAVEYARD_ARRAY_OFFSET;break;case TF1_ZONE_BANISHED:entry=TF1_DUEL_BANISHED_ARRAY_OFFSET;break;case TF1_ZONE_FUSION_DECK:entry=TF1_DUEL_FUSION_DECK_ARRAY_OFFSET;break;default:return TF1_STATUS_INVALID_ARGUMENT;}
 raw=*(const volatile uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+TF1_DUEL_PLAYER_STATE_OFFSET+p*TF1_DUEL_PLAYER_STATE_STRIDE+entry+index*TF1_DUEL_OFFFIELD_CARD_STRIDE);
 return (raw&TF1_CARD_ID_MASK)==r->card_id&&(((raw>>13)&1u)|(((raw>>22)&255u)<<1))==r->serial?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;
}

Tf1Status tf1_move_receipt_capture_field(const Tf1FieldIdentity *t,int player,Tf1MoveReceipt *out)
{Tf1Status s;if(!out||player<0||player>1)return TF1_STATUS_INVALID_ARGUMENT;s=tf1_revalidate_field_identity(t);if(s!=TF1_STATUS_OK)return s;*out=(Tf1MoveReceipt){t->card_id,t->serial,(uint8_t)player,0};return TF1_STATUS_OK;}
Tf1Status tf1_move_receipts_observe(const Tf1MoveReceipt *r,const Tf1OffFieldZone *zones,unsigned count,unsigned *out)
{unsigned i,j,mask=0;Tf1Status s;
 if(!r||!zones||!out||!count||count>8)return TF1_STATUS_INVALID_ARGUMENT;
 for(i=0;i<count;++i){if(!r[i].card_id||r[i].serial>511||r[i].owner>1||zones[i]<TF1_ZONE_HAND||zones[i]>TF1_ZONE_BANISHED)return TF1_STATUS_INVALID_ARGUMENT;for(j=0;j<i;++j)if(r[i].serial==r[j].serial)return TF1_STATUS_INVALID_ARGUMENT;}
 for(i=0;i<count;++i){s=tf1_move_receipt_observe(r+i,zones[i]);if(s==TF1_STATUS_OK)mask|=1u<<i;else if(s!=TF1_STATUS_TARGET_UNAVAILABLE)return s;}
 *out=mask;return mask==((1u<<count)-1u)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
