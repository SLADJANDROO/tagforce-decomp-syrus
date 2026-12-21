#include "tf1_usage.h"
#include "tf1_engine.h"
#include <string.h>
typedef struct Entry {uint32_t id;uint16_t serial;uint8_t scope,player,per_turn;unsigned used;uint32_t turn;} Entry;
static Entry entries[256];static unsigned count;static uint32_t engine;
void tf1_usage_reset(void){memset(entries,0,sizeof(entries));count=0;engine=0;}
static int find(const Tf1EffectContext *ctx,Tf1UsageScope scope,unsigned limit,int per_turn,Entry *key,uint32_t group)
{
 unsigned i;int player;
 if(!ctx||!ctx->card_id||ctx->card_id>8191||!limit||scope<TF1_USAGE_CARD_NAME||scope>TF1_USAGE_PHYSICAL_CARD||!g_tf1_duel_text_addr)return -2;
 player=get_effect_controller(ctx);if(player<0||player>1)return -2;
 if(engine!=g_tf1_duel_text_addr){tf1_usage_reset();engine=g_tf1_duel_text_addr;}
 *key=(Entry){.id=group?group:ctx->card_id,.serial=scope==TF1_USAGE_PHYSICAL_CARD?(ctx->runtime_flags>>6)&511u:0,
 .scope=group?2u:(unsigned)scope,.player=(group||scope==TF1_USAGE_CARD_NAME)?player:0,.per_turn=per_turn};
 if(per_turn){
#ifdef TF1_HOST_TEST
 extern uint32_t tf1_host_usage_turn(void);key->turn=tf1_host_usage_turn();
#else
 if(engine>UINT32_MAX-0x111C64u)return -2;
 key->turn=*(volatile uint32_t *)(uintptr_t)(engine+0x111C64u);
#endif
 }
 for(i=0;i<count;++i)if(entries[i].id==key->id&&entries[i].serial==key->serial&&entries[i].scope==key->scope&&entries[i].player==key->player&&entries[i].per_turn==key->per_turn){
 if(per_turn&&entries[i].turn!=key->turn){entries[i].turn=key->turn;entries[i].used=0;}
 return (int)i;
 }
 return -1;
}
static int available(const Tf1EffectContext *ctx,Tf1UsageScope scope,unsigned limit,int per_turn,uint32_t group)
{Entry key;int i=find(ctx,scope,limit,per_turn,&key,group);return i>=0?entries[i].used<limit:i==-1&&count<256;}
static Tf1Status consume(const Tf1EffectContext *ctx,Tf1UsageScope scope,unsigned limit,int per_turn,uint32_t group)
{
 Entry key;int i;
 if(!g_tf1_duel_text_addr)return TF1_STATUS_ENGINE_UNAVAILABLE;
 i=find(ctx,scope,limit,per_turn,&key,group);
 if(i==-2)return TF1_STATUS_INVALID_ARGUMENT;
 if(i==-1){if(count>=256)return TF1_STATUS_TARGET_UNAVAILABLE;i=(int)count++;entries[i]=key;}
 if(entries[i].used>=limit)return TF1_STATUS_TARGET_UNAVAILABLE;
 ++entries[i].used;return TF1_STATUS_OK;
}

int tf1_usage_is_available(const Tf1EffectContext *c,Tf1UsageScope s,unsigned n){return available(c,s,n,0,0);}
Tf1Status tf1_usage_consume(const Tf1EffectContext *c,Tf1UsageScope s,unsigned n){return consume(c,s,n,0,0);}
int tf1_usage_is_available_this_turn(const Tf1EffectContext *c,Tf1UsageScope s,unsigned n){return available(c,s,n,1,0);}
Tf1Status tf1_usage_consume_this_turn(const Tf1EffectContext *c,Tf1UsageScope s,unsigned n){return consume(c,s,n,1,0);}

int tf1_usage_group_available(const Tf1EffectContext *c,uint32_t group,unsigned n,int per_turn)
{return group&&(per_turn==0||per_turn==1)?available(c,TF1_USAGE_CARD_NAME,n,per_turn,group):0;}
Tf1Status tf1_usage_group_consume(const Tf1EffectContext *c,uint32_t group,unsigned n,int per_turn)
{return group&&(per_turn==0||per_turn==1)?consume(c,TF1_USAGE_CARD_NAME,n,per_turn,group):TF1_STATUS_INVALID_ARGUMENT;}
