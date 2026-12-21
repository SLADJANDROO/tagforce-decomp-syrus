#include "tf1_resolution_inputs.h"
#include "tf1_deck_tools.h"
#include "tf1_engine.h"
#ifdef TF1_HOST_TEST
extern void tf1_host_input_request(int,int,int,int);
extern void tf1_host_coin_prompt(unsigned);
extern unsigned tf1_host_random(unsigned);
extern void tf1_host_discard(int,int,int);
extern void tf1_host_exchange_decks(void);
#define REQUEST(mode,p,a,b) tf1_host_input_request(mode,p,a,b)
#define RANDOM(n) tf1_host_random(n)
#else
#define RANDOM(n) ((unsigned (*)(unsigned))tf1_engine_address(0x478B8u))(n)
#endif
static int available(void)
{return g_tf1_duel_text_addr&&g_tf1_duel_text_addr<=UINT32_MAX-0x111D20u;}
Tf1Status tf1_resolve_native_input(Tf1EffectContext *c,Tf1ResolutionInput kind,int p,Tf1InputResult *out)
{
 unsigned phase,value;int source;
 if(!c||!out||p<0||p>1||kind<TF1_INPUT_COIN||kind>TF1_INPUT_LEVEL)return TF1_STATUS_INVALID_ARGUMENT;
 if(!available())return TF1_STATUS_ENGINE_UNAVAILABLE;
 out->ready=0;out->next_phase=0;out->value=0;
 phase=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 source=p==get_effect_controller(c)?(int)((c->source_event>>1)&31u):-1;
 if(phase==0x80){
  if(kind==TF1_INPUT_COIN){
   /* Heads/tails prompt belongs to the effect controller, like Time Wizard. */
   if(p!=get_effect_controller(c))return TF1_STATUS_INVALID_ARGUMENT;
   if(*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10C088u+4u*p)==1)
    *(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u)=RANDOM(2);
   else {
#ifdef TF1_HOST_TEST
    tf1_host_coin_prompt(0x38u);
#else
    ((void (*)(unsigned))tf1_engine_address(0x45AF8u))(0x38u);
#endif
   }
  }else{
#ifdef TF1_HOST_TEST
   REQUEST(kind==TF1_INPUT_DIE?0x13:0x14,p,kind==TF1_INPUT_DIE?source:5530,0);
#else
   if(kind==TF1_INPUT_DIE)((void (*)(int,int))tf1_engine_address(0x2E0C4u))(p,source);
   else ((void (*)(int,unsigned,unsigned))tf1_engine_address(0x2E0ECu))(p,5530,0);
#endif
  }
  out->next_phase=0x7F;return TF1_STATUS_OK;
 }
 if(phase==0x7F&&kind==TF1_INPUT_COIN){
  unsigned guess=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u);
  if(guess>1)return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
  REQUEST(0x12,p,source,1|(guess<<8));
#else
  ((void (*)(int,int,unsigned,unsigned))tf1_engine_address(0x2E0A0u))(p,source,1,guess);
#endif
  out->next_phase=0x7E;return TF1_STATUS_OK;
 }
 if(phase!=(kind==TF1_INPUT_COIN?0x7Eu:0x7Fu))return TF1_STATUS_INVALID_ARGUMENT;
 value=*(volatile uint16_t *)(uintptr_t)(g_tf1_duel_text_addr+(kind==TF1_INPUT_COIN?0x111D1Eu:0x111D1Cu));
 if((kind==TF1_INPUT_COIN&&value>1)||(kind==TF1_INPUT_DIE&&(value<1||value>6))||(kind==TF1_INPUT_LEVEL&&(value<1||value>12)))return TF1_STATUS_TARGET_UNAVAILABLE;
 out->ready=1;out->value=value;return TF1_STATUS_OK;
}
Tf1Status effect_discard_random_hand_card(Tf1EffectContext *c,int p)
{
 int count;unsigned index;
 if(!c||p<0||p>1)return TF1_STATUS_INVALID_ARGUMENT;
 if(!available())return TF1_STATUS_ENGINE_UNAVAILABLE;
 count=get_off_field_zone_count(p,TF1_ZONE_HAND);
 if(count<=0)return TF1_STATUS_TARGET_UNAVAILABLE;
 index=RANDOM((unsigned)count);if(index>=(unsigned)count)return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 tf1_host_discard(p,(int)index,p!=get_effect_controller(c));
#else
 ((void (*)(int,int,int))tf1_engine_address(0xC37E8u))(p,(int)index,p!=get_effect_controller(c));
#endif
 return TF1_STATUS_OK;
}
Tf1Status effect_exchange_decks_and_graveyards(Tf1EffectContext *c)
{
 if(!c)return TF1_STATUS_INVALID_ARGUMENT;
 if(!available())return TF1_STATUS_ENGINE_UNAVAILABLE;
 if(get_off_field_zone_count(0,TF1_ZONE_GRAVEYARD)<=0||get_off_field_zone_count(1,TF1_ZONE_GRAVEYARD)<=0)return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 tf1_host_exchange_decks();
#else
 ((void (*)(void))tf1_engine_address(0xC066Cu))();
#endif
 return TF1_STATUS_OK;
}
