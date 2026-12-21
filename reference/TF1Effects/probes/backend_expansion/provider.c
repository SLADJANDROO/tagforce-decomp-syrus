#include "provider.h"
#include "tf1_monster_tools.h"
#include "tf1_composition_tools.h"
/* Replace only the original Skilled Magicians' Deck-candidate secondary gate.
 * The real scanner context stays opaque and is never cast to EffectContext. */
int backend_find_counter_donor(int actor,const Tf1FieldIdentity *excluded,Tf1FieldIdentity *out)
{
 int pos;if(actor<0||actor>1||!excluded||!out)return 0;
 for(pos=0;pos<5;++pos){Tf1FieldIdentity t;
  if(tf1_capture_field_identity(actor,pos,&t)==TF1_STATUS_OK&&
     !(t.player==excluded->player&&t.position==excluded->position)&&
     condition_can_pay_field_counter_cost(&t,actor,1,0)){*out=t;return 1;}
 }
 return 0;
}
static int magician_policy(Tf1SecondaryContext *c,int argument)
{
 Tf1SecondarySource source;Tf1FieldIdentity live,donor;
 (void)argument;
 if(tf1_secondary_get_source(c,&source)!=TF1_SECONDARY_OK||source.location>=5||
    (source.card_id!=5648&&source.card_id!=5649)||
    tf1_capture_field_identity(source.player,source.location,&live)!=TF1_STATUS_OK||
    live.card_id!=source.card_id||live.serial!=source.serial)return 0;
 return source.card_id==5649?backend_find_counter_donor(source.player,&live,&donor):
  condition_can_pay_field_counter_cost(&live,(int)source.player,1,0);
}
const Tf1SecondaryOverride mixed_monster_policies[2]={
 {5648,6,0,magician_policy},{5649,6,0,magician_policy}
};
