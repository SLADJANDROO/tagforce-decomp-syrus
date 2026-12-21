#include "tf1_field_roles.h"
#include "tf1_engine.h"
static int valid(const Tf1FieldRolePlan *p)
{unsigned i;if(!p||!p->count||p->count>5)return 0;for(i=0;i<p->count;++i)if(!p->role[i])return 0;return 1;}
int tf1_field_roles_available(const Tf1FieldRolePlan *p,Tf1EffectContext *c)
{unsigned i;int player,pos,found;if(!c||!valid(p))return 0;for(i=0;i<p->count;++i){found=0;for(player=0;player<2;++player)for(pos=0;pos<11;++pos)if(p->role[i](c,player,pos))found=1;if(!found)return 0;}return 1;}
int tf1_field_role_accept(const Tf1FieldRolePlan *p,Tf1EffectContext *c,int player,int pos)
{return c&&valid(p)&&c->cardref_count<p->count&&player>=0&&player<2&&pos>=0&&pos<11&&p->role[c->cardref_count](c,player,pos);}
Tf1Status tf1_get_field_role(const Tf1FieldRolePlan *p,Tf1EffectContext *c,unsigned i,Tf1Target *out)
{Tf1Status s;if(!c||!out||!valid(p)||i>=p->count||c->cardref_count!=p->count||c->operand_count!=p->count)return TF1_STATUS_INVALID_ARGUMENT;
 s=get_selected_target(c,i,out);if(s!=TF1_STATUS_OK)return s;
 return out->player<2&&out->position<11&&p->role[i](c,out->player,out->position)?TF1_STATUS_OK:TF1_STATUS_TARGET_UNAVAILABLE;}
int tf1_select_field_roles(const Tf1FieldRolePlan *p,Tf1EffectContext *c,Tf1EffectContext *previous)
{unsigned before;int result;
 if(!c||!valid(p)||!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x10CF9Cu||c->cardref_count>p->count||c->operand_count!=c->cardref_count)return -1;
 before=c->cardref_count;if(before==p->count)return 1;
 result=select_target(c,previous);if(result!=1)return result;
 if(c->cardref_count!=before+1||c->operand_count!=c->cardref_count)return -1;
 if(c->cardref_count==p->count)return 1;
 *(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF98u)=0;
 return 0;
}
