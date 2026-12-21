#include "provider.h"
#include "tf1_monster_tools.h"
#include "tf1_composition_tools.h"
/* Replace only the original Skilled Magicians' Deck-candidate secondary gate.
 * The real scanner context stays opaque and is never cast to EffectContext. */
static int magician_policy(Tf1SecondaryContext *c,int argument)
{
 Tf1SecondarySource source;Tf1FieldIdentity live;unsigned n;int release;
 (void)argument;
 if(tf1_secondary_get_source(c,&source)!=TF1_SECONDARY_OK||source.location>=5||
    (source.card_id!=5648&&source.card_id!=5649)||
    tf1_capture_field_identity(source.player,source.location,&live)!=TF1_STATUS_OK||
    live.card_id!=source.card_id||live.serial!=source.serial)return 0;
 n=source.card_id==5648?tf1_count_faceup_monsters(source.player):1u;
 if(!n)n=1;
 if(n>3)n=3;
 release=0;
 return condition_can_pay_field_counter_cost(&live,(int)source.player,n,release);
}
const Tf1SecondaryOverride mixed_monster_policies[2]={
 {5648,6,0,magician_policy},{5649,6,0,magician_policy}
};
