#define _GNU_SOURCE
#include <assert.h>
#include <sys/mman.h>
#include "tf1_modes.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned calls,last_mask;
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1;}
void tf1_host_mode_menu(unsigned prompt,unsigned a,unsigned b,unsigned c,unsigned d,unsigned mask){assert(prompt==0x103&&a==0x1D3&&b==0x1D4&&c==0x1D5&&!d);++calls;last_mask=mask;}
int main(void){void *mem=mmap(NULL,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_32BIT,-1,0);Tf1EffectContext c={.card_id=4347};Tf1ModeMenu m={3,{0x1D3,0x1D4,0x1D5}};Tf1InputResult r;unsigned *phase,*result,*cpu;assert(mem!=MAP_FAILED&&(uintptr_t)mem<=UINT32_MAX-0x120000);g_tf1_duel_text_addr=(uint32_t)(uintptr_t)mem;phase=(unsigned *)((char *)mem+0x10CF88);result=(unsigned *)((char *)mem+0x111CB4);cpu=(unsigned *)((char *)mem+0x10C088);
 *phase=0x80;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,2,&r)==TF1_STATUS_OK&&!r.ready&&r.next_phase==0x7F&&last_mask==7&&calls==1);
 *phase=0x7F;*result=1;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,2,&r)==TF1_STATUS_OK&&!r.ready&&r.next_phase==0x7E&&last_mask==5&&calls==2);
 assert(tf1_resolve_distinct_mode_choices(&c,&m,7,2,&r)==TF1_STATUS_TARGET_UNAVAILABLE); /* same phase cannot consume twice */
 *phase=0x7E;*result=1;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,2,&r)==TF1_STATUS_TARGET_UNAVAILABLE); /* disabled duplicate */
 *result=2;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,2,&r)==TF1_STATUS_OK&&r.ready&&r.value==6&&!c.operand[4]);
 assert(tf1_resolve_distinct_mode_choices(&c,&m,7,2,&r)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(tf1_resolve_distinct_mode_choices(&c,&m,1,2,&r)==TF1_STATUS_INVALID_ARGUMENT);
 *phase=0x80;*cpu=1;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,3,&r)==TF1_STATUS_OK&&*result==0);*phase=0x7F;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,3,&r)==TF1_STATUS_OK&&*result==1);*phase=0x7E;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,3,&r)==TF1_STATUS_OK&&*result==2);*phase=0x7D;assert(tf1_resolve_distinct_mode_choices(&c,&m,7,3,&r)==TF1_STATUS_OK&&r.ready&&r.value==7&&calls==2);
 munmap(mem,0x120000);return 0;}
