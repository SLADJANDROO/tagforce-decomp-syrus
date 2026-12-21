#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <sys/mman.h>
#include "tf1_card_program.h"
#include "tf1_modes.h"
#include "tf1_field_roles.h"
#include "tf1_invocation.h"
#include "tf1_position.h"
#include "tf1_field_set.h"
#include "tf1_control.h"
extern const Tf1Card tf1_card_4347;
volatile uint32_t g_tf1_duel_text_addr;
static unsigned desired,position_calls,released,controlled;static int arrives=1;static Tf1MoveReceipt memory;
int get_effect_controller(const Tf1EffectContext *c){assert(c);return 0;}
int get_effect_opponent(const Tf1EffectContext *c){assert(c);return 1;}
Tf1FaceState get_field_face_state(int p,int pos){return ((!p&&!pos)||(p==1&&pos==1))?TF1_FACE_STATE_UP:TF1_FACE_STATE_DOWN;}
int condition_is_targetable_monster(Tf1EffectContext *c,int p,int pos){(void)c;return get_field_face_state(p,pos)==TF1_FACE_STATE_UP;}
int condition_can_take_control(Tf1EffectContext *c,int p,int pos){assert(c);return p==1&&pos==1;}
int condition_can_release_field_identity(Tf1EffectContext *c,const Tf1FieldIdentity *t){assert(c);return t&&!t->player&&!t->position;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *t){if(get_field_face_state(p,pos)!=TF1_FACE_STATE_UP)return TF1_STATUS_TARGET_UNAVAILABLE;*t=(Tf1FieldIdentity){4008,(uint16_t)(33+p),(uint8_t)p,(uint8_t)pos};return TF1_STATUS_OK;}
int tf1_spell_accept_field_candidate(const Tf1SpellSelection *s,Tf1EffectContext *c,int p,int pos){return s->field_gate(c,p,pos);}
void tf1_host_mode_menu(unsigned prompt,unsigned a,unsigned b,unsigned cc,unsigned d,unsigned mask){assert(prompt==0x103&&a==TF1_MODE_CHANGE_POSITION&&b==TF1_MODE_RELEASE_TAKE_CONTROL&&!cc&&!d&&mask==3);*(unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4)=desired;}
int select_target(Tf1EffectContext *c,Tf1EffectContext *p){unsigned i=c->cardref_count;(void)p;assert(i<2);assert(tf1_card_4347.effects[0].accept_candidate.target.accept_candidate(c,i,i));++c->operand_count;++c->cardref_count;return 1;}
Tf1Status get_selected_target(Tf1EffectContext *c,unsigned i,Tf1Target *t){assert(c&&i<c->cardref_count);*t=(Tf1Target){.player=(uint8_t)i,.position=(uint8_t)i};return TF1_STATUS_OK;}
Tf1Status get_revalidated_target(Tf1EffectContext *c,unsigned i,Tf1Target *t){return get_selected_target(c,i,t);}
int condition_effect_is_negated(const Tf1EffectContext *c){assert(c);return 0;}
int tf1_authoring_resolution_phase(void){return *(unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88);}
int get_monster_battle_state(int p,int pos){assert(!p&&!pos);return 0;}
Tf1Status effect_set_faceup_battle_position(Tf1EffectContext *c,const Tf1FieldIdentity *t,int attack){assert(c&&t&&!attack);++position_calls;return TF1_STATUS_OK;}
Tf1Status tf1_invocation_begin(Tf1EffectContext *c,unsigned n,void **out){assert(n==sizeof memory);c->operand[4]=1;*out=&memory;return TF1_STATUS_OK;}
Tf1Status tf1_invocation_get(Tf1EffectContext *c,unsigned n,void **out){assert(n==sizeof memory&&c->operand[4]);*out=&memory;return TF1_STATUS_OK;}
void tf1_invocation_end(Tf1EffectContext *c){c->operand[4]=0;}
Tf1Status tf1_move_receipt_capture_field(const Tf1FieldIdentity *t,int expected,Tf1MoveReceipt *out){assert(t&&!expected);*out=(Tf1MoveReceipt){t->card_id,t->serial,0,0};return TF1_STATUS_OK;}
Tf1Status effect_release_monster_set(Tf1EffectContext *c,const Tf1FieldIdentity *t,unsigned n,uint32_t *out){assert(c&&t&&n==1&&!t->player);++released;*out=1;return TF1_STATUS_OK;}
Tf1Status tf1_move_receipt_observe(const Tf1MoveReceipt *r,Tf1OffFieldZone z){assert(r->serial==33&&z==TF1_ZONE_GRAVEYARD);return arrives?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
Tf1Status effect_request_temporary_control(Tf1EffectContext *c,const Tf1FieldIdentity *t){assert(c&&t->player==1);++controlled;return TF1_STATUS_OK;}
static void set(unsigned offset,unsigned v){*(unsigned *)(uintptr_t)(g_tf1_duel_text_addr+offset)=v;}
int main(void)
{void *mem=mmap((void *)0x09000000,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);assert(mem!=MAP_FAILED);g_tf1_duel_text_addr=(uintptr_t)mem;
 const Tf1Effect *fx=tf1_card_4347.effects;
 for(desired=0;desired<2;++desired){Tf1EffectContext c={.card_id=4347};set(0x10CF94,0);assert(fx->check_feasibility.target.check_feasibility(&c,0)==2);
 assert(fx->prepare_cost.target.prepare_cost(&c,0)==0);assert(fx->prepare_cost.target.prepare_cost(&c,0)==0);assert(fx->prepare_cost.target.prepare_cost(&c,0)==1);
 assert(fx->select_operands.target.select_operands(&c,0)==(desired?0:1));if(desired)assert(fx->select_operands.target.select_operands(&c,0)==1);
 assert(c.cardref_count==desired+1);set(0x10CF88,0x80);assert(fx->resolve.target.resolve(&c,0)==(desired?0x7F:0));
 if(desired){assert(released==1&&!controlled);set(0x10CF88,0x7F);arrives=0;assert(!fx->resolve.target.resolve(&c,0)&&!controlled);c.operand[4]=1;arrives=1;assert(!fx->resolve.target.resolve(&c,0)&&controlled==1);}}
 assert(position_calls==1);munmap(mem,0x120000);return 0;}
