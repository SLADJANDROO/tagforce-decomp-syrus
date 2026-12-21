#include <assert.h>
#include <string.h>
#include "tf1_monster_tools.h"
#include "../probes/backend_expansion/provider.h"
volatile uint32_t g_tf1_duel_text_addr=0x09000000;
static Tf1FieldIdentity cards[5]={{5649,11,0,0},{5648,22,0,1}};
static int counters[5]={0,2},face[5]={1,1},stale;
static int paid_pos=-1;
int get_effect_controller(const Tf1EffectContext *c){assert(c);return 0;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out)
{if(p||pos<0||pos>=5||!cards[pos].card_id)return TF1_STATUS_TARGET_UNAVAILABLE;*out=cards[pos];return TF1_STATUS_OK;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t)
{return !stale&&t->player==0&&t->position<5&&!memcmp(t,&cards[t->position],sizeof *t)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1FaceState get_field_face_state(int p,int pos){assert(!p&&pos<5);return face[pos];}
int get_native_counter_count(int p,int pos){assert(!p&&pos<5);return counters[pos];}
void tf1_host_source_counter_cost(int p,int pos,int delta)
{assert(!p&&pos<5&&delta<0);paid_pos=pos;counters[pos]+=delta;}
void tf1_host_source_release_cost(int p,int pos){(void)p;(void)pos;assert(0);}
int tf1_host_source_release_gate(int a,int p,int pos){(void)a;(void)p;(void)pos;return 0;}
int tf1_secondary_get_source(const Tf1SecondaryContext *c,Tf1SecondarySource *out)
{*out=*(const Tf1SecondarySource *)(const void *)c;return TF1_SECONDARY_OK;}
int main(void)
{
 Tf1EffectContext c={.card_id=5649};Tf1FieldIdentity t={0};Tf1SecondarySource policy={5649,11,0,0};
 assert(backend_find_counter_donor(0,cards,&t)&&t.card_id==5648&&t.serial==22&&t.position==1);
 assert(mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));
 assert(cost_pay_field_counters(&c,&t,1,0)==1&&counters[1]==1&&!counters[0]&&paid_pos==1);
 paid_pos=-1;face[1]=0;
 assert(!backend_find_counter_donor(0,cards,&t)&&cost_pay_field_counters(&c,&cards[1],1,0)==-1&&paid_pos==-1);face[1]=1;
 counters[1]=0;counters[0]=3;
 assert(!backend_find_counter_donor(0,cards,&t));
 assert(!mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));
 counters[1]=2;t=cards[1];t.serial++;
 assert(cost_pay_field_counters(&c,&t,1,0)==-1&&counters[1]==2&&paid_pos==-1);
 stale=1;assert(!backend_find_counter_donor(0,cards,&t));stale=0;
 policy.serial++;assert(!mixed_monster_policies[1].policy((Tf1SecondaryContext *)(void *)&policy,0));
 return 0;
}
