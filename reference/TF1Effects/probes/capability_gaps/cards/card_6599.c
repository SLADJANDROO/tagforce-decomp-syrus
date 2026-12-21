#include "tf1_card_program.h"
#include "tf1_chain.h"
#include "tf1_authoring_protocols.h"
#include "tf1_hand.h"
#include "tf1_invocation.h"
#include "tf1_deck_tools.h"
static int gate(Tf1EffectContext *c,int p,int pos)
{return p==get_effect_controller(c)&&pos<5&&pos!=(int)((c->source_event>>1)&31u)&&get_field_face_state(p,pos)==TF1_FACE_STATE_UP&&condition_is_targetable_monster(c,p,pos);}
TF1_CARD_TARGETS_FIELD(targets,gate,NULL,NULL);
static int conditions(Tf1EffectContext *c,int q)
{int p=get_effect_controller(c),pos;(void)q;if(get_off_field_zone_count(p,TF1_ZONE_HAND)<=0)return 0;for(pos=0;pos<5;++pos)if(gate(c,p,pos))return 2;return 0;}
static int select_cards(Tf1EffectContext *c,Tf1EffectContext *p){return tf1_select_field_then_off_field(c,p);}
static int resolve(Tf1EffectContext *c,Tf1EffectContext *p)
{Tf1Target selected;Tf1FieldIdentity field;Tf1OffFieldCard hand;void *memory;Tf1MoveReceipt *receipts;unsigned observed;
 static const Tf1OffFieldZone destinations[2]={TF1_ZONE_GRAVEYARD,TF1_ZONE_GRAVEYARD};(void)p;
 if(condition_effect_is_negated(c)||c->cardref_count!=2){tf1_invocation_end(c);return 0;}
 if(tf1_authoring_resolution_phase()==0x80){
 if(get_revalidated_target(c,0,&selected)!=TF1_STATUS_OK||tf1_capture_field_identity(selected.player,selected.position,&field)!=TF1_STATUS_OK||get_selected_off_field_card_in_zone(c,1,TF1_ZONE_HAND,&hand)!=TF1_STATUS_OK||tf1_invocation_begin(c,2*sizeof *receipts,&memory)!=TF1_STATUS_OK)return 0;
 receipts=memory;
 if(tf1_move_receipt_capture_field(&field,get_effect_controller(c),receipts)!=TF1_STATUS_OK||tf1_move_receipt_capture(c,1,TF1_ZONE_HAND,receipts+1)!=TF1_STATUS_OK){tf1_invocation_end(c);return 0;}
 (void)effect_send_selected_hand_to_graveyard(c,1);(void)effect_send_to_graveyard(c,selected);return 0x7F;}
 if(tf1_authoring_resolution_phase()==0x7F&&tf1_invocation_get(c,2*sizeof *receipts,&memory)==TF1_STATUS_OK&&tf1_move_receipts_observe(memory,destinations,2,&observed)==TF1_STATUS_OK)(void)effect_draw(c,1);
 tf1_invocation_end(c);return 0;}
static void enumerate(int p,uint32_t id,uint32_t parameter){(void)parameter;if(id==6599)(void)candidates_add_from_zone(p,TF1_ZONE_HAND,NULL);}
TF1_CARD_PROGRAM(6599,probe,TF1_CARD_ORIGINAL_GROUP_6599,targets,conditions,NULL,select_cards,resolve);
static const Tf1Effect programs[]={probe};
static const Tf1CardCandidateRoute routes[]={{TF1_CARD_ORIGINAL_GROUP_6599,enumerate}};
TF1_CARD_REGISTER_PROGRAMS_WITH_ROUTES(6599,"Chainsaw: heterogeneous two-receipt ALL arrival gate; partial arrival earns no draw",programs,routes);
