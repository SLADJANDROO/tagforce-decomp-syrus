#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_monster_rules.h"
volatile uint32_t g_tf1_duel_text_addr;
static int valid=1,face=TF1_FACE_STATE_UP,accept=1,calls;
static unsigned key,value;
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t)
{assert(t);return valid?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1FaceState get_field_face_state(int p,int pos){assert(p==1&&pos==2);return face;}
int tf1_host_monster_rule(Tf1EffectContext *c,int p,int pos,unsigned k,unsigned cls,unsigned v)
{assert(c&&p==1&&pos==2&&k==key&&cls==2&&v==value);++calls;return accept;}
int main(void)
{
 void *m=mmap(0,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);
 const unsigned keys[]={4811,5355,6347,5550};Tf1EffectContext c={.card_id=4348};Tf1FieldIdentity t={4008,7,1,2};int rule;
 assert(m!=MAP_FAILED&&(uintptr_t)m<=UINT32_MAX);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)m;
 *(unsigned *)((char *)m+0x111C5C)=23;
 for(rule=0;rule<TF1_MONSTER_RULE_COUNT;++rule){
  key=keys[rule];value=rule==TF1_MONSTER_DRAGON_TYPE?23:0;
  assert(effect_apply_monster_rule_until_end_turn(&c,&t,rule)==TF1_STATUS_OK);
 }
 assert(calls==4);face=TF1_FACE_STATE_DOWN;
 assert(effect_apply_monster_rule_until_end_turn(&c,&t,0)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==4);face=TF1_FACE_STATE_UP;
 valid=0;assert(effect_apply_monster_rule_until_end_turn(&c,&t,0)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==4);valid=1;
 key=4811;value=0;accept=0;assert(effect_apply_monster_rule_until_end_turn(&c,&t,0)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==5);
 *(unsigned *)((char *)m+0x111C5C)=0;
 assert(effect_apply_monster_rule_until_end_turn(&c,&t,TF1_MONSTER_DRAGON_TYPE)==TF1_STATUS_TARGET_UNAVAILABLE&&calls==5);
 assert(effect_apply_monster_rule_until_end_turn(&c,&t,TF1_MONSTER_RULE_COUNT)==TF1_STATUS_INVALID_ARGUMENT&&calls==5);
 munmap(m,0x120000);return 0;
}
