#include "tf1_field_algorithms.h"
#include "tf1_composition_tools.h"
#include "tf1_deck_tools.h"
#include "tf1_resolution_inputs.h"
#include "tf1_position.h"
#include <limits.h>
#include "tf1_engine.h"
static int available(void){return g_tf1_duel_text_addr&&g_tf1_duel_text_addr<=UINT32_MAX-0x112910u;}
static unsigned phase(void){return *(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);}
Tf1Status tf1_collect_monsters(Tf1EffectContext *c,const Tf1MonsterQuery *q,Tf1FieldIdentity out[10],unsigned *count)
{
 Tf1FieldIdentity list[10],source;unsigned side,pos,n=0;int own,has_source;
 if(!c||!q||!out||!count||!q->sides||q->sides>3||q->face<-1||q->face>1||q->battle<-1||q->battle>1||q->exclude_source>1)return TF1_STATUS_INVALID_ARGUMENT;
 if(!available())return TF1_STATUS_ENGINE_UNAVAILABLE;
 own=get_effect_controller(c);has_source=q->exclude_source&&tf1_capture_effect_source_identity(c,&source)==TF1_STATUS_OK;
 for(side=0;side<2;++side)if(q->sides&(1u<<side))for(pos=0;pos<5;++pos){
  Tf1FieldIdentity live;int p=own^(int)side;
  if(tf1_capture_field_identity(p,(int)pos,&live)!=TF1_STATUS_OK)continue;
  if(has_source&&live.player==source.player&&live.position==source.position&&live.serial==source.serial)continue;
  if(q->face>=0&&(int)get_field_face_state(p,(int)pos)!=q->face)continue;
  if(q->battle>=0&&get_monster_battle_state(p,(int)pos)!=q->battle)continue;
  list[n++]=live;
 }
 for(pos=0;pos<n;++pos)out[pos]=list[pos];
 *count=n;return TF1_STATUS_OK;
}
static int value(const Tf1FieldIdentity *t,Tf1MonsterMetric m)
{
 if(m==TF1_METRIC_COUNT)return 1;
 if(m==TF1_METRIC_BASE_LEVEL)return get_card_base_level(t->card_id);
 if(m==TF1_METRIC_BASE_ATK)return get_card_base_atk(t->card_id);
 return get_card_base_def(t->card_id);
}
static Tf1Status valid(const Tf1FieldIdentity *in,unsigned n,Tf1MonsterMetric m)
{
 unsigned i,j;if(!in||n>10||m<TF1_METRIC_COUNT||m>TF1_METRIC_BASE_DEF)return TF1_STATUS_INVALID_ARGUMENT;
 for(i=0;i<n;++i){
  if(in[i].player>1||in[i].position>=5)return TF1_STATUS_INVALID_ARGUMENT;
  for(j=0;j<i;++j)if(in[i].player==in[j].player&&in[i].position==in[j].position)return TF1_STATUS_INVALID_ARGUMENT;
  {Tf1Status s=tf1_revalidate_field_identity(&in[i]);if(s!=TF1_STATUS_OK)return s;}
 }
 return TF1_STATUS_OK;
}
Tf1Status tf1_sum_monster_metric(const Tf1FieldIdentity *in,unsigned n,Tf1MonsterMetric m,int *sum)
{
 int64_t total=0;unsigned i;Tf1Status s=valid(in,n,m);if(!sum)return TF1_STATUS_INVALID_ARGUMENT;if(s!=TF1_STATUS_OK)return s;
 for(i=0;i<n;++i){int v=value(&in[i],m);if(v<0)return TF1_STATUS_TARGET_UNAVAILABLE;total+=v;}
 if(total>INT_MAX)return TF1_STATUS_INVALID_ARGUMENT;
 *sum=(int)total;return TF1_STATUS_OK;
}
Tf1Status tf1_extreme_monsters(const Tf1FieldIdentity *in,unsigned n,Tf1MonsterMetric m,int maximum,Tf1FieldIdentity out[10],unsigned *count)
{
 Tf1FieldIdentity tmp[10];unsigned i,k=0;int best=0;Tf1Status s=valid(in,n,m);
 if(!out||!count||(maximum!=0&&maximum!=1))return TF1_STATUS_INVALID_ARGUMENT;
 if(s!=TF1_STATUS_OK)return s;
 for(i=0;i<n;++i){int v=value(&in[i],m);if(v<0)return TF1_STATUS_TARGET_UNAVAILABLE;
  if(!k||(maximum?v>best:v<best)){best=v;k=0;}
  if(v==best)tmp[k++]=in[i];
 }
 for(i=0;i<k;++i)out[i]=tmp[i];
 *count=k;return TF1_STATUS_OK;
}
int tf1_resolve_balance_hand(Tf1EffectContext *c,unsigned target)
{
 int n,old;unsigned steps;Tf1Status result;
 if(!c||!available()||target>12||c->operand_count||c->cardref_count)return 0;
 n=get_off_field_zone_count(get_effect_controller(c),TF1_ZONE_HAND);if(n<0||n>255)return 0;
 if(phase()==0x80){c->operand[3]=(uint16_t)(target<<8);c->operand[4]=0xBC00;}
 else if(phase()!=0x7F||(c->operand[4]&0xFF00)!=0xBC00)return 0;
 else {target=c->operand[3]>>8;old=c->operand[3]&255;if(n==old||(old<(int)target&&n<old)||(old>(int)target&&n>old)){c->operand[3]=c->operand[4]=0;return 0;}}
 steps=c->operand[4]&255;if(n==(int)target||steps>=12){c->operand[3]=c->operand[4]=0;return 0;}
 result=n<(int)target?effect_draw(c,1):effect_discard_random_hand_card(c,get_effect_controller(c));
 if(result!=TF1_STATUS_OK){c->operand[3]=c->operand[4]=0;return 0;}
 c->operand[3]=(uint16_t)((target<<8)|(unsigned)n);c->operand[4]=(uint16_t)(0xBC00|++steps);return 0x7F;
}
int tf1_resolve_shuffle_hand_then_field_draw(Tf1EffectContext *c,unsigned operand)
{
 Tf1OffFieldCard card;unsigned serial,n;
 if(!c||!available()||c->operand_count>4||c->cardref_count>4)return 0;
 if(phase()==0x80){
  if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_HAND,&card)!=TF1_STATUS_OK||card.identity>511||card.player!=get_effect_controller(c))return 0;
  if(effect_shuffle_selected_hand_into_deck(c,operand)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0xBE00|card.identity);return 0x7F;
 }
 if(phase()!=0x7F||(c->operand[4]&0xFE00)!=0xBE00)return 0;
 serial=c->operand[4]&511;c->operand[4]=0;
 if(get_selected_off_field_card_in_zone(c,operand,TF1_ZONE_DECK,&card)==TF1_STATUS_OK&&card.identity==serial){
  n=tf1_count_faceup_monsters(get_effect_controller(c));if(n)(void)effect_draw(c,n>3?3:n);
 }
 return 0;
}
int tf1_resolve_source_recover_then_defense(Tf1EffectContext *c)
{
 Tf1OffFieldCard card;unsigned serial,n,i;Tf1FieldIdentity list[10];const Tf1MonsterQuery q={1,1,-1,0};
 if(!c||!available()||c->operand_count||c->cardref_count)return 0;
 if(phase()==0x80){
  if(get_effect_source_off_field(c,TF1_ZONE_GRAVEYARD,&card)!=TF1_STATUS_OK||card.identity>511||effect_return_source_from_graveyard_to_hand(c)!=TF1_STATUS_OK)return 0;
  c->operand[4]=(uint16_t)(0xC000|card.identity);return 0x7F;
 }
 if(phase()!=0x7F||(c->operand[4]&0xFE00)!=0xC000)return 0;
 serial=c->operand[4]&511;c->operand[4]=0;
 if(get_effect_source_off_field(c,TF1_ZONE_HAND,&card)==TF1_STATUS_OK&&card.identity==serial&&tf1_collect_monsters(c,&q,list,&n)==TF1_STATUS_OK)
  for(i=0;i<n;++i)(void)effect_set_faceup_battle_position(c,&list[i],0);
 return 0;
}
