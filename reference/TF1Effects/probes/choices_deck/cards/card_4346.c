#include "tf1_card_program.h"
#include "tf1_deck_tools.h"
enum {targets_mode=TF1_SPELL_OFFFIELD_SELECTION};
static const Tf1CardSelection targets={.kind=TF1_SPELL_OFFFIELD_SELECTION,.zone=TF1_ZONE_DECK,.accept_any=1u,.deck_prefix=3u};
static int conditions(Tf1EffectContext *c,int q){(void)q;return get_off_field_zone_count(get_effect_controller(c),TF1_ZONE_DECK)>=3?2:0;}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;return tf1_resolve_reorder_top_deck(c,3);}
TF1_CARD_PROGRAM(4346,order,TF1_CARD_ORIGINAL_GROUP_4346,targets,conditions,NULL,NULL,resolve);
static const Tf1Effect programs[]={order};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(order)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4346,"Goblin Secret Remedy: reorder top three own Deck cards",programs,routes);
