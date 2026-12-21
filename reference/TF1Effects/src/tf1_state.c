#include "tf1_state.h"
#include "tf1_engine.h"
Tf1Status tf1_read_effective_monster_state(const Tf1FieldIdentity *t,Tf1EffectiveMonsterState *out)
{
 typedef void (*Calculate)(int,int,int *);Calculate calculate;
 int native[11]={0};Tf1EffectiveMonsterState value;Tf1Status s;
 if(!t||!out||t->player>1||t->position>=5)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x112910u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 s=tf1_revalidate_field_identity(t);if(s!=TF1_STATUS_OK)return s;
 if(get_field_face_state(t->player,t->position)!=TF1_FACE_STATE_UP)return TF1_STATUS_TARGET_UNAVAILABLE;
#ifdef TF1_HOST_TEST
 extern void tf1_host_calculate_monster(int,int,int *);calculate=tf1_host_calculate_monster;
#else
 calculate=(Calculate)tf1_engine_address(0xEB5A8u);
#endif
 calculate(t->player,t->position,native);
 s=tf1_revalidate_field_identity(t);if(s!=TF1_STATUS_OK)return s;
 if(get_field_face_state(t->player,t->position)!=TF1_FACE_STATE_UP)return TF1_STATUS_TARGET_UNAVAILABLE;
 if(!native[0]||native[5]<0||native[6]<0)return TF1_STATUS_TARGET_UNAVAILABLE;
 value.attack=native[5];value.defense=native[6];value.level=native[4];value.type=native[1];value.attribute=native[2];
 *out=value;return TF1_STATUS_OK;
}
