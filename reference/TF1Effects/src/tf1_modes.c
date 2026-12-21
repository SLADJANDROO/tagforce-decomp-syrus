#include "tf1_modes.h"
#include "tf1_engine.h"
static int valid(const Tf1ModeMenu *m)
{unsigned i;if(!m||m->count<2||m->count>4)return 0;for(i=0;i<m->count;++i)if(!m->label[i]||m->label[i]>8191)return 0;return 1;}
int tf1_get_chosen_mode(const Tf1EffectContext *c,const Tf1ModeMenu *m)
{return c&&valid(m)&&c->operand_count<=2&&c->cardref_count<=2&&(c->operand[3]&0xFFF0u)==0x4D00u&&c->operand[2]>=1&&c->operand[2]<=m->count&&(c->operand[3]&(1u<<(c->operand[2]-1u)))?(int)c->operand[2]-1:-1;}
int tf1_prepare_mode_choice(Tf1EffectContext *c,const Tf1ModeMenu *m,unsigned mask)
{
 typedef void (*Menu)(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);
 volatile unsigned *phase,*result;const volatile unsigned *control;Menu menu;int player;unsigned i;
 if(!c||!valid(m)||c->operand_count>2||c->cardref_count>2||!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x111CB8u)return -1;
 player=get_effect_controller(c);if(player<0||player>1)return -1;
 phase=(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF94u);
 result=(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u);
 control=(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10C088u+4u*player);
 if(*phase==0){
  if(!mask||(mask&~((1u<<m->count)-1)))return -1;
  c->operand[2]=0;c->operand[3]=(uint16_t)(0x4D00u|mask);
  if(*control==1){for(i=0;i<m->count;++i)if(mask&(1u<<i))break;*result=i;}
  else{
#ifdef TF1_HOST_TEST
   extern void tf1_host_mode_menu(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);menu=tf1_host_mode_menu;
#else
   menu=(Menu)tf1_engine_address(0x459CCu);
#endif
   menu(0x103u,m->label[0],m->label[1],m->count>2?m->label[2]:0,m->count>3?m->label[3]:0,mask);
  }
  *phase=1;return 0;
 }
 if(*phase==1){unsigned chosen=*result;mask=c->operand[3]&15u;
  if((c->operand[3]&0xFFF0u)!=0x4D00u)return -1;
  if(chosen>=m->count||!(mask&(1u<<chosen)))return -1;
  c->operand[2]=(uint16_t)(chosen+1u);*phase=2;return 0;}
 if(*phase==2)return tf1_get_chosen_mode(c,m)>=0?1:-1;
 return -1;
}

int tf1_resolve_mode_choice(Tf1EffectContext *c,const Tf1ModeMenu *m,unsigned mask)
{
 typedef void (*Menu)(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);
 unsigned phase,chosen,i;volatile unsigned *result;Menu menu;int p;
 if(!c||!valid(m)||c->operand_count>2||c->cardref_count>2||!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x111CB8u)return -1;
 p=get_effect_controller(c);if(p<0||p>1)return -1;
 phase=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 result=(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u);
 if(phase==0x80){
  if(!mask||(mask&~((1u<<m->count)-1)))return -1;
  c->operand[2]=0;c->operand[3]=(uint16_t)(0x4D00u|mask);
  if(*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10C088u+4u*p)==1){for(i=0;i<m->count;++i)if(mask&(1u<<i))break;*result=i;}
  else{
#ifdef TF1_HOST_TEST
   extern void tf1_host_mode_menu(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);menu=tf1_host_mode_menu;
#else
   menu=(Menu)tf1_engine_address(0x459CCu);
#endif
   menu(0x103u,m->label[0],m->label[1],m->count>2?m->label[2]:0,m->count>3?m->label[3]:0,mask);
  }
  return 0;
 }
 if(phase!=0x7F||(c->operand[3]&0xFFF0u)!=0x4D00u)return -1;
 chosen=*result;mask=c->operand[3]&15u;
 if(chosen>=m->count||!(mask&(1u<<chosen)))return -1;
 c->operand[2]=(uint16_t)(chosen+1u);return 1;
}

static unsigned mode_bits(unsigned mask){unsigned n=0;for(;mask;mask>>=1)n+=mask&1u;return n;}
static void distinct_prompt(int player,const Tf1ModeMenu *m,unsigned mask)
{
 typedef void (*Menu)(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);Menu menu;
 volatile unsigned *r=(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u);
 if(*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10C088u+4u*player)==1){unsigned i;for(i=0;i<m->count;++i)if(mask&(1u<<i))break;*r=i;return;}
#ifdef TF1_HOST_TEST
 extern void tf1_host_mode_menu(unsigned,unsigned,unsigned,unsigned,unsigned,unsigned);menu=tf1_host_mode_menu;
#else
 menu=(Menu)tf1_engine_address(0x459CCu);
#endif
 menu(0x103u,m->label[0],m->label[1],m->count>2?m->label[2]:0,m->count>3?m->label[3]:0,mask);
}
Tf1Status tf1_resolve_distinct_mode_choices(Tf1EffectContext *c,const Tf1ModeMenu *m,unsigned enabled,unsigned required,Tf1InputResult *out)
{
 unsigned phase,chosen,picked,n,available;int p;Tf1InputResult r={0};
 if(!c||!out||!valid(m)||required<1||required>m->count||!enabled||(enabled&~((1u<<m->count)-1u))||mode_bits(enabled)<required||c->operand_count>2||c->cardref_count>2)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x111CB8u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 p=get_effect_controller(c);if(p<0||p>1)return TF1_STATUS_INVALID_ARGUMENT;
 phase=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 if(phase==0x80){c->operand[3]=(uint16_t)enabled;c->operand[4]=0x5B00;distinct_prompt(p,m,enabled);r.next_phase=0x7F;*out=r;return TF1_STATUS_OK;}
 if((c->operand[4]&0xFFF0u)!=0x5B00u||c->operand[3]!=enabled)return TF1_STATUS_TARGET_UNAVAILABLE;
 picked=c->operand[4]&15u;n=mode_bits(picked);
 if(n>=required||phase!=0x7Fu-n)return TF1_STATUS_TARGET_UNAVAILABLE;
 chosen=*(volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u);
 available=enabled&~picked;
 if(chosen>=m->count||!(available&(1u<<chosen)))return TF1_STATUS_TARGET_UNAVAILABLE;
 picked|=1u<<chosen;c->operand[4]=(uint16_t)(0x5B00u|picked);
 if(++n==required){c->operand[3]=c->operand[4]=0;r.ready=1;r.value=picked;}
 else {distinct_prompt(p,m,enabled&~picked);r.next_phase=phase-1u;}
 *out=r;return TF1_STATUS_OK;
}

#include "tf1_authoring_protocols.h"
Tf1Status tf1_resolve_ordered_modes(Tf1EffectContext *c,const Tf1ModeMenu *m,unsigned enabled,unsigned required,int repeat,Tf1OrderedModes *out)
{
 unsigned phase,choice,n,picked,signature,available;int player;Tf1OrderedModes result={0};
 if(!c||!out||!valid(m)||!required||required>4||(repeat!=0&&repeat!=1)||!enabled||
 (enabled&~((1u<<m->count)-1u))||(!repeat&&mode_bits(enabled)<required)||c->operand_count>2||c->cardref_count>2)return TF1_STATUS_INVALID_ARGUMENT;
 if(!g_tf1_duel_text_addr||g_tf1_duel_text_addr>UINT32_MAX-0x111CB8u)return TF1_STATUS_ENGINE_UNAVAILABLE;
 player=get_effect_controller(c);if(player<0||player>1)return TF1_STATUS_INVALID_ARGUMENT;
 phase=*(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x10CF88u);
 signature=enabled|(required<<4)|((unsigned)repeat<<7);
 if(phase==0x80){c->operand[2]=0;c->operand[3]=signature;c->operand[4]=0x5D00;distinct_prompt(player,m,enabled);result.next_phase=0x7F;*out=result;return TF1_STATUS_OK;}
 if((c->operand[4]&0xFF00u)!=0x5D00u||c->operand[3]!=signature)return TF1_STATUS_TARGET_UNAVAILABLE;
 n=c->operand[4]&15u;picked=(c->operand[4]>>4)&15u;
 if(n>=required||phase!=0x7Fu-n)return TF1_STATUS_TARGET_UNAVAILABLE;
 choice=*(const volatile unsigned *)(uintptr_t)(g_tf1_duel_text_addr+0x111CB4u);
 available=repeat?enabled:enabled&~picked;
 if(choice>=m->count||!(available&(1u<<choice)))return TF1_STATUS_TARGET_UNAVAILABLE;
 c->operand[2]|=(uint16_t)(choice<<(2*n));picked|=1u<<choice;++n;
 if(n==required){result.ready=1;result.count=n;result.packed=c->operand[2];c->operand[2]=c->operand[3]=c->operand[4]=0;}
 else {c->operand[4]=(uint16_t)(0x5D00|(picked<<4)|n);distinct_prompt(player,m,repeat?enabled:enabled&~picked);result.next_phase=phase-1;}
 *out=result;return TF1_STATUS_OK;
}
