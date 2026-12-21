#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_invocation.h"
#include "tf1_hand.h"
#include "tf1_authoring_protocols.h"
TF1_CARD_TARGETS_OFFFIELD(targets,TF1_ZONE_HAND,NULL,NULL,1,0,TF1_SPECIAL_SUMMON_STANDARD_EFFECT);
static int conditions(Tf1EffectContext *c,int q){return tf1_card_check_selection(&targets,c,q,NULL);}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_card_select_cards(&targets,c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{
 Tf1MoveReceipt *receipt;void *storage;unsigned phase;(void)p;
 if(condition_effect_is_negated(c)){tf1_invocation_end(c);return 0;}
 phase=tf1_authoring_resolution_phase();
 if(phase==0x80){
  if(tf1_invocation_begin(c,sizeof *receipt,&storage)!=TF1_STATUS_OK)return 0;
  receipt=storage;
  if(tf1_move_receipt_capture(c,0,TF1_ZONE_HAND,receipt)!=TF1_STATUS_OK||effect_send_selected_hand_to_graveyard(c,0)!=TF1_STATUS_OK){tf1_invocation_end(c);return 0;}
  return 0x7F;
 }
 if(phase==0x7F&&tf1_invocation_get(c,sizeof *receipt,&storage)==TF1_STATUS_OK){receipt=storage;
  if(tf1_move_receipt_observe(receipt,TF1_ZONE_GRAVEYARD)==TF1_STATUS_OK)(void)effect_draw(c,1);}
 tf1_invocation_end(c);return 0;
}
TF1_CARD_PROGRAM(4349,probe,TF1_CARD_ORIGINAL_GROUP_4349,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
static const Tf1CardCandidateRoute routes[]={TF1_CARD_CANDIDATE_ROUTE(probe)};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(4349,"Sparks: invocation-owned receipt; send Hand copy to GY, draw only after observed arrival",programs,routes);
