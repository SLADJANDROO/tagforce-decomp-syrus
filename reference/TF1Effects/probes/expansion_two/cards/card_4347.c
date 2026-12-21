#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_expansion_tools.h"
#include "tf1_extended_tools.h"
#include "tf1_deck_tools.h"
TF1_CARD_TARGETS_NONE(targets);

static int resolve(Tf1EffectContext *c,Tf1EffectContext *p){(void)p;if(condition_effect_is_negated(c))return 0;return tf1_resolve_declare_and_search(c);}
TF1_CARD_PROGRAM(4347,declare_name,TF1_CARD_ORIGINAL_GROUP_4347,targets,NULL,NULL,NULL,resolve);
static const Tf1Effect programs[]={declare_name};
TF1_CARD_REGISTER_PROGRAMS(4347,"Soul of the Pure: declare name search first matching own Deck copy",programs);
