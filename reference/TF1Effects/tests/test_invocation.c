#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_invocation.h"
#include "tf1_chain.h"
volatile uint32_t g_tf1_duel_text_addr;
static Tf1EffectContext chain[16];static int chain_count=2;static unsigned current_zone=TF1_ZONE_GRAVEYARD,receipt_index;static int redirect_second;
int get_active_chain_count(void){return chain_count;}
const Tf1EffectContext *get_active_chain_context(unsigned i){return i<(unsigned)chain_count?chain+i:NULL;}
Tf1Status get_selected_off_field_card_in_zone(Tf1EffectContext *c,unsigned i,Tf1OffFieldZone z,Tf1OffFieldCard *out)
{assert(c&&i==0&&z==TF1_ZONE_HAND);*out=(Tf1OffFieldCard){.card_id=5648,.identity=33,.player=0,.zone=TF1_ZONE_HAND};return TF1_STATUS_OK;}
uint32_t tf1_host_receipt_resolve(unsigned serial){assert(serial==33||serial==35);if(serial==35)return (1u<<16)|((redirect_second?TF1_ZONE_BANISHED:current_zone)<<8);return (receipt_index<<16)|(current_zone<<8);}
int get_off_field_zone_count(int p,Tf1OffFieldZone z){assert(!p&&z==current_zone);return 3;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *t){return t&&t->serial==33?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
int main(void)
{
 void *mem=mmap((void *)0x09000000,0x120000,PROT_READ|PROT_WRITE,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);
 Tf1EffectContext copy;void *one,*two,*out;Tf1MoveReceipt receipt;unsigned i;
 assert(mem!=MAP_FAILED);g_tf1_duel_text_addr=(uintptr_t)mem;
 chain[0]=(Tf1EffectContext){.card_id=4349,.runtime_flags=33<<6};chain[1]=chain[0];
 assert(tf1_invocation_begin(chain,32,&one)==TF1_STATUS_OK);memset(one,0xA5,32);
 assert(tf1_invocation_begin(chain+1,32,&two)==TF1_STATUS_OK&&one!=two);memset(two,0x5A,32);
 copy=chain[0];assert(tf1_invocation_get(&copy,32,&out)==TF1_STATUS_OK&&out==one&&*(unsigned char *)out==0xA5);
 copy.card_id++;assert(tf1_invocation_get(&copy,32,&out)==TF1_STATUS_TARGET_UNAVAILABLE);
 copy=chain[0];tf1_invocation_end(chain);assert(tf1_invocation_get(&copy,32,&out)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(tf1_invocation_get(chain+1,32,&out)==TF1_STATUS_OK&&out==two&&*(unsigned char *)out==0x5A);
 for(i=0;i<200;++i){assert(tf1_invocation_begin(chain,32,&out)==TF1_STATUS_OK);memset(out,7,32);}
 assert(tf1_invocation_get(chain+1,32,&out)==TF1_STATUS_OK&&out==two&&*(unsigned char *)out==0x5A);
 tf1_invocation_reset();assert(tf1_invocation_get(chain+1,32,&out)==TF1_STATUS_TARGET_UNAVAILABLE);
 assert(tf1_move_receipt_capture(chain,0,TF1_ZONE_HAND,&receipt)==TF1_STATUS_OK);
 *(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET)=5648u|(1u<<13)|(16u<<22);
 assert(tf1_move_receipt_observe(&receipt,TF1_ZONE_GRAVEYARD)==TF1_STATUS_OK);
 current_zone=TF1_ZONE_BANISHED;assert(tf1_move_receipt_observe(&receipt,TF1_ZONE_GRAVEYARD)==TF1_STATUS_TARGET_UNAVAILABLE);current_zone=TF1_ZONE_GRAVEYARD;
 *(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET)=5648u|(1u<<13)|(17u<<22);
 assert(tf1_move_receipt_observe(&receipt,TF1_ZONE_GRAVEYARD)==TF1_STATUS_TARGET_UNAVAILABLE);
 {
  Tf1MoveReceipt field, pair[2];Tf1OffFieldZone zones[2]={TF1_ZONE_GRAVEYARD,TF1_ZONE_GRAVEYARD};unsigned observed=99;
  Tf1FieldIdentity t={.card_id=5648,.serial=33};
  assert(tf1_move_receipt_capture_field(&t,0,&field)==TF1_STATUS_OK&&field.source_zone==0&&field.serial==33);
  pair[0]=field;pair[1]=field;
  assert(tf1_move_receipts_observe(pair,zones,2,&observed)==TF1_STATUS_INVALID_ARGUMENT&&observed==99);
  assert(tf1_move_receipts_observe(pair,zones,1,&observed)==TF1_STATUS_TARGET_UNAVAILABLE&&observed==0);
  *(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET)=5648u|(1u<<13)|(16u<<22);
  assert(tf1_move_receipts_observe(pair,zones,1,&observed)==TF1_STATUS_OK&&observed==1);
  pair[1].serial=35;
  assert(tf1_move_receipts_observe(pair,zones,2,&observed)==TF1_STATUS_TARGET_UNAVAILABLE&&observed==1);
  *(uint32_t *)(uintptr_t)(g_tf1_duel_text_addr+TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET+4)=5648u|(1u<<13)|(17u<<22);
  assert(tf1_move_receipts_observe(pair,zones,2,&observed)==TF1_STATUS_OK&&observed==3);
  redirect_second=1;assert(tf1_move_receipts_observe(pair,zones,2,&observed)==TF1_STATUS_TARGET_UNAVAILABLE&&observed==1);
 }
 receipt_index=4;assert(tf1_move_receipt_observe(&receipt,TF1_ZONE_GRAVEYARD)==TF1_STATUS_TARGET_UNAVAILABLE);
 munmap(mem,0x120000);return 0;
}
