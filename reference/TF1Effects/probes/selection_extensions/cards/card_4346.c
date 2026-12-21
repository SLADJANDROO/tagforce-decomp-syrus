#include "tf1_card_program.h"
#include <pspkernel.h>
static const Tf1CardFilter filter={.flags=TF1_CARD_FILTER_MONSTER};
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_GRAVEYARD,&filter,NULL,0u,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *ctx,int query){return tf1_card_check_selection(&targets,ctx,query,NULL)&&condition_has_off_field_candidates(ctx,1u)?2:0;}
static int select_cards(Tf1EffectContext *ctx,Tf1EffectContext *prev){return select_off_field_cards_with_cardinality(ctx,prev,TF1_SELECT_UP_TO,2u);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *prev)
{(void)prev;sceKernelPrintf("[TF1M] upTo2 persisted refs=%u operands=%u\n",ctx->cardref_count,ctx->operand_count);
 unsigned count=ctx->operand_count;
 if(count>2)return 0;
 for(unsigned i=0;i<count;++i){(void)effect_move_selected_to_hand(ctx,i,TF1_ZONE_GRAVEYARD);}
 return 0;}
TF1_CARD_PROGRAM(4346,revive,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={revive};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(revive)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4346,"Goblin Secret Remedy: up to two own Graveyard monsters to Hand",programs,routes);
