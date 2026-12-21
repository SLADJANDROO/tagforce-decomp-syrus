#include <assert.h>
#include "tf1_card_program.h"
#include "tf1_monster_tools.h"
#include "tf1_stats.h"
#include "../probes/custom_composition/provider.h"
extern const Tf1Card tf1_card_5648;
static unsigned own_monsters=2,counters=3,paid,attack_bonus,defense_bonus;
int get_effect_controller(const Tf1EffectContext *c){(void)c;return 0;}
uint16_t get_field_card_id(int p,int pos){unsigned rank;assert(!p&&pos>=0&&pos<5);if(pos==2)return 5648;rank=(unsigned)(pos<2?pos:pos-1);return rank<own_monsters-1?4008:0;}
int condition_can_pay_source_counters(Tf1EffectContext *c,unsigned n,int release){assert(c&&!release);return n<=counters;}
int cost_pay_source_counters(Tf1EffectContext *c,unsigned n,int release){assert(c&&!release);if(n>counters)return -1;counters-=n;paid=n;return 1;}
int condition_effect_is_negated(const Tf1EffectContext *c){assert(c);return 0;}
int condition_is_targetable_monster(Tf1EffectContext *c,int p,int pos){assert(c);return !p&&!pos;}
Tf1FaceState get_field_face_state(int p,int pos){assert(!p&&pos>=0&&pos<5);return TF1_FACE_STATE_UP;}
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *s,Tf1EffectContext *c,int p,int pos){return s->field_gate(c,p,pos);}
int tf1_spell_select_cards(const Tf1SpellSelection *s,Tf1EffectContext *c,Tf1EffectContext *previous){assert(s&&c&&!previous);c->cardref_count=c->operand_count=1;return 1;}
Tf1Status get_revalidated_target(Tf1EffectContext *c,unsigned i,Tf1Target *out){assert(c&&!i);out->player=0;out->position=0;return TF1_STATUS_OK;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out){assert(!p);*out=(Tf1FieldIdentity){pos==2?5648:4008,pos==2?42:12,0,(uint8_t)pos};return TF1_STATUS_OK;}
Tf1Status effect_modify_stats_until_end_turn(Tf1EffectContext *c,const Tf1FieldIdentity *t,Tf1Stat stat,int n){assert(c&&t->serial==12);if(stat==TF1_STAT_ATTACK)attack_bonus=(unsigned)n;else defense_bonus=(unsigned)n;return TF1_STATUS_OK;}
int tf1_secondary_get_source(const Tf1SecondaryContext *c,Tf1SecondarySource *out){*out=*(const Tf1SecondarySource *)(const void *)c;return TF1_SECONDARY_OK;}
int condition_can_pay_field_counter_cost(const Tf1FieldIdentity *s,int actor,unsigned n,int release){assert(s&&!actor&&!release);return n<=counters;}
int main(void)
{
 Tf1EffectContext c={.card_id=5648};const Tf1Effect *fx=&tf1_card_5648.effects[0];Tf1SecondarySource source={5648,42,0,2};
 assert(mixed_monster_policies[0].policy((Tf1SecondaryContext *)(void *)&source,0));
 assert(fx->check_feasibility.target.check_feasibility(&c,0)==2);
 assert(fx->prepare_cost.target.prepare_cost(&c,NULL)==1&&paid==2&&counters==1);
 assert(fx->select_operands.target.select_operands(&c,NULL)==1);
 own_monsters=3;assert(!mixed_monster_policies[0].policy((Tf1SecondaryContext *)(void *)&source,0));
 assert(fx->resolve.target.resolve(&c,NULL)==0&&attack_bonus==300&&defense_bonus==500&&!c.operand[4]);
 attack_bonus=defense_bonus=0;assert(!fx->resolve.target.resolve(&c,NULL)&&!attack_bonus&&!defense_bonus);
 counters=3;own_monsters=5;assert(mixed_monster_policies[0].policy((Tf1SecondaryContext *)(void *)&source,0));
 assert(fx->prepare_cost.target.prepare_cost(&c,NULL)==1&&paid==3&&!counters);
 assert(!fx->check_feasibility.target.check_feasibility(&c,0));return 0;
}
