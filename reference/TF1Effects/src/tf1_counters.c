#include "tf1_counters.h"
#include "tf1_engine.h"
Tf1Status effect_change_native_counters(Tf1EffectContext *ctx,const Tf1FieldIdentity *target,int delta)
{
 typedef void (*Command)(unsigned,unsigned,unsigned,unsigned);
 Command command; Tf1Status status;
 if(!ctx||!target||target->player>1||target->position>=5||!delta||delta<-32768||delta>32767)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0xCD700u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 status=tf1_revalidate_field_identity(target);if(status!=TF1_STATUS_OK)return status;
 if(get_field_face_state(target->player,target->position)!=TF1_FACE_STATE_UP)return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 {extern void tf1_host_counter_command(unsigned,unsigned,unsigned,unsigned);command=tf1_host_counter_command;}
#else
 command=(Command)tf1_engine_address(0xCD700u);
#endif
 command(0x3cu|((unsigned)target->player<<15),target->position,(unsigned)delta&0xffffu,0);
 return TF1_STATUS_OK;
}

int get_native_counter_capacity(uint16_t id)
{
 typedef int (*Capacity)(unsigned);Capacity capacity;
 if(!id||!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0xFC1F8u)return -1;
#ifdef TF1_HOST_TEST
 {extern int tf1_host_counter_capacity(unsigned);capacity=tf1_host_counter_capacity;}
#else
 capacity=(Capacity)tf1_engine_address(0xFC1F8u);
#endif
 return capacity(id);
}
int get_native_counter_count(int player,int position)
{
 uintptr_t address;
 if(player<0||player>1||position<0||position>=5||!g_tf1_duel_text_addr
    ||g_tf1_duel_text_addr>UINT32_MAX-0x110000u)return -1;
 address=tf1_engine_address(0x10E4ECu)+(unsigned)player*0xFACu+0x30u+(unsigned)position*0x14u+12u;
 return *(const volatile int *)address;
}

int condition_can_transfer_native_counters(const Tf1FieldIdentity *from,const Tf1FieldIdentity *to,unsigned n)
{
 int have,used,capacity;
 if(!from||!to||!n||n>32767||from->player>1||to->player>1||from->position>=5||to->position>=5||
    (from->player==to->player&&from->position==to->position)||
    tf1_revalidate_field_identity(from)!=TF1_STATUS_OK||tf1_revalidate_field_identity(to)!=TF1_STATUS_OK||
    get_field_face_state(from->player,from->position)!=TF1_FACE_STATE_UP||get_field_face_state(to->player,to->position)!=TF1_FACE_STATE_UP)return 0;
 have=get_native_counter_count(from->player,from->position);used=get_native_counter_count(to->player,to->position);
 capacity=get_native_counter_capacity(to->card_id);
 return have>=(int)n&&used>=0&&capacity>=used&&(unsigned)(capacity-used)>=n;
}
Tf1Status effect_transfer_native_counters(Tf1EffectContext *c,const Tf1FieldIdentity *from,const Tf1FieldIdentity *to,unsigned n)
{
 Tf1Status s;
 if(!c||!from||!to||!n||n>32767)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x112910u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 if(!condition_can_transfer_native_counters(from,to,n))return TF1_STATUS_TARGET_UNAVAILABLE;
 s=effect_change_native_counters(c,from,-(int)n);if(s!=TF1_STATUS_OK)return s;
 return effect_change_native_counters(c,to,(int)n);
}
