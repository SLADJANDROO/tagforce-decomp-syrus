#include <assert.h>
#include "tf1_control.h"
volatile uint32_t g_tf1_duel_text_addr;
static int controller, full, allowed=1, stale_on_gate;
static unsigned calls,expected_class=1;
static Tf1Status validity=TF1_STATUS_OK;
int get_effect_controller(const Tf1EffectContext *ctx){assert(ctx);return controller;}
uint16_t get_field_card_id(int player,int pos){assert(player==controller && pos<5);return full?4008:0;}
Tf1Status tf1_capture_field_identity(int p,int pos,Tf1FieldIdentity *out)
{if(p<0||p>1||pos<0||pos>=5)return TF1_STATUS_INVALID_ARGUMENT;*out=(Tf1FieldIdentity){4008,9,p,pos};return validity;}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *target){assert(target);return validity;}
int tf1_host_control_gate(int p,int pos){assert(p==1-controller && pos==2);if(stale_on_gate)validity=TF1_STATUS_TARGET_UNAVAILABLE;return allowed;}
void tf1_host_control_record(int p,int pos,unsigned key,unsigned cls,unsigned value)
{assert(p==1-controller && pos==2 && key==4817 && cls==expected_class && value==(unsigned)controller);++calls;}
int main(void)
{
 Tf1EffectContext ctx={0};Tf1FieldIdentity t={4008,9,1,2};
 assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_ENGINE_UNAVAILABLE);
 g_tf1_duel_text_addr=0x09000000;
 assert(condition_can_take_control(&ctx,1,2));
 assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_OK && calls==1);
 expected_class=5;assert(effect_request_persistent_control(&ctx,&t)==TF1_STATUS_OK && calls==2);expected_class=1;calls=1;
 full=1;assert(!condition_can_take_control(&ctx,1,2));assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_TARGET_UNAVAILABLE);full=0;
 allowed=0;assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_TARGET_UNAVAILABLE);allowed=1;
 stale_on_gate=1;assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_TARGET_UNAVAILABLE && calls==1);
 stale_on_gate=0;validity=TF1_STATUS_OK;controller=1;t.player=0;
 assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_OK && calls==2);
 t.player=1;assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_TARGET_UNAVAILABLE);
 t.position=5;assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_INVALID_ARGUMENT);
 assert(effect_request_temporary_control(0,&t)==TF1_STATUS_INVALID_ARGUMENT);
 g_tf1_duel_text_addr=UINT32_MAX;t.position=2;
 assert(effect_request_temporary_control(&ctx,&t)==TF1_STATUS_ENGINE_UNAVAILABLE && calls==2);
 return 0;
}
