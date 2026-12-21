#include "tf1_card_program.h"
#include <pspkernel.h>
static const Tf1CardFilter filter={.flags=TF1_CARD_FILTER_MONSTER};
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_GRAVEYARD,&filter,NULL,0u,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *ctx,int query){return tf1_card_check_selection(&targets,ctx,query,NULL)&&condition_has_off_field_candidates(ctx,2u)?2:0;}
static int select_cards(Tf1EffectContext *ctx,Tf1EffectContext *prev){return select_off_field_cards_with_cardinality(ctx,prev,TF1_SELECT_EXACT,2u);}
static int resolve(Tf1EffectContext *ctx,Tf1EffectContext *prev)
{(void)prev;sceKernelPrintf("[TF1M] exact2 persisted refs=%u operands=%u\n",ctx->cardref_count,ctx->operand_count);
 if(ctx->operand_count<2)return 0;
 (void)effect_move_selected_to_hand(ctx,0u,TF1_ZONE_GRAVEYARD);
 (void)effect_move_selected_to_hand(ctx,1u,TF1_ZONE_GRAVEYARD);return 0;}
TF1_CARD_PROGRAM(4345,revive,TF1_CARD_ORIGINAL_GROUP_4345,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={revive};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(revive)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4345,"Red Medicine: exactly two own Graveyard monsters to Hand",programs,routes);
