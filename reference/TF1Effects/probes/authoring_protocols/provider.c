#include "provider.h"
#include "tf1_monster_tools.h"
static int magician(Tf1SecondaryContext *c,int argument)
{Tf1SecondarySource s;Tf1FieldIdentity live;(void)argument;
 return tf1_secondary_get_source(c,&s)==TF1_SECONDARY_OK&&s.location<5&&(s.card_id==5648||s.card_id==5649)&&
 tf1_capture_field_identity(s.player,s.location,&live)==TF1_STATUS_OK&&live.card_id==s.card_id&&live.serial==s.serial&&
 condition_can_pay_field_counter_cost(&live,s.player,1,0);}
const Tf1SecondaryOverride mixed_monster_policies[2]={{5648,6,0,magician},{5649,6,0,magician}};
static Tf1Status continuous(const Tf1StatFormulaInput *in,const void *params,Tf1StatDelta *out)
{(void)in;(void)params;*out=(Tf1StatDelta){450,0};return TF1_STATUS_OK;}
static Tf1Status equipment(const Tf1StatFormulaInput *in,const void *params,Tf1StatDelta *out)
{(void)in;(void)params;*out=(Tf1StatDelta){0,650};return TF1_STATUS_OK;}
static const Tf1StatFormulaProvider providers[]={{5648,TF1_STAT_SOURCE_CONTINUOUS,continuous,NULL},{5649,TF1_STAT_SOURCE_EQUIPMENT,equipment,NULL}};
const Tf1StatFormulaPlan authoring_probe_formula_plan={providers,2};
