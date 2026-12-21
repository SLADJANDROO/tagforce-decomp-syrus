#include "constants.h"
/* Host-only contract tests of explicit Lua selection -> native slot1/4 -> CardRef. */
#include "tf1_lua_engine.h"
#include "tf1_lua_native.h"
#include "tf1_registry.h"
#include "tf1_api.h"
#include "tf1_relations.h"
#include "tf1_dynamic_cards.h"
#include "tf1_fusion_trigger_probe.h"
#include "tf1_normal_trigger_probe.h"
#include "tf1_multi_trigger_probe.h"
#include "tf1_flip_trigger_probe.h"
#include "tf1_standby_trigger_probe.h"
#include "tf1_end_phase_trigger_probe.h"
#include "tf1_normal_observe.h"
#include "tf1_card_manifest.h"
#include <assert.h>
#include <pthread.h>
#include <stdio.h>
#include <string.h>
#include <unistd.h>
void tf1_ftp_bridge(void) {}
void tf1_ntp_bridge(void) {} /* Host-only stub for production MIPS bridge. */
void tf1_flp_bridge(void) {}
void tf1_stb_bridge(void) {}
void tf1_end_bridge(void) {}
volatile uint32_t g_tf1_duel_text_addr=0; /* host-only native collector address */
static volatile int active;
static uint32_t original_module_mock[0x120000/4];
static pthread_t worker_thread;
static int lp[2]={5000,3500};
static uint16_t field_serial=321;
static int simulate_identity_field=0;
static Tf1FieldIdentity identity_field[2][11];
static unsigned native_collector_calls,native_observer_requests,native_observer_accepted;
static unsigned native_special_original_calls;
static int monster_atk=2500;
static int monster_face_up=1;
static uint16_t selected_serial;
static unsigned destroyed, bounced, native_calls, pays;
static int allow_native=1;
static void *worker(void *arg) { (void)arg;while(active) {tf1_lua_runtime_worker_tick();usleep(1000);}return NULL; }
int tf1_lua_collect_monster_snapshot(Tf1EffectContext *c,Tf1LuaRuntimeSnapshot *s) {
    Tf1LuaMonsterSnapshot *m; (void)c;
    /* A vacant board must be genuinely vacant in the Lua snapshot. */
    if (!field_serial) {s->monster_count=0;return 1;}
    s->monster_count=1; m=&s->monsters[0];
    m->player=(uint8_t)s->opponent;m->position=0;m->serial=field_serial;
    m->face_up=(uint8_t)monster_face_up;m->available=1;m->id=777;m->atk=monster_atk;m->def=1800;
    return 1;
}
Tf1Status tf1_capture_field_identity(int player,int position,Tf1FieldIdentity *out) {
    if(simulate_identity_field) {
        if(!out || player<0 || player>1 || position<0 || position>=11 ||
           !identity_field[player][position].card_id)return TF1_STATUS_TARGET_UNAVAILABLE;
        *out=identity_field[player][position];return TF1_STATUS_OK;
    }
    if (!out || player!=1 || position!=0 || !field_serial) return TF1_STATUS_TARGET_UNAVAILABLE;
    memset(out,0,sizeof(*out));out->serial=field_serial;out->card_id=777;out->player=1;out->position=0;
    return TF1_STATUS_OK;
}
uint16_t get_field_card_id(int p,int pos) {
    if(simulate_identity_field) return (p>=0&&p<=1&&pos>=0&&pos<11) ? identity_field[p][pos].card_id : 0;
    return p==1 && pos==0 && field_serial ? 777u : 0u;
}
static int hide_position_subject,covered_position_subject,public_chain_source,covered_battle_buffer;
Tf1FaceState get_field_face_state(int p,int pos) {
    if(simulate_identity_field && pos>=5 && !(public_chain_source && p==1 && pos==5) && get_field_card_id(p,pos)) return TF1_FACE_STATE_DOWN;
    if(covered_battle_buffer && p==1 && pos==2) return TF1_FACE_STATE_DOWN;
    if(covered_position_subject && p==1 && pos==4) return TF1_FACE_STATE_DOWN;
    if(hide_position_subject && p==1 && pos==4) return TF1_FACE_STATE_UNKNOWN;
    return get_field_card_id(p,pos) ? TF1_FACE_STATE_UP : TF1_FACE_STATE_UNKNOWN;
}
Tf1Status tf1_capture_effect_source_identity(const Tf1EffectContext *c,Tf1FieldIdentity *out) {
    unsigned player=(unsigned)c->source_event&1u, pos=(c->source_event>>1)&31u;
    if(tf1_capture_field_identity((int)player,(int)pos,out)!=TF1_STATUS_OK)return TF1_STATUS_TARGET_UNAVAILABLE;
    return out->card_id==c->card_id && out->serial==((c->runtime_flags>>6)&511u)
        ? TF1_STATUS_OK : TF1_STATUS_TARGET_UNAVAILABLE;
}
static void observer_original(int p,int pos) {(void)p;(void)pos;native_collector_calls++;}
static unsigned attack_publications,attack_native_code,attack_native_payload;
static void publish_attack(unsigned code,uint32_t payload) {
    ++attack_publications;
    attack_native_code=code;
    attack_native_payload=payload;
}
static unsigned set_calls;
static void original_set(unsigned player,unsigned slot,const uint32_t *descriptor,unsigned face) {
    ++set_calls;
    if(face) return;
    identity_field[player][slot]=(Tf1FieldIdentity){.card_id=*descriptor&0x1FFFu,
        .serial=(((*descriptor>>22)&255u)<<1)|((*descriptor>>13)&1u),.player=player,.position=slot};
}
static unsigned reveal_updates;
static void original_reveal_update(unsigned player,unsigned slot,unsigned update,unsigned face) {
    assert(player==1u && slot==4u && update==19u && face<=1u);
    ++reveal_updates;
}
static unsigned placement_calls,placement_mode;
static uint32_t *graveyard_state(unsigned player) {
    return (uint32_t *)((uintptr_t)original_module_mock+TF1_DUEL_PLAYER_STATE_OFFSET+
                       player*TF1_DUEL_PLAYER_STATE_STRIDE);
}
static unsigned damage_calls,damage_delta,expected_damage_code;
static void original_damage_consumer(void) {
    ++damage_calls;
    lp[1]-=damage_delta;
}
static unsigned gain_calls,gain_delta;
static void original_gain_consumer(void) {
    ++gain_calls;
    lp[1]+=gain_delta;
}
static unsigned position_calls,position_mode;
static uint16_t *position_word(void) {
    return (uint16_t *)((uintptr_t)graveyard_state(1u)+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+
                        4u*TF1_DUEL_FIELD_CARD_STRIDE+6u);
}
static void original_position_consumer(void) {
    ++position_calls;
    if(position_mode) *position_word()^=1u;
    if(position_mode==3u) covered_position_subject=1;
    if(position_mode==4u) covered_position_subject=0;
    if(position_mode==2u) ++identity_field[1][4].serial;
}
static void place_in_graveyard(const uint32_t *descriptor) {
    ++placement_calls;
    assert(descriptor);
    unsigned player=(*descriptor>>13)&1u;
    if(!placement_mode) return;
    uint32_t *state=graveyard_state(player);
    unsigned index=state[TF1_DUEL_GRAVEYARD_COUNT_OFFSET/4]++;
    state[TF1_DUEL_GRAVEYARD_ARRAY_OFFSET/4+index]=*descriptor^(placement_mode==2u ? (1u<<22) : 0u);
}
static unsigned draw_calls,draw_suppressed;
static void draw_into_hand(unsigned player) {
    ++draw_calls;
    uint32_t *state=graveyard_state(player);
    if(!state[TF1_DUEL_DECK_COUNT_OFFSET/4] || draw_suppressed) return;
    --state[TF1_DUEL_DECK_COUNT_OFFSET/4];
    unsigned index=state[TF1_DUEL_HAND_COUNT_OFFSET/4]++;
    state[TF1_DUEL_HAND_ARRAY_OFFSET/4+index]=state[TF1_DUEL_DECK_ARRAY_OFFSET/4];
}
static unsigned hand_calls;
static void move_to_hand(unsigned player,const uint32_t *descriptor) {
    ++hand_calls;
    if(!*descriptor) return;
    uint32_t *state=graveyard_state(player);
    unsigned index=state[TF1_DUEL_HAND_COUNT_OFFSET/4]++;
    state[TF1_DUEL_HAND_ARRAY_OFFSET/4+index]=*descriptor;
}
static unsigned relation_calls,relation_mode,expected_relation_class;
static void original_relation_consumer(void) {
    ++relation_calls;
    uint32_t *active=(uint32_t*)((uintptr_t)original_module_mock+0x10D8CCu);
    if(relation_mode) *active=0;
    if(relation_mode==2) ++identity_field[1][4].serial;
    if(relation_mode==1) {
        uint16_t *head=(uint16_t *)((char*)graveyard_state(1u)+0x3Au+4u*TF1_DUEL_FIELD_CARD_STRIDE);
        uint16_t *pool=(uint16_t *)((char*)graveyard_state(0u)+0x276Cu);
        *head=1u;
        pool[4]=0x100u;
        pool[5]=(uint16_t)expected_relation_class;
        pool[7]=0u;
    }
}
static unsigned banish_calls,banish_visible;
static int banished_visibility(unsigned player,unsigned zone,unsigned index) {
    assert(player==1u && zone==15u && index<2u);
    return (int)banish_visible;
}
static void move_to_banished(const uint32_t *descriptor,unsigned aux) {
    ++banish_calls;
    assert(!aux);
    if(!*descriptor) return;
    uint32_t *state=graveyard_state((*descriptor>>13)&1u);
    unsigned index=state[TF1_DUEL_BANISHED_COUNT_OFFSET/4]++;
    state[TF1_DUEL_BANISHED_ARRAY_OFFSET/4+index]=*descriptor;
}
static int special_result_step(void) {
    return tf1_onp_dispatch_special(tf1_observe_request_event(8,777,1,0),333,0x1234u);
}
static unsigned chain_selector_calls;
static void *chain_state(unsigned offset) {
    return (void*)((uintptr_t)original_module_mock+offset);
}
static int chain_selector(void) {
    ++chain_selector_calls;
    ++*(uint32_t*)chain_state(0x10CE64u);
    return 1;
}
static int chain_selector_reject(void) {
    ++chain_selector_calls;
    --*(uint32_t*)chain_state(0x10CE60u);
    return 1;
}
static unsigned chain_resolver_calls;
static int chain_resolver_result=0x7E;
static int chain_resolver(Tf1EffectContext *current,Tf1EffectContext *previous) {
    assert(current);
    ++chain_resolver_calls;
    if(previous) previous->runtime_flags|=14u;
    return chain_resolver_result;
}
static int ancestor_chain_resolver(Tf1EffectContext *current,Tf1EffectContext *previous) {
    assert(current && previous==current-1);
    (previous-current->event_payload)->runtime_flags|=14u;
    return 0x7E;
}
static unsigned original_battle_reveal_calls,original_forced_calls,original_proxy_calls;
static unsigned spell_trap_match_mode;
static int original_spell_trap_matcher(uint32_t request,uint32_t serial) {
    uint32_t *count=chain_state(0x10CE70u);
    Tf1EffectContext *pending=chain_state(0x10C9E0u);
    if(spell_trap_match_mode) {
        pending[*count]=(Tf1EffectContext){
            .card_id=(uint16_t)request,
            .source_event=(request>>31)|(((request>>16)&31u)<<1)|(((request>>21)&3u)<<12)|
                          (spell_trap_match_mode==3u ? (0x23u<<6) : 0u),
            .runtime_flags=(serial+(spell_trap_match_mode==2u))<<6
        };
        ++*count;
    }
    return 27;
}
static int original_paired_spell_trap_matcher(uint32_t request,uint32_t serial,
                                              const Tf1EffectContext *source) {
    uint32_t *depth=chain_state(0x10CE60u);
    Tf1EffectContext *active=chain_state(0x10CCE0u);
    assert(source==active || source==active+1);
    if(spell_trap_match_mode) {
        active[*depth]=(Tf1EffectContext){
            .card_id=(uint16_t)request,
            .source_event=(request>>31)|(((request>>16)&31u)<<1),
            .runtime_flags=serial<<6
        };
        ++*depth;
    }
    return 28;
}
static int chain_read_length;
static unsigned chain_received_command,chain_replaces_identity,chain_negates_previous;
static int chain_read(void *buffer) {
    assert(buffer==chain_state(0x10C6D0u));
    *(uint16_t*)buffer=(uint16_t)chain_received_command;
    return chain_read_length;
}
static int chain_receive(void) {
    assert(tf1_onp_test_chain_read(chain_state(0x10C6D0u))==chain_read_length);
    if(chain_replaces_identity) {
        Tf1EffectContext *link=chain_state(0x10CCE0u);
        link->runtime_flags^=1u<<6;
    }
    if(chain_negates_previous) {
        Tf1EffectContext *previous=chain_state(0x10CCE0u);
        previous->runtime_flags|=2u;
    }
    *(uint32_t*)chain_state(0x10CF88u)=0u;
    return 1;
}
static unsigned attack_negated_mode,attack_negated_calls;
static void attack_negated_consumer(void) {
    ++attack_negated_calls;
    if(attack_negated_mode!=1u) *(uint32_t*)chain_state(0x10D8CCu)=0u;
    if(attack_negated_mode==2u) ++identity_field[1][2].serial;
}
static unsigned battle_buffer_mode;
static void battle_buffer_consumer(void) {
    if(!battle_buffer_mode) return;
    *(uint32_t*)chain_state(0x10C678u)=6310u|((battle_buffer_mode==1u ? 129u : 130u)<<22);
    *(uint32_t*)chain_state(0x10D8CCu)=0u;
    identity_field[1][2]=(Tf1FieldIdentity){0};
}
static unsigned battle_return_mode,battle_return_serial,battle_return_source_player=1u;
static uint32_t battle_return_lookup(unsigned serial) {
    assert(serial==battle_return_serial);
    return 0xFFFF1100u|battle_return_source_player;
}
static void battle_return_consumer(void) {
    if(!battle_return_mode) return;
    *(uint32_t*)chain_state(0x10C664u)=0u;
    *(uint32_t*)chain_state(0x10D8D0u)=1u;
    identity_field[1][2]=(Tf1FieldIdentity){
        .card_id=battle_return_source_player ? 6310u : 6311u,
        .serial=battle_return_mode==1u ? battle_return_serial : (battle_return_serial^2u),.player=1,.position=2};
}
static int original_forced_queue(uint32_t request,uint32_t serial) {
    assert(request==0xC405159Fu && (serial==55u || serial==56u));
    ++original_forced_calls;
    return 17;
}
static void original_control_consumer(void) {
    uint32_t *phase=chain_state(0x10D8D0u);
    if(*phase==0u) {
        *phase=1u;
        return;
    }
    if(*phase!=1u) return;
    *phase=2u;
    *(uint32_t*)chain_state(0x10D8CCu)=0;
    identity_field[0][3]=identity_field[1][4];
    identity_field[0][3].player=0;
    identity_field[0][3].position=3;
    identity_field[1][4]=(Tf1FieldIdentity){0};
}
static void original_exchange_consumer(void) {
    if(*(uint32_t*)chain_state(0x10D8D0u)!=2u) return;
    identity_field[0][3]=(Tf1FieldIdentity){.card_id=6310,.serial=77,.player=0,.position=3};
    identity_field[1][4]=(Tf1FieldIdentity){.card_id=6310,.serial=42,.player=1,.position=4};
    *(uint32_t*)chain_state(0x10D8CCu)=0;
}
static unsigned deck_arrival_route,deck_arrival_mode;
static void deck_arrival_append(unsigned player,const uint32_t *descriptor) {
    assert(player==1u);
    uintptr_t state=(uintptr_t)original_module_mock+TF1_DUEL_PLAYER_STATE_OFFSET+
                    player*TF1_DUEL_PLAYER_STATE_STRIDE;
    unsigned fusion=deck_arrival_route==2u || (deck_arrival_route>=4u && deck_arrival_route<=5u);
    uint32_t *count=(uint32_t*)(state+(fusion ? TF1_DUEL_FUSION_DECK_COUNT_OFFSET : TF1_DUEL_DECK_COUNT_OFFSET));
    uint32_t *cards=(uint32_t*)(state+(fusion ? TF1_DUEL_FUSION_DECK_ARRAY_OFFSET : TF1_DUEL_DECK_ARRAY_OFFSET));
    if(!deck_arrival_mode) return;
    unsigned position=(deck_arrival_route==0u || deck_arrival_route==3u || deck_arrival_route==6u) ? 0u : *count;
    cards[position]=*descriptor^(deck_arrival_mode==2u ? 1u<<22 : 0u);
    ++*count;
}
static void hand_visibility_consumer(void) {
    uint32_t *phase=chain_state(0x10D8D0u);
    uint16_t *packet=chain_state(0x10D0C0u);
    uint32_t *status=chain_state(0x10E4ECu+0xFACu+0x11Cu);
    if(*phase!=0u || packet[1]>1u) return;
    *status=(*status&~2u)|(packet[1]<<1);
    *phase=1u;
}
static unsigned hand_shuffle_calls;
static int hand_shuffle_result;
static int hand_shuffle_consumer(unsigned player) {
    assert(player==1u);
    ++hand_shuffle_calls;
    return hand_shuffle_result;
}
static unsigned turn_advance_mode;
static void turn_advance_consumer(void) {
    *(uint32_t*)chain_state(0x111C60u)^=1u;
    *(uint32_t*)chain_state(0x111C64u)+=turn_advance_mode;
}
static unsigned next_duel_phase;
static void battle_phase_consumer(void) {
    *(uint32_t*)chain_state(0x111C6Cu)=next_duel_phase;
}
static unsigned battle_skip_mode;
static int battle_skip_consumer(unsigned player) {
    assert(player==1u);
    *(uint32_t*)chain_state(0x111C9Cu)=battle_skip_mode ? 13u : 1u;
    *(uint32_t*)chain_state(0x111CA4u)=battle_skip_mode;
    return 0;
}
static int valkyrion_finish_materials(void) {
    *(uint8_t*)chain_state(0x10D0BAu)=0x40u;
    *(uint8_t*)chain_state(0x10D0BBu)=4u;
    *(uint8_t*)chain_state(0x10D0BCu)=0u;
    return 1;
}
static int spell_summon_submit_action(void) {
    *(uint8_t*)chain_state(0x10D0BAu)=0x40u;
    *(uint8_t*)chain_state(0x10D0BBu)=3u;
    *(uint8_t*)chain_state(0x10D0BCu)=0u;
    return 17;
}
static int valkyrion_publish_result(void) {
    tf1_onp_test_monster_set(8u,(1u<<9)|333u);
    *(uint8_t*)chain_state(0x10D0BAu)=0u;
    return 1;
}
static int chimeratech_special_step(void) {
    uint32_t request=tf1_observe_request_event(8u,6734u,1u,0u);
    assert(tf1_onp_dispatch_special(request,333u,0x1834Du)==1);
    return 0;
}
static int chimeratech_result_tick(void) {
    assert(tf1_onp_test_special_result_step(chimeratech_special_step)==0);
    assert(native_observer_requests==0);
    return valkyrion_publish_result();
}
static unsigned fusion_material_mode,fusion_material_calls;
static void consume_fusion_materials(void) {
    ++fusion_material_calls;
    if(fusion_material_mode==0u) return;
    *(uint32_t*)chain_state(0x10D8D0u)=2u;
    if(fusion_material_mode==2u)
        ((uint16_t*)chain_state(0x10D0C0u))[2]^=1u;
}
static unsigned copied_result,copied_calls;
static int copied_spell_resolver(Tf1EffectContext *current,Tf1EffectContext *previous) {
    assert(current->card_id==4844u && previous->card_id==4844u);
    ++copied_calls;
    return (int)copied_result;
}
static int observer_queue(uint32_t request,uint32_t owner_serial,uint32_t actor_payload) {
    Tf1EffectContext c={0};
    unsigned id=request&0xffffu,owner=(request>>31)&1u,pos=(request>>16)&31u;
    unsigned actor_id,actor_p,actor_serial;
    {unsigned code=(request>>25)&63u;
     assert(code==TF1_NATIVE_EVENT_HAND_VISIBILITY_CHANGED || code==TF1_NATIVE_EVENT_DESTRUCTION_REQUESTED || code==TF1_NATIVE_EVENT_ATTACK_NEGATED || tf1_lua_native_is_phase_transition_event(code) || code==0x33u || tf1_lua_native_is_hidden_zone_change(code) || code==6u || code==7u || code==8u || code==0x12u || code==0x14u || code==0x16u || code==0x1Bu || code==0x1Cu || code==0x19u || code==0x0Bu || code==0x0Cu || code==0x0Fu || code==0x10u || code==0x11u || code==0x17u || code==0x0Au || code==0x1Au || code==0x1Du || code==0x1Eu || code==0x18u || code==0x13u || code==0x0Du || code==0x0Eu || code==0x24u || code==0x2Au || code==0x2Bu || code==0x2Cu || code==0x2Du || code==0x2Eu || code==0x29u || code==0x23u || code==0x22u || code==0x15u || code==0x28u || code==9u || code==1u || code==3u || code==4u || tf1_lua_native_is_chain_link_event(code) || tf1_lua_native_is_summon_attempt(code));
     if(code==0x12u || code==0x14u || code==0x16u || code==0x1Bu) assert(attack_publications && attack_native_code==code);
     assert(code==0x23u && actor_payload==0u ? (request&0x00400000u)!=0 : (request&0x00200000u)!=0);
     if(code==0x23u && actor_payload==0u) {
         assert(request==0xC64E1567u);
         ++original_proxy_calls;
         return owner_serial==258u;
     }
     if(code==0x15u && actor_payload==0u) {
         ++original_battle_reveal_calls;
         return 1;
     }
     if(code==8u && !tf1_observe_unpack(tf1_observe_summon_subject(code,actor_payload),NULL,NULL,NULL)) {
         if(id==6734u) {
             assert(actor_payload==0x1834Du && owner_serial==333u);
             ++native_special_original_calls;return 1;
         }
         if(id==777u) {
             assert(actor_payload==0x1234u && owner_serial==333u);
             ++native_special_original_calls;return 1;
         }
         if(id==6313u && actor_payload==0x1234u) {
             Tf1EffectContext own={0};
             own.card_id=6313u;
             own.source_event=(uint16_t)((1u<<12)|(8u<<6)|owner|(pos<<1));
             own.runtime_flags=(uint16_t)(owner_serial<<6);
             assert(tf1_mtp_check(&own,0)==1);
             assert(tf1_mtp_resolve(&own,NULL)==0);
             ++native_special_original_calls;return 1;
         }
         return 0; /* original native queue may reject invalid payloads */
     }
    }
    uint32_t identity_payload=((request>>25 & 63u)==0x1Bu || (request>>25 & 63u)==TF1_NATIVE_EVENT_DESTRUCTION_REQUESTED) ? tf1_observe_departure_subject(actor_payload) : tf1_observe_summon_subject((request>>25)&63u,actor_payload);
    identity_payload=tf1_observe_hand_subject((request>>25)&63u,identity_payload);
    if((request>>25 & 63u)==0x2Eu) {
        assert(!!(identity_payload&TF1_OBSERVE_PUBLIC_BATTLE_BUFFER)==!covered_battle_buffer);
        identity_payload&=~TF1_OBSERVE_PUBLIC_BATTLE_BUFFER;
        if(!covered_battle_buffer) assert(tf1_observe_unpack(identity_payload,NULL,NULL,NULL));
        else if(owner==0u) assert(identity_payload==tf1_observe_player_only(1u));
    }
    if((request>>25 & 63u)==0x2Du) {
        assert(!!(identity_payload&TF1_OBSERVE_BATTLE_RETURN_CROSS_SIDE)==!battle_return_source_player);
        identity_payload&=~TF1_OBSERVE_BATTLE_RETURN_CROSS_SIDE;
    }
    if((request>>25 & 63u)==0x1Du) identity_payload&=~TF1_OBSERVE_DISCARD_BANISH;
    if((request>>25 & 63u)==0x1Eu) {
        assert(!!(identity_payload&TF1_OBSERVE_PUBLIC_BANISH)==!!banish_visible);
        identity_payload&=~TF1_OBSERVE_PUBLIC_BANISH;
    }
    if(tf1_lua_native_is_phase_transition_event((request>>25)&63u) || (request>>25 & 63u)==0x33u || tf1_lua_native_is_hidden_zone_change((request>>25)&63u) || (request>>25 & 63u)==0x2Cu) {
        assert(identity_payload==tf1_observe_player_only(1u));
    } else if(((request>>25)&63u)==TF1_NATIVE_EVENT_POSITION_CHANGED &&
              identity_payload!=tf1_observe_player_only(owner^1u)) {
        assert(tf1_observe_unpack(identity_payload&~TF1_OBSERVE_POSITION_DEFENSE,NULL,NULL,NULL));
        assert(!!(identity_payload&TF1_OBSERVE_POSITION_DEFENSE)==*position_word());
    } else if(((request>>25)&63u)==TF1_NATIVE_EVENT_HAND_VISIBILITY_CHANGED &&
              tf1_observe_is_fusion_materials(identity_payload)) {
        assert(identity_payload==(TF1_OBSERVE_FUSION_MATERIALS_TAG|(1u<<16)|3u));
    } else if(((request>>25)&63u)==TF1_NATIVE_EVENT_HAND_VISIBILITY_CHANGED &&
              tf1_observe_is_copied_spell(identity_payload)) {
        assert(identity_payload==(TF1_OBSERVE_COPIED_SPELL_TAG|(4844u<<10)|(1u<<9)|77u));
    } else if(((request>>25)&63u)==TF1_NATIVE_EVENT_HAND_VISIBILITY_CHANGED) {
        assert((identity_payload&~1u)==tf1_observe_player_only(1u));
    } else if((request>>25 & 63u)==0x18u) {
        assert(tf1_observe_relation_class(identity_payload)==expected_relation_class);
    } else if(((request>>25 & 63u)==0x23u && identity_payload==tf1_observe_player_only(1u)) || (request>>25 & 63u)==1u || (request>>25 & 63u)==3u || (request>>25 & 63u)==4u || (request>>25 & 63u)==0x17u || (request>>25 & 63u)==0x24u || (tf1_lua_native_is_chain_link_event((request>>25)&63u) && identity_payload==tf1_observe_player_only(1u))) {
        assert(identity_payload==tf1_observe_player_only(1u));
    } else if((request>>25 & 63u)==0x0Fu || (request>>25 & 63u)==0x10u || (request>>25 & 63u)==0x11u || (request>>25 & 63u)==0x0Eu) {
        assert((request>>25 & 63u)==expected_damage_code);
        assert(identity_payload==(TF1_OBSERVE_TAG|0x10000u|250u));
    } else if((request>>25 & 63u)==TF1_NATIVE_EVENT_FIELD_DEPARTURE &&
              covered_position_subject && owner==0u) {
        assert(identity_payload==tf1_observe_player_only(1u));
        assert(tf1_observe_departure_destination(actor_payload)==14u);
    } else if(((request>>25 & 63u)==0x19u || (request>>25 & 63u)==0x0Bu || (request>>25 & 63u)==0x22u || (request>>25 & 63u)==0x2Eu || (request>>25 & 63u)==0x2Bu || (request>>25 & 63u)==0x15u || (request>>25 & 63u)==0x28u || (request>>25 & 63u)==9u || (request>>25 & 63u)==0x0Au || (request>>25 & 63u)==0x1Au || (request>>25 & 63u)==0x1Du || (request>>25 & 63u)==0x1Eu || tf1_lua_native_is_summon_attempt((request>>25)&63u)) &&
       identity_payload==tf1_observe_player_only(owner^1u)) {
        assert(!tf1_observe_unpack(identity_payload,NULL,NULL,NULL));
    } else {
        assert(tf1_observe_unpack(identity_payload,&actor_id,&actor_p,&actor_serial));
        assert(actor_id && actor_p<=1 && actor_serial<=511);
        if((request>>25 & 63u)==0x19u) assert(actor_p==owner);
        if((request>>25 & 63u)==0x23u) assert(actor_id==0x1567u && actor_p==1u && actor_serial==258u);
    }
    assert(pos<5);
    assert(identity_field[owner][pos].card_id==id);
    assert(tf1_observe_queue_serial(identity_field[owner][pos].serial)==owner_serial);
    owner_serial&=511u;
    c.card_id=(uint16_t)id;
    c.source_event=(uint16_t)((1u<<12)|(((request>>25)&63u)<<6)|owner|(pos<<1));
    c.runtime_flags=(uint16_t)(owner_serial<<6);
    c.event_payload=actor_payload;
    ++native_observer_requests;
    if(!tf1_mtp_check(&c,0))return 0;
    ++native_observer_accepted;
    assert(tf1_mtp_resolve(&c,NULL)==0);
    return 1;
}
int condition_is_targetable_monster(Tf1EffectContext *c,int p,int pos) {(void)c;return allow_native && p==1 && pos==0 && field_serial!=0;}
int select_target(Tf1EffectContext *c,Tf1EffectContext *prev) {
    (void)prev; ++native_calls;
    c->cardref_count=1;c->operand_count=1;
    selected_serial=field_serial; /* vanilla A2EAC stores the physical identity */
    return 1;
}
Tf1Status get_selected_target(Tf1EffectContext *c,unsigned index,Tf1Target *out) {
    if(!c || !out || index!=0 || c->cardref_count!=1 || !field_serial ||
       field_serial!=selected_serial) return TF1_STATUS_TARGET_UNAVAILABLE;
    out->player=1;out->position=0;return TF1_STATUS_OK;
}
Tf1Status effect_destroy(Tf1EffectContext *c,Tf1Target t) {
    (void)c; assert(t.player==1 && t.position==0);++destroyed;return TF1_STATUS_OK;
}
Tf1Status effect_return_to_hand(Tf1EffectContext *c,Tf1Target t) {
    (void)c; assert(t.player==1 && t.position==0);++bounced;return TF1_STATUS_OK;
}
int get_effect_controller(const Tf1EffectContext *c){return c->source_event&1u;}
int get_effect_opponent(const Tf1EffectContext *c){return get_effect_controller(c)^1;}
int get_lifepoints(int p){return lp[p];}
Tf1Status effect_gain_lifepoints_for_player(int p,unsigned n){lp[p]+=(int)n;return TF1_STATUS_OK;}
Tf1Status effect_draw_for_player(int p,unsigned n){(void)p;(void)n;return TF1_STATUS_OK;}
Tf1Status effect_gain_lifepoints(Tf1EffectContext *c,unsigned n){return effect_gain_lifepoints_for_player(get_effect_controller(c),n);}
Tf1Status effect_draw(Tf1EffectContext *c,unsigned n){return effect_draw_for_player(get_effect_controller(c),n);}
int tf1_spell_cost_is_feasible(const Tf1EffectContext *c,const Tf1SpellCost *cost){return cost && cost->kind==TF1_SPELL_COST_LIFEPOINTS && lp[get_effect_controller(c)]>(int)cost->amount;}
int tf1_spell_prepare_cost(Tf1EffectContext *c,const Tf1SpellCost *cost){if (!tf1_spell_cost_is_feasible(c,cost))return 0; lp[get_effect_controller(c)]-=(int)cost->amount; ++pays;return 1;}

/* TOML discovery fixture: no linked per-card C objects, exactly as on PSP. */
static Tf1NewCard custom_spell={.card_id=6830,.properties={.kind=13}};
static Tf1NewCard custom_monster={.card_id=6831,.properties={.kind=1}};
static Tf1NewCard custom_normal={.card_id=6832,.properties={.kind=0}};
static Tf1NewCard custom_fusion={.card_id=6833,.properties={.kind=3}};
static Tf1NewCard custom_fusion_on={.card_id=6834,.properties={.kind=1}};
static Tf1NewCard custom_effect_invalid={.card_id=6835,.properties={.kind=0}};
static Tf1NewCard custom_subscribed={.card_id=6836,.properties={.kind=1}};
static Tf1NewCard custom_flip={.card_id=6839,.properties={.kind=1}};
const Tf1NewCard *tf1_dynamic_find(uint16_t id) {
    if(id==6830) return &custom_spell;
    if(id==6831) return &custom_monster;
    if(id==6832) return &custom_normal;
    if(id==6833) return &custom_fusion;
    if(id==6834) return &custom_fusion_on;
    if(id==6835) return &custom_effect_invalid;
    if(id==6836) return &custom_subscribed;
    if(id==6839) return &custom_flip;
    return NULL;
}

int get_card_kind(uint16_t id) {
    /* Original cardinfo checked independently in the Python host driver. */
    if((id>=6310 && id<=6313)||id==6653)return 0;
    return 1;
}
static const Tf1CardEffectEntry *find_entry(unsigned group,unsigned card_id){
    unsigned i;
    for(i=0;i<g_tf1_custom_group_count[group];++i){
        const Tf1CardEffectEntry *e=&g_tf1_custom_group_table[group][i];
        if(e->card_id==card_id)return e;
    }
    return NULL;
}
static void check_trigger(unsigned id,unsigned code,unsigned amount){
    Tf1EffectContext ctx={0};
    unsigned old;
    ctx.card_id=(uint16_t)id;
    ctx.runtime_flags=0x1980;
    ctx.source_event=(uint16_t)((1u<<12)|(code<<6));
    if(code==0x12u || code==0x14u || code==0x16u)ctx.event_payload=tf1_observe_pack(6310,1,42);
    lp[0]=5000;old=(unsigned)lp[0];
    if(amount){
        assert(tf1_mtp_check(&ctx,0)==1);
        assert(tf1_mtp_resolve(&ctx,NULL)==0);
        assert((unsigned)lp[0]==old+amount);
    }else{
        assert(tf1_mtp_check(&ctx,0)==0);
        assert((unsigned)lp[0]==old);
    }
}
static void check_standby_context(int starting_lp, int has_opponent,
                                  unsigned a, unsigned b, unsigned c, unsigned d, unsigned e) {
    static const unsigned ids[5]={6310,6311,6312,6313,6478};
    unsigned expected[5]={a,b,c,d,e};
    unsigned i;
    for(i=0;i<5;++i) {
        Tf1EffectContext ctx={0};
        ctx.card_id=ids[i];ctx.runtime_flags=0x1980;
        ctx.source_event=(uint16_t)((1u<<12)|(TF1_NATIVE_EVENT_STANDBY_PHASE<<6));
        lp[0]=starting_lp;
        field_serial=has_opponent?321:0;
        if (expected[i]) {
            assert(tf1_mtp_check(&ctx,0)==1);
            assert(tf1_mtp_resolve(&ctx,NULL)==0);
            assert(lp[0]==starting_lp+(int)expected[i]);
        } else {
            assert(tf1_mtp_check(&ctx,0)==0);
            assert(lp[0]==starting_lp);
        }
    }
    field_serial=321;
}
static void check_end_context(int starting_lp, int has_opponent,
                              unsigned a, unsigned b, unsigned c, unsigned d, unsigned e) {
    static const unsigned ids[5]={6310,6311,6312,6313,6478};
    unsigned expected[5]={a,b,c,d,e}, i;
    for(i=0;i<5;++i) {
        Tf1EffectContext ctx={0};
        ctx.card_id=ids[i];ctx.runtime_flags=0x1980;
        ctx.source_event=(uint16_t)((1u<<12)|(TF1_NATIVE_EVENT_END_PHASE<<6));
        lp[0]=starting_lp;
        field_serial=has_opponent?321:0;
        if(expected[i]) {
            assert(tf1_mtp_check(&ctx,0)==1);
            assert(tf1_mtp_resolve(&ctx,NULL)==0);
            assert(lp[0]==starting_lp+(int)expected[i]);
        } else {
            assert(tf1_mtp_check(&ctx,0)==0);
            assert(lp[0]==starting_lp);
        }
    }
    field_serial=321;
}
int main(void){
    const char *root="build/5g10_67_heroes/cards";
    unsigned i,j;
    static const unsigned ids[5]={6310,6311,6312,6313,6478};
    static const unsigned amounts[5][8]={{100,100,100,0,0,100,100,100},
                                          {0,200,0,0,200,0,200,0},
                                          {0,0,0,300,0,0,0,300},
                                          {400,400,400,400,400,400,400,400},
                                          {500,0,0,0,500,500,0,500}};
    static const unsigned codes[8]={2,5,6,7,8,18,20,22};
    assert(tf1_manifest_scan_once(root)==6);
    assert(tf1_manifest_errors()==0);
    assert(tf1_manifest_count()==6);
    for(i=0;i<5;++i){
        const Tf1Manifest *e=tf1_manifest_find((uint16_t)ids[i]);
        const char *folder;
        char path[240];
        assert(e && e->vanilla_effect);
        folder=tf1_manifest_dirname((uint16_t)ids[i]);
        assert(folder && strncmp(folder,"hero-",5)==0);
        assert(tf1_manifest_path(path,sizeof(path),root,(uint16_t)ids[i],"effect.lua")==0);
        assert(strstr(path,folder)!=NULL);
        assert(tf1_dynamic_find((uint16_t)ids[i])==NULL); /* NOT new card info */
    }
    assert(tf1_lua_start()==0);
    assert(tf1_lua_native_scan_vanilla_manifests(root)==6);
    assert(tf1_lua_native_program_count()==6);
    for(i=0;i<5;++i){
        const Tf1LuaNativeProgram *p=tf1_lua_native_program_find((uint16_t)ids[i]);
        assert(p&&p->group==3&&p->runtime_mode&&p->on_kind==(TF1_LUA_ON_MONSTER_SUMMONED|TF1_LUA_ON_STANDBY_PHASE|TF1_LUA_ON_END_PHASE|TF1_LUA_ON_BATTLE|(i==0?TF1_LUA_ON_FIELD_DEPARTURE:0u))&&
               p->event_mask==(
                  (i==0 ? TF1_LUA_EVENT_MASK_NORMAL|TF1_LUA_EVENT_MASK_STANDBY|TF1_LUA_EVENT_MASK_END|TF1_LUA_EVENT_MASK_ATTACK|TF1_LUA_EVENT_MASK_DAMAGE_STEP|TF1_LUA_EVENT_MASK_BATTLE_DESTROYED|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_FIELD_DEPARTURE)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_SENT_TO_GRAVEYARD)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_DRAW)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_POSITION_CHANGED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_MONSTER_REVEALED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_BATTLE_DAMAGE)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_EFFECT_DAMAGE)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_LP_GAINED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_BATTLE_PHASE_END)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_SPELL_TRAP_SET)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_ADDED_TO_HAND)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_HAND_DISCARD)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_CARD_BANISHED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_RELATION_ESTABLISHED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_BATTLE_STEP)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_DAMAGE_CALCULATION)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_BATTLE_DAMAGE_PENDING)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_DECK_SHUFFLED)|tf1_lua_native_event_bit(0x1F)|tf1_lua_native_event_bit(0x20)|tf1_lua_native_event_bit(0x21)|tf1_lua_native_event_bit(0x25)|tf1_lua_native_event_bit(0x26)|tf1_lua_native_event_bit(0x27)|tf1_lua_native_event_bit(3u)|tf1_lua_native_event_bit(4u)|tf1_lua_native_event_bit(1u)|tf1_lua_native_event_bit(9u)|tf1_lua_native_event_bit(0x28u)|tf1_lua_native_event_bit(0x15u)|tf1_lua_native_event_bit(0x22u)|tf1_lua_native_event_bit(0x23u)|tf1_lua_native_event_bit(0x29u)|tf1_lua_native_event_bit(0x2Au)|tf1_lua_native_event_bit(0x2Bu)|tf1_lua_native_event_bit(0x2Cu)|tf1_lua_native_event_bit(0x2Du)|tf1_lua_native_event_bit(0x2Eu)|tf1_lua_native_event_bit(0x2Fu)|tf1_lua_native_event_bit(0x30u)|tf1_lua_native_event_bit(0x31u)|tf1_lua_native_event_bit(0x32u)|tf1_lua_native_event_bit(0x33u)|tf1_lua_native_event_bit(0x34u)|tf1_lua_native_event_bit(0x35u)|tf1_lua_native_event_bit(0x36u)|tf1_lua_native_event_bit(0x37u)|tf1_lua_native_event_bit(0x38u)|tf1_lua_native_event_bit(0x39u)|tf1_lua_native_event_bit(0x3Au)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_ATTACK_NEGATED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_DESTRUCTION_REQUESTED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_SPELL_TRAP_ACTIVATED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_SPELL_TRAP_EFFECT_ACTIVATED)|tf1_lua_native_event_bit(TF1_NATIVE_EVENT_HAND_VISIBILITY_CHANGED) :
                   i==1 ? TF1_LUA_EVENT_MASK_NORMAL|TF1_LUA_EVENT_MASK_SPECIAL|TF1_LUA_EVENT_MASK_STANDBY|TF1_LUA_EVENT_MASK_END|TF1_LUA_EVENT_MASK_DAMAGE_STEP :
                   i==2 ? TF1_LUA_EVENT_MASK_NORMAL|TF1_LUA_EVENT_MASK_FLIP|TF1_LUA_EVENT_MASK_STANDBY|TF1_LUA_EVENT_MASK_END|TF1_LUA_EVENT_MASK_BATTLE_DESTROYED :
                   i==3 ? TF1_LUA_EVENT_MASK_ALL_WITH_END|TF1_LUA_EVENT_MASK_BATTLE :
                          TF1_LUA_EVENT_MASK_NORMAL|TF1_LUA_EVENT_MASK_SPECIAL|TF1_LUA_EVENT_MASK_STANDBY|TF1_LUA_EVENT_MASK_END|TF1_LUA_EVENT_MASK_ATTACK|TF1_LUA_EVENT_MASK_BATTLE_DESTROYED)) &&
               p->dynamic_condition==(i!=3) &&
               tf1_normal_observe_scope(p)==(i==0?TF1_LUA_OBSERVE_SELF:i==3?TF1_LUA_OBSERVE_ANY:TF1_LUA_OBSERVE_OTHER) &&
               tf1_observe_scope(p,TF1_NATIVE_EVENT_FLIP_SUMMON)==((i==2||i==3)?TF1_LUA_OBSERVE_ANY:TF1_LUA_OBSERVE_SELF) &&
               tf1_observe_scope(p,TF1_NATIVE_EVENT_SPECIAL_SUMMON)==((i==1||i==3||i==4)?TF1_LUA_OBSERVE_ANY:TF1_LUA_OBSERVE_SELF));
    }
    tf1_mtp_prepare();tf1_ftp_prepare();tf1_ntp_prepare();tf1_flp_prepare();tf1_stb_prepare();tf1_end_prepare();
    tf1_onp_prepare();
    assert(tf1_mtp_count()==6 && tf1_ftp_count()==4 && tf1_ntp_count()==5 && tf1_flp_count()==2 && tf1_stb_count()==5 && tf1_end_count()==5 && tf1_onp_count()==4 && tf1_onp_flip_count()==2 && tf1_onp_special_count()==3);
    assert(tf1_mtp_card_at(0)==5002u);
    for(i=0;i<5;++i) assert(tf1_mtp_card_at(i+1u)==ids[i]);
    assert(tf1_registry_bind(0x09000000)==TF1_REGISTRY_OK);
    assert(g_tf1_custom_group_count[1]==6 && g_tf1_custom_group_count[3]==0);
    for(i=0;i<5;++i){
        const Tf1CardEffectEntry *e=find_entry(1,ids[i]);
        assert(e&&e->slot0==(uint32_t)(uintptr_t)&tf1_mtp_resolve);
        assert(e->slot2==(uint32_t)(uintptr_t)&tf1_mtp_check);
        assert(!e->slot1&&!e->slot3&&!e->slot4);
        assert(!find_entry(3,ids[i]));
    }
    /* The real installer checks PSP-relocated JALs at independent callsites,
       preserving their original delay slots. Test success and rejection against a synthetic image. */
    {
        uintptr_t base=(uintptr_t)original_module_mock;
        uint32_t *n=(uint32_t*)(base+0x1E45Cu);
        uint32_t *f=(uint32_t*)(base+0x1ED68u);
        uint32_t *sp=(uint32_t*)(base+0x200A0u);
        uint32_t *attack=(uint32_t*)(base+0x34870u);
        uint32_t *damage=(uint32_t*)(base+0x35800u);
        uint32_t *destroy=(uint32_t*)(base+0xCABA0u);
        uint32_t *gy=(uint32_t*)(base+0xE0878u);
        uint32_t *selector=(uint32_t*)(base+0x4E0B8u);
        uint32_t selector_jal=0x0C000000u | (((uint32_t)(base+0x4AC60u)>>2)&0x03FFFFFFu);
        uint32_t *window=(uint32_t*)(base+0x4E230u);
        selector[0]=selector_jal; selector[1]=1u;
        window[0]=selector_jal; window[1]=0u;
        assert(tf1_onp_install_chain_window(base,sizeof(original_module_mock))==0);
        assert(window[0]!=selector_jal && window[1]==0u);
        assert(tf1_onp_install_chain_link(base,sizeof(original_module_mock))==-3);
        assert(selector[0]==selector_jal && selector[1]==1u);
        selector[1]=0u;
        assert(tf1_onp_install_chain_link(base,sizeof(original_module_mock))==0);
        assert(selector[0]!=selector_jal && selector[1]==0u);
        uint32_t *matcher=(uint32_t*)(base+0x2FB60u);
        uint32_t matcher_jal=0x0C000000u | (((uint32_t)(base+0x49ECCu)>>2)&0x03FFFFFFu);
        matcher[0]=matcher_jal; matcher[1]=0u;
        assert(tf1_onp_install_spell_trap_request(base,sizeof(original_module_mock))==-3);
        assert(matcher[0]==matcher_jal && matcher[1]==0u);
        matcher[1]=0x00642025u;
        assert(tf1_onp_install_spell_trap_request(base,sizeof(original_module_mock))==0);
        assert(matcher[0]!=matcher_jal && matcher[1]==0x00642025u);
        uint32_t *paired=(uint32_t*)(base+0x2FAF8u);
        uint32_t paired_jal=0x0C000000u | (((uint32_t)(base+0x4A16Cu)>>2)&0x03FFFFFFu);
        paired[0]=paired_jal; paired[1]=0u;
        assert(tf1_onp_install_paired_spell_trap_request(base,sizeof(original_module_mock))==-3);
        assert(paired[0]==paired_jal && paired[1]==0u);
        paired[1]=0x00642025u;
        assert(tf1_onp_install_paired_spell_trap_request(base,sizeof(original_module_mock))==0);
        assert(paired[0]!=paired_jal && paired[1]==0x00642025u);
        uint32_t *alt_matcher=(uint32_t*)(base+0x2FDB8u);
        uint32_t *alt_paired=(uint32_t*)(base+0x2FD70u);
        alt_matcher[0]=matcher_jal; alt_matcher[1]=0u;
        alt_paired[0]=paired_jal; alt_paired[1]=0x00642025u;
        assert(tf1_onp_install_alt_spell_trap_requests(base,sizeof(original_module_mock))==2u);
        assert(alt_matcher[0]==matcher_jal && alt_matcher[1]==0u);
        assert(alt_paired[0]!=paired_jal && alt_paired[1]==0x00642025u);
        alt_matcher[1]=0x00642025u;
        assert(tf1_onp_install_alt_spell_trap_requests(base,sizeof(original_module_mock))==1u);
        assert(alt_matcher[0]!=matcher_jal && alt_matcher[1]==0x00642025u);
        uint32_t *hand_matcher=(uint32_t*)(base+0x2FC5Cu);
        uint32_t *hand_paired=(uint32_t*)(base+0x2FC24u);
        hand_matcher[0]=matcher_jal; hand_matcher[1]=0x00832025u;
        hand_paired[0]=paired_jal; hand_paired[1]=0x00832025u;
        assert(tf1_onp_install_hand_effect_requests(base,sizeof(original_module_mock))==3u);
        assert(hand_matcher[0]!=matcher_jal && hand_matcher[1]==0x00832025u);
        assert(hand_paired[0]!=paired_jal && hand_paired[1]==0x00832025u);
        uint32_t *battle_return=(uint32_t*)(base+0xCDBCCu);
        uint32_t battle_return_jal=0x0C000000u | (((uint32_t)(base+0xCC428u)>>2)&0x03FFFFFFu);
        battle_return[0]=battle_return_jal; battle_return[1]=1u;
        assert(tf1_onp_install_battle_return(base,sizeof(original_module_mock))==-3);
        assert(battle_return[0]==battle_return_jal && battle_return[1]==1u);
        battle_return[1]=0u;
        assert(tf1_onp_install_battle_return(base,sizeof(original_module_mock))==0);
        assert(battle_return[0]!=battle_return_jal && battle_return[1]==0u);
        uint32_t *replay=(uint32_t*)(base+0x2F84Cu);
        uint32_t replay_jal=0x0C000000u | (((uint32_t)(base+0x49744u)>>2)&0x03FFFFFFu);
        replay[0]=replay_jal; replay[1]=0xAC44CE6Cu;
        assert(tf1_onp_install_chain_replay(base,sizeof(original_module_mock))==0);
        assert(replay[0]!=replay_jal && replay[1]==0xAC44CE6Cu);
        uint32_t *chain_reader=(uint32_t*)(base+0xEFB4Cu);
        uint32_t *chain_receiver=(uint32_t*)(base+0x48400u);
        uint32_t read_jal=0x0C000000u | (((uint32_t)(base+0xF69F8u)>>2)&0x03FFFFFFu);
        uint32_t receive_jal=0x0C000000u | (((uint32_t)(base+0xEFB1Cu)>>2)&0x03FFFFFFu);
        chain_reader[0]=read_jal; chain_reader[1]=0x2484C6D0u;
        chain_receiver[0]=receive_jal; chain_receiver[1]=1u;
        assert(tf1_onp_install_chain_receive(base,sizeof(original_module_mock))==-3);
        assert(chain_reader[0]==read_jal && chain_reader[1]==0x2484C6D0u);
        assert(chain_receiver[0]==receive_jal && chain_receiver[1]==1u);
        chain_receiver[1]=0u;
        assert(tf1_onp_install_chain_receive(base,sizeof(original_module_mock))==0);
        assert(chain_reader[0]!=read_jal && chain_reader[1]==0x2484C6D0u);
        assert(chain_receiver[0]!=receive_jal && chain_receiver[1]==0u);
        uint32_t *negation=(uint32_t*)(base+0xCDAFCu);
        uint32_t negation_jal=0x0C000000u | (((uint32_t)(base+0xCEE7Cu)>>2)&0x03FFFFFFu);
        negation[0]=negation_jal; negation[1]=1u;
        assert(tf1_onp_install_attack_negated(base,sizeof(original_module_mock))==-3);
        assert(negation[0]==negation_jal && negation[1]==1u);
        negation[1]=0u;
        assert(tf1_onp_install_attack_negated(base,sizeof(original_module_mock))==0);
        assert(negation[0]!=negation_jal && negation[1]==0u);
        uint32_t *battle_buffer=(uint32_t*)(base+0xCDB0Cu);
        uint32_t buffer_jal=0x0C000000u | (((uint32_t)(base+0xCEF30u)>>2)&0x03FFFFFFu);
        battle_buffer[0]=buffer_jal; battle_buffer[1]=1u;
        assert(tf1_onp_install_battle_buffer(base,sizeof(original_module_mock))==-3);
        assert(battle_buffer[0]==buffer_jal && battle_buffer[1]==1u);
        battle_buffer[1]=0u;
        assert(tf1_onp_install_battle_buffer(base,sizeof(original_module_mock))==0);
        assert(battle_buffer[0]!=buffer_jal && battle_buffer[1]==0u);
        uint32_t placement_jal=0x0C000000u | (((uint32_t)(base+0xE8EFCu)>>2)&0x03FFFFFFu);
        gy[0]=placement_jal;
        gy[1]=0x02002021u;
        assert(tf1_onp_install_graveyard(base,sizeof(original_module_mock))==0);
        assert(gy[0]!=placement_jal && gy[1]==0x02002021u);
        uint32_t publisher_jal=0x0C000000u | (((uint32_t)(base+0xA9E94u)>>2)&0x03FFFFFFu);
        uint32_t queue_jal=0x0C000000u | (((uint32_t)(base+0x49E40u)>>2)&0x03FFFFFFu);
        uint32_t *battle_sites[]={(uint32_t*)(base+0x36BACu),
                                  (uint32_t*)(base+0x36D30u),
                                  (uint32_t*)(base+0x36F6Cu)};
        for(unsigned i=0;i<3;++i) {
            battle_sites[i][0]=queue_jal;
            battle_sites[i][1]=i==1 ? 0u : 0x00003021u;
        }
        assert(tf1_onp_install_battle_reveal(base,sizeof(original_module_mock))==5u);
        assert(battle_sites[1][0]==queue_jal && battle_sites[1][1]==0u);
        assert(battle_sites[0][1]==0x00003021u && battle_sites[2][1]==0x00003021u);
        n[0]=tf1_onp_native_jal(base); n[1]=0x00022F02u;
        f[0]=tf1_onp_native_jal(base); f[1]=0x00022F02u;
        sp[0]=queue_jal; sp[1]=0x304501FFu;
        attack[0]=publisher_jal; attack[1]=0x38450001u;
        damage[0]=publisher_jal; damage[1]=0x24040015u;
        destroy[0]=publisher_jal; destroy[1]=0x24040016u;
        f[0]^=1u;assert(tf1_onp_install_flip(base,0xC0000u)==-3);f[0]^=1u;
        sp[1]^=1u;assert(tf1_onp_install_special(base,0xC0000u)==-3);sp[1]^=1u;
        assert(tf1_onp_install(base,0xC0000u)==0);
        assert(tf1_onp_install_flip(base,0xC0000u)==0);
        assert(tf1_onp_install_special(base,0xC0000u)==0);
        assert(tf1_onp_install_damage(base,0xC0000u)==-3);
        assert(damage[0]==publisher_jal && damage[1]==0x24040015u);
        assert(tf1_onp_install_attack(base,0xC0000u)==0);
        damage[1]=0x24040014u;
        assert(tf1_onp_install_damage(base,0xC0000u)==0);
        assert(attack[0]!=publisher_jal && attack[1]==0x38450001u);
        assert(damage[0]!=publisher_jal && damage[1]==0x24040014u);
        assert(tf1_onp_install_destroy(base,0xC0000u)==-1);
        assert(destroy[0]==publisher_jal && destroy[1]==0x24040016u);
        assert(tf1_onp_install_destroy(base,0xD0000u)==0);
        assert(destroy[0]!=publisher_jal && destroy[1]==0x24040016u);
        assert(n[0]!=tf1_onp_native_jal(base) && n[1]==0x00022F02u);
        assert(f[0]!=tf1_onp_native_jal(base) && f[1]==0x00022F02u);
        assert(sp[0]!=queue_jal && sp[1]==0x304501FFu);
        tf1_onp_forget();
    }
    tf1_mtp_set_ready(1);
    tf1_lua_duel_begin(0x09000000);
    active=1;assert(!pthread_create(&worker_thread,NULL,worker,NULL));
    /* Default 5000 LP, opponent has one live monster. */
    for(i=0;i<5;++i)for(j=0;j<8;++j)check_trigger(ids[i],codes[j],amounts[i][j]);
    /* 5G10.66: PSP R_MIPS_26 relocates the original collector JAL. A check
       against its on-disk 0x0C02E5FD used to fail (-3) in real PPSSPP. */
    assert(tf1_onp_native_jal(0x08800000u)==0x0E22E5FDu);
    assert(tf1_onp_native_site_matches(0x08800000u,0x0E22E5FDu,0x00022F02u));
    assert(!tf1_onp_native_site_matches(0x08800000u,0x0C02E5FDu,0x00022F02u));
    assert(!tf1_onp_native_site_matches(0x08800000u,0x0E22E5FDu,0u));
    assert(!tf1_onp_native_site_matches(0x08800000u,0x0E22E5FCu,0x00022F02u));
    /* Normal self: backward-compatible default. Other-only cards reject their
       own Normal Summon; Sparkman any accepts both. */
    assert(tf1_observe_pack(6311,0,511)!=0 && tf1_observe_pack(0,0,1)==0);
    assert(tf1_observe_request(6311,0,1)==0x0C2118A7u);
    {
        Tf1EffectContext c={0};
        c.source_event=(uint16_t)((1u<<12)|(6u<<6));
        c.runtime_flags=(uint16_t)(88u<<6);
        for(i=0;i<5;++i){c.card_id=ids[i];c.event_payload=0;
           assert(tf1_mtp_check(&c,0)==(i==0||i==3));}
    }
    /* Simulated native invocation of 0x1E45C. No second G1 registration,
       including for a second physical copy of the same Card ID. */
    {
        unsigned count_pre;
        memset(identity_field,0,sizeof(identity_field));
        simulate_identity_field=1;
        for(i=0;i<5;++i){identity_field[0][i].card_id=(uint16_t)ids[i];
            identity_field[0][i].serial=(uint16_t)(i+15);
            identity_field[0][i].player=0;identity_field[0][i].position=(uint8_t)i;}
        identity_field[1][0].card_id=777;identity_field[1][0].serial=333;
        identity_field[1][0].player=1;identity_field[1][0].position=0;
        tf1_onp_test_bind(observer_original,observer_queue);
        native_collector_calls=native_observer_requests=native_observer_accepted=0;
        lp[0]=5000;
        tf1_onp_dispatch(1,0);
        assert(native_collector_calls==1 && native_observer_requests==4 && native_observer_accepted==4);
        assert(lp[0]==6400);  /* 200+300+400+500; Avian stays self-only */
        g_tf1_duel_text_addr=(uint32_t)(uintptr_t)original_module_mock;
        *(uint8_t*)chain_state(0x10D0BBu)=1u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(777u<<8)|(334u<<23);
        tf1_onp_dispatch(1,0);
        assert(native_collector_calls==2 && native_observer_requests==4);
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(777u<<8)|(333u<<23);
        tf1_onp_dispatch(1,0);
        assert(native_collector_calls==3 && native_observer_requests==8);
        for(unsigned count=0;count<=4u;++count) {
            unsigned before=native_observer_accepted;
            lp[0]=6200+(int)count;
            *(uint32_t*)chain_state(0x10D0A4u)=0x21u|(777u<<8)|(333u<<23);
            *(uint8_t*)chain_state(0x10D0ACu)=3u;
            *(uint8_t*)chain_state(0x10D0ADu)=(uint8_t)count;
            /* Burstinatrix must run first among these watchers to inspect the seed LP. */
            Tf1FieldIdentity observers[5];
            memcpy(observers,identity_field[0],sizeof(observers));
            memset(identity_field[0],0,sizeof(identity_field[0]));
            identity_field[0][1]=observers[1];
            tf1_onp_dispatch(1,0);
            assert(native_observer_accepted==before+1u && lp[0]==6400+(int)count);
            memcpy(identity_field[0],observers,sizeof(observers));
        }
        for(unsigned count=0;count<=4u;++count) {
            Tf1EffectContext own={0};
            own.card_id=6310u;
            own.source_event=(uint16_t)((1u<<12)|(6u<<6));
            own.runtime_flags=15u<<6;
            own.event_payload=0x8000u|15u|(count<<18);
            if(count==4u) own.event_payload^=1u; /* serial mismatch */
            lp[0]=6100+(int)count;
            assert(tf1_mtp_check(&own,0)==1);
            if(count<4u) {
                own.event_payload^=1u;
                assert(tf1_mtp_check(&own,0)==0);
            }
        }
        *(uint8_t*)chain_state(0x10D0BBu)=0u;
        g_tf1_duel_text_addr=0;
        /* Same printed Card ID, different physical serial: still OTHER. */
        memset(identity_field,0,sizeof(identity_field));
        identity_field[0][0]=(Tf1FieldIdentity){.card_id=6311,.serial=17,.player=0,.position=0};
        identity_field[0][1]=(Tf1FieldIdentity){.card_id=6311,.serial=29,.player=0,.position=1};
        count_pre=native_observer_accepted;
        lp[0]=5000;
        tf1_onp_dispatch(0,1);
        assert(native_observer_accepted==count_pre+1 && lp[0]==5200);
        /* A tagged event for the physically same source is rejected. */
        {Tf1EffectContext bad={0};bad.card_id=6311;
         bad.source_event=(1u<<12)|(6u<<6);bad.runtime_flags=17u<<6;
         bad.event_payload=tf1_observe_pack(6311,0,17);
         assert(tf1_mtp_check(&bad,0)==0);}
        tf1_onp_forget();
        simulate_identity_field=0;
    }
    /* NEW 5G10.67: the very same native Burattinaio collector is called from
       Flip +0x1ED68. Only Clayman/Sparkman observe Flip OTHER. */
    {
        memset(identity_field,0,sizeof(identity_field));
        simulate_identity_field=1;
        for(i=0;i<5;++i){identity_field[0][i].card_id=(uint16_t)ids[i];
            identity_field[0][i].serial=(uint16_t)(i+15);
            identity_field[0][i].player=0;identity_field[0][i].position=(uint8_t)i;}
        identity_field[1][0]=(Tf1FieldIdentity){.card_id=777,.serial=333,.player=1,.position=0};
        tf1_onp_test_bind_extended(observer_original,observer_queue);
        g_tf1_duel_text_addr=(uint32_t)(uintptr_t)original_module_mock;
        *(uint8_t*)chain_state(0x10D0BBu)=2u;
        tf1_onp_test_monster_set_installed(0);
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(777u<<8)|(333u<<23);
        lp[0]=5000;native_collector_calls=native_observer_requests=native_observer_accepted=0;
        identity_field[1][0].serial=334u;
        tf1_onp_dispatch_flip(1,0);
        assert(native_collector_calls==1 && native_observer_requests==0 && lp[0]==5000);
        identity_field[1][0].serial=333u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(6311u<<8)|(333u<<23);
        tf1_onp_dispatch_flip(1,0);
        assert(native_collector_calls==2 && native_observer_requests==0 && lp[0]==5000);
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(777u<<8)|(333u<<23);
        tf1_onp_dispatch_flip(1,0);
        assert(native_collector_calls==3 && native_observer_requests==2 && native_observer_accepted==2);
        assert(lp[0]==5700); /* Clayman OTHER +300, Sparkman OTHER +400 */
        tf1_onp_test_monster_set_installed(1);
        /* Original SPECIAL queue is forwarded with exact request and payload;
           then Burst +200, Spark +400, Wildheart +500 observe the subject. */
        lp[0]=5000;native_observer_requests=native_observer_accepted=native_special_original_calls=0;
        assert(tf1_onp_dispatch_special(tf1_observe_request_event(8,777,1,0),333,0x1234u)==1);
        assert(native_special_original_calls==1 && native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==6100);
        g_tf1_duel_text_addr=(uint32_t)(uintptr_t)original_module_mock;
        *(uint8_t*)chain_state(0x10D0BBu)=3u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(777u<<8)|(333u<<23);
        native_observer_requests=native_observer_accepted=0;
        assert(tf1_onp_test_special_result_step(special_result_step)==1);
        assert(native_special_original_calls==2 && native_observer_requests==0);
        tf1_onp_test_monster_set(8u,(1u<<9)|334u);
        assert(native_observer_requests==0);
        identity_field[1][0].serial=334u;
        tf1_onp_test_monster_set(8u,(1u<<9)|334u);
        assert(native_observer_requests==0);
        identity_field[1][0].serial=333u;
        tf1_onp_test_monster_set(8u,(1u<<9)|333u);
        assert(native_observer_requests==3 && native_observer_accepted==3);
        *(uint8_t*)chain_state(0x10D0BBu)=4u;
        native_observer_requests=native_observer_accepted=0;
        assert(tf1_onp_test_special_alt_step(special_result_step,0)==1);
        tf1_onp_test_monster_set(8u,(1u<<9)|333u);
        assert(native_special_original_calls==3 && native_observer_requests==3);
        native_observer_requests=native_observer_accepted=0;
        assert(tf1_onp_test_special_alt_step(special_result_step,1)==1);
        assert(native_special_original_calls==4 && native_observer_requests==0);
        identity_field[1][0].serial=334u;
        tf1_onp_test_monster_set(8u,(1u<<9)|334u);
        assert(native_observer_requests==0);
        identity_field[1][0].serial=333u;
        tf1_onp_test_monster_set(8u,(1u<<9)|333u);
        assert(native_observer_requests==3 && native_observer_accepted==3);
        identity_field[1][0].card_id=5002u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(5002u<<8)|(333u<<23);
        for(unsigned materials=0;materials<2u;++materials) {
            *(uint8_t*)chain_state(0x10D0BAu)=materials ? 3u : 1u;
            *(uint8_t*)chain_state(0x10D0BCu)=3u;
            native_observer_requests=native_observer_accepted=0;
            assert(tf1_onp_test_valkyrion_summon(valkyrion_finish_materials)==1);
            assert(tf1_onp_test_valkyrion_summon(valkyrion_publish_result)==1);
            assert(native_observer_requests==3u+materials && native_observer_accepted==2u+2u*materials);
            tf1_onp_test_monster_set(8u,(1u<<9)|333u);
            assert(native_observer_requests==6u+materials && native_observer_accepted==4u+2u*materials);
        }
        identity_field[1][0].card_id=4362u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(4362u<<8)|(333u<<23);
        for(unsigned replaced=0;replaced<2u;++replaced) {
            assert(tf1_onp_test_spell_summon_submit(spell_summon_submit_action,TF1_OBSERVE_RITUAL_SUMMON_TAG)==17);
            if(replaced) assert(tf1_onp_test_spell_summon_submit(spell_summon_submit_action,0u)==17);
            native_observer_requests=native_observer_accepted=0;
            assert(tf1_onp_test_valkyrion_summon(valkyrion_publish_result)==1);
            assert(native_observer_requests==3 && native_observer_accepted==3u-replaced);
        }
        identity_field[1][0].card_id=6344u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(6344u<<8)|(333u<<23);
        const uint32_t tags[]={TF1_OBSERVE_RITUAL_SUMMON_TAG,TF1_OBSERVE_FUSION_SUMMON_TAG,
                               TF1_OBSERVE_REVIVAL_SUMMON_TAG,TF1_OBSERVE_BANISHED_RETURN_SUMMON_TAG};
        for(unsigned method=0;method<sizeof(tags)/sizeof(tags[0]);++method) {
            uint32_t tag=tags[method];
            assert(tf1_onp_test_spell_summon_submit(spell_summon_submit_action,tag)==17);
            native_observer_requests=native_observer_accepted=0;
            assert(tf1_onp_test_valkyrion_summon(valkyrion_publish_result)==1);
            assert(native_observer_requests==3 && native_observer_accepted==2u+(method!=0u));
        }
        identity_field[1][0].card_id=6734u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(6734u<<8)|(333u<<23);
        assert(tf1_onp_test_spell_summon_submit(spell_summon_submit_action,TF1_OBSERVE_FUSION_SUMMON_TAG)==17);
        native_observer_requests=native_observer_accepted=native_special_original_calls=0;
        assert(tf1_onp_test_valkyrion_summon(chimeratech_result_tick)==1);
        assert(native_special_original_calls==1 && native_observer_requests==3 && native_observer_accepted==3);
        identity_field[1][0].card_id=4921u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(4921u<<8)|(333u<<23);
        assert(tf1_onp_test_spell_summon_submit(spell_summon_submit_action,TF1_OBSERVE_DECK_SUMMON_TAG)==17);
        native_observer_requests=native_observer_accepted=0;
        assert(tf1_onp_test_valkyrion_summon(valkyrion_publish_result)==1);
        assert(native_observer_requests==3 && native_observer_accepted==3);
        identity_field[1][0].card_id=777u;
        *(uint32_t*)chain_state(0x10D0A4u)=1u|(777u<<8)|(333u<<23);
        *(uint8_t*)chain_state(0x10D0BBu)=2u;
        native_collector_calls=native_observer_requests=native_observer_accepted=0;
        lp[0]=5000;
        tf1_onp_dispatch_flip(1,0);
        assert(native_collector_calls==1 && native_observer_requests==0);
        tf1_onp_test_monster_set(7u,(1u<<9)|334u);
        tf1_onp_test_monster_set(8u,(1u<<9)|334u);
        assert(native_observer_requests==0);
        identity_field[1][0].serial=334u;
        tf1_onp_test_monster_set(7u,(1u<<9)|334u);
        tf1_onp_test_monster_set(8u,(1u<<9)|334u);
        assert(native_observer_requests==0);
        identity_field[1][0].serial=333u;
        tf1_onp_test_monster_set(7u,(1u<<9)|333u);
        assert(native_observer_requests==2 && native_observer_accepted==2 && lp[0]==5700);
        tf1_onp_dispatch_flip(1,0);
        assert(native_collector_calls==2 && native_observer_requests==2);
        tf1_onp_test_monster_set(8u,(1u<<9)|333u);
        assert(native_observer_requests==5 && native_observer_accepted==5 && lp[0]==6800);
        *(uint8_t*)chain_state(0x10D0BBu)=0u;
        g_tf1_duel_text_addr=0;
        /* A Flip Summon of a physically distinct second Clayman triggers the
           first Clayman's OTHER subscription; card ID equality is irrelevant. */
        memset(identity_field,0,sizeof(identity_field));
        identity_field[0][0]=(Tf1FieldIdentity){.card_id=6312,.serial=17,.player=0,.position=0};
        identity_field[0][1]=(Tf1FieldIdentity){.card_id=6312,.serial=29,.player=0,.position=1};
        lp[0]=5000;native_observer_requests=native_observer_accepted=0;
        g_tf1_duel_text_addr=(uint32_t)(uintptr_t)original_module_mock;
        *(uint8_t*)chain_state(0x10D0BBu)=2u;
        *(uint32_t*)chain_state(0x10D0A4u)=2u|(6312u<<8)|(29u<<23);
        tf1_onp_dispatch_flip(0,1);
        assert(native_observer_requests==0);
        tf1_onp_test_monster_set(7u,(1u<<10)|29u);
        assert(native_observer_requests==1 && native_observer_accepted==1 && lp[0]==5300);
        *(uint8_t*)chain_state(0x10D0BBu)=0u;
        g_tf1_duel_text_addr=0;
        g_tf1_duel_text_addr=(uint32_t)(uintptr_t)original_module_mock;
        *(uint8_t*)chain_state(0x10D0BBu)=2u;
        for(unsigned low_serial=0;low_serial<2;++low_serial) {
            identity_field[0][0].serial=(uint16_t)low_serial;
            lp[0]=5000;native_observer_requests=native_observer_accepted=0;
            tf1_onp_test_monster_set(7u,(1u<<10)|29u);
            assert(native_observer_requests==1 && native_observer_accepted==1 && lp[0]==5300);
        }
        *(uint8_t*)chain_state(0x10D0BBu)=0u;
        g_tf1_duel_text_addr=0;
        /* Two Sparkman copies: native self-Special + tagged OTHER of the
           first copy, even though both have the same printed ID 6313. */
        memset(identity_field,0,sizeof(identity_field));
        identity_field[0][0]=(Tf1FieldIdentity){.card_id=6313,.serial=17,.player=0,.position=0};
        identity_field[0][1]=(Tf1FieldIdentity){.card_id=6313,.serial=29,.player=0,.position=1};
        lp[0]=5000;native_special_original_calls=native_observer_accepted=0;
        assert(tf1_onp_dispatch_special(tf1_observe_request_event(8,6313,0,1),29,0x1234u)==1);
        assert(native_special_original_calls==1 && native_observer_accepted==1 && lp[0]==5800);
        /* Bogus actor slot and wrong serial must NOT emit a Special OTHER. */
        native_observer_requests=native_observer_accepted=0;
        assert(tf1_onp_dispatch_special(tf1_observe_request_event(8,6312,0,1),77,0)==0);
        assert(native_observer_requests==0);
        tf1_onp_forget();simulate_identity_field=0;
    }
    {
        memset(identity_field,0,sizeof(identity_field));
        simulate_identity_field=1;
        identity_field[0][1]=(Tf1FieldIdentity){.card_id=6310,.serial=29,.player=0,.position=1};
        identity_field[0][2]=(Tf1FieldIdentity){.card_id=6310,.serial=31,.player=0,.position=2};
        identity_field[1][4]=(Tf1FieldIdentity){.card_id=6310,.serial=42,.player=1,.position=4};
        for(unsigned attacker=0;attacker<2;++attacker) {
            lp[0]=lp[1]=5000;
            attack_publications=native_observer_requests=native_observer_accepted=0;
            tf1_onp_test_attack(publish_attack,observer_queue,0x12u,attacker,attacker,
                                attacker ? 4u : 1u);
            assert(attack_publications==1 && attack_native_payload==attacker);
            assert(native_observer_requests==3 && native_observer_accepted==2);
            assert(lp[0]==(attacker ? 5200 : 5100) && lp[1]==(attacker ? 5000 : 5100));
        }
        native_observer_requests=0;
        tf1_onp_test_attack(publish_attack,observer_queue,0x12u,1u,1u,3u);
        assert(attack_publications==2 && native_observer_requests==0);
        tf1_onp_test_attack(publish_attack,observer_queue,0x13u,9u,1u,4u);
        assert(attack_publications==3 && attack_native_code==0x13u && attack_native_payload==9u);
        assert(native_observer_requests==0);
        lp[0]=lp[1]=5000;
        native_observer_accepted=0;
        tf1_onp_test_damage(0x01000401u);
        assert(attack_publications==4 && attack_native_code==0x14u && attack_native_payload==0x01000401u);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert(lp[0]==5200 && lp[1]==5000);
        native_observer_requests=0;
        tf1_onp_test_damage(0x0100FF01u);
        assert(attack_publications==5 && native_observer_requests==0);
        lp[0]=lp[1]=5000;
        native_observer_accepted=0;
        /* Destroyed is the other side's slot 4, not the effect owner. */
        tf1_onp_test_destroy(0x748000u | (4u<<10) | (1u<<9) | 42u);
        assert(attack_publications==6 && attack_native_code==0x16u);
        assert(attack_native_payload==(0x748000u | (4u<<10) | (1u<<9) | 42u));
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert(lp[0]==5200 && lp[1]==5000);
        native_observer_requests=0;
        tf1_onp_test_destroy(0x740000u | (4u<<10) | (1u<<9) | 42u);
        tf1_onp_test_destroy(0x748000u | (4u<<10) | (1u<<9) | 43u);
        assert(attack_publications==8 && native_observer_requests==0);
        lp[0]=lp[1]=5000;
        native_observer_accepted=0;
        tf1_onp_test_departure(0x740000u | (4u<<10) | (1u<<9) | 42u);
        assert(attack_publications==9 && attack_native_code==0x1Bu);
        assert(native_observer_requests==3 && native_observer_accepted==0);
        tf1_onp_test_departure(0x748000u | (4u<<10) | (1u<<9) | 42u);
        assert(attack_publications==10 && native_observer_requests==9 && native_observer_accepted==4);
        assert(lp[0]==5400 && lp[1]==5000);
        tf1_onp_test_departure(0x748000u | (4u<<10) | (1u<<9) | 43u);
        assert(attack_publications==11 && native_observer_requests==9);
        tf1_onp_test_departure((15u<<19) | 0x8000u | (4u<<10) | (1u<<9) | 42u);
        tf1_onp_test_departure((13u<<19) | 0x8000u | (4u<<10) | (1u<<9) | 42u);
        assert(attack_publications==13 && native_observer_requests==21 && native_observer_accepted==6);
        unsigned accepted_before_covered=native_observer_accepted;
        covered_position_subject=1;
        tf1_onp_test_departure(0x748000u | (4u<<10) | (1u<<9) | 42u);
        covered_position_subject=0;
        assert(attack_publications==14 && native_observer_accepted>accepted_before_covered);
        attack_publications-=3;
        native_observer_requests=native_observer_accepted=0;
        lp[0]=lp[1]=5000;
        g_tf1_duel_text_addr=(uint32_t)(uintptr_t)original_module_mock;
        uint16_t *packet=(uint16_t*)((uintptr_t)original_module_mock+0x10D0C0u);
        uint32_t *phase=(uint32_t*)((uintptr_t)original_module_mock+0x10D8D0u);
        packet[0]=0x8034u; packet[1]=4u; *phase=2u;
        position_mode=1;
        tf1_onp_test_position(original_position_consumer);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert(lp[0]==5200 && lp[1]==5000);
        position_mode=0;
        tf1_onp_test_position(original_position_consumer);
        position_mode=2;
        tf1_onp_test_position(original_position_consumer);
        --identity_field[1][4].serial;
        assert(attack_publications==11 && native_observer_requests==3);
        hide_position_subject=1;
        position_mode=1;
        tf1_onp_test_position(original_position_consumer);
        hide_position_subject=0;
        assert(position_calls==4 && native_observer_requests==5);
        assert(native_observer_accepted==4 && lp[0]==5400 && lp[1]==5000);
        hide_position_subject=1;
        tf1_onp_test_reveal(original_reveal_update,1u,4u,1u);
        hide_position_subject=0;
        tf1_onp_test_reveal(original_reveal_update,1u,4u,0u);
        tf1_onp_test_reveal(original_reveal_update,1u,4u,1u);
        assert(reveal_updates==3 && attack_publications==11 && native_observer_requests==8);
        assert(native_observer_accepted==6 && lp[0]==5600 && lp[1]==5000);
        lp[0]=8000; lp[1]=8000;
        native_observer_requests=native_observer_accepted=0;
        packet[0]=0x8025u; packet[2]=1u; *phase=4u;
        damage_delta=0;
        tf1_onp_test_damage_commit(original_damage_consumer);
        damage_delta=250;
        packet[2]=0u;
        expected_damage_code=0x10u;
        tf1_onp_test_damage_commit(original_damage_consumer);
        packet[2]=1u;
        expected_damage_code=0x0Fu;
        tf1_onp_test_damage_commit(original_damage_consumer);
        assert(damage_calls==3 && native_observer_requests==6 && native_observer_accepted==6);
        assert(lp[0]==8400 && lp[1]==7700);
        native_observer_requests=native_observer_accepted=0;
        packet[0]=0x8024u; packet[2]=4u; *phase=4u;
        expected_damage_code=0x11u;
        gain_delta=0;
        tf1_onp_test_lp_gain(original_gain_consumer);
        gain_delta=250;
        tf1_onp_test_lp_gain(original_gain_consumer);
        assert(gain_calls==2 && native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==8600 && lp[1]==8050);
        native_observer_requests=native_observer_accepted=0;
        uint32_t *turn=(uint32_t*)((uintptr_t)original_module_mock+0x111C60u);
        *turn=1u;
        tf1_onp_test_battle_end(0x17u,1u);
        tf1_onp_test_battle_end(0x16u,0u);
        tf1_onp_test_battle_end(0x17u,0u);
        assert(attack_publications==14 && attack_native_code==0x17u && attack_native_payload==0u);
        assert(native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==8800 && lp[1]==8150);
        native_observer_requests=native_observer_accepted=0;
        uint32_t set_descriptor=6310u|(31u<<22);
        tf1_onp_test_set(original_set,1u,7u,&set_descriptor,1u);
        tf1_onp_test_set(original_set,1u,7u,&set_descriptor,0u);
        tf1_onp_test_set(original_set,1u,7u,&set_descriptor,0u);
        assert(set_calls==3 && native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==9000 && lp[1]==8250);
        packet[0]=0x41u; packet[2]=15u; packet[3]=0u; *phase=1u;
        *(uint32_t *)((uintptr_t)original_module_mock+0x10D8CCu)=1u;
        for(unsigned matching=0; matching<2u; ++matching) {
            lp[0]=lp[1]=17000+(int)matching;
            native_observer_requests=native_observer_accepted=0;
            identity_field[1][7]=(Tf1FieldIdentity){0};
            packet[1]=((matching ? 62u : 60u)<<6)|(TF1_ZONE_GRAVEYARD<<1);
            tf1_onp_test_set(original_set,1u,7u,&set_descriptor,0u);
            assert(native_observer_requests==3 && native_observer_accepted==3);
        }


        lp[0]=lp[1]=5000;
        native_observer_requests=native_observer_accepted=0;
        g_tf1_duel_text_addr=(uint32_t)(uintptr_t)original_module_mock;
        for(unsigned player=0;player<2;++player) {
            uint32_t descriptor=6310u|((21u-player)<<22)|(player<<13);
            uint32_t *state=graveyard_state(player);
            state[TF1_DUEL_GRAVEYARD_COUNT_OFFSET/4]=1;
            state[TF1_DUEL_GRAVEYARD_ARRAY_OFFSET/4]=6310u|(99u<<22);
            placement_mode=0;
            tf1_onp_test_graveyard(place_in_graveyard,&descriptor);
            placement_mode=2;
            tf1_onp_test_graveyard(place_in_graveyard,&descriptor);
            placement_mode=1;
            assert(native_observer_requests==3u*player);
            tf1_onp_test_graveyard(place_in_graveyard,&descriptor);
            assert(native_observer_requests==3u*(player+1));
            assert(state[TF1_DUEL_GRAVEYARD_ARRAY_OFFSET/4]==(6310u|(99u<<22)));
        }
        assert(placement_calls==6 && native_observer_accepted==6);
        assert(lp[0]==5400 && lp[1]==5200);
        lp[0]=lp[1]=5000;
        native_observer_requests=native_observer_accepted=0;
        for(unsigned player=0;player<2;++player) {
            uint32_t *state=graveyard_state(player);
            state[TF1_DUEL_DECK_COUNT_OFFSET/4]=1;
            state[TF1_DUEL_DECK_ARRAY_OFFSET/4]=6310u|(70u<<22)|(player<<13);
            draw_suppressed=1;
            tf1_onp_test_draw(draw_into_hand,player);
            draw_suppressed=0;
            tf1_onp_test_draw(draw_into_hand,player);
            tf1_onp_test_draw(draw_into_hand,player);
            assert(state[TF1_DUEL_HAND_COUNT_OFFSET/4]==1);
        }
        assert(draw_calls==6 && native_observer_requests==6 && native_observer_accepted==6);
        assert(lp[0]==5400 && lp[1]==5200);
        native_observer_requests=native_observer_accepted=0;
        uint32_t hand_descriptor=6310u|(71u<<22)|0x2000u;
        uint32_t empty_descriptor=0;
        tf1_onp_test_hand(move_to_hand,1u,&empty_descriptor);
        tf1_onp_test_hand(move_to_hand,1u,&hand_descriptor);
        assert(hand_calls==2 && native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==5600 && lp[1]==5300);
        {
            uint16_t *hand_packet=chain_state(0x10D0C0u);
            uint32_t *hand_phase=chain_state(0x10D8D0u);
            uint32_t *hand_active=chain_state(0x10D8CCu);
            uint32_t *hand_count=&((uint32_t*)chain_state(TF1_DUEL_PLAYER_STATE_OFFSET+TF1_DUEL_PLAYER_STATE_STRIDE))[TF1_DUEL_HAND_COUNT_OFFSET/4];
            uint16_t old_packet[4];
            memcpy(old_packet,hand_packet,sizeof(old_packet));
            unsigned old_count=*hand_count, old_phase=*hand_phase, old_active=*hand_active;
            const unsigned source_locations[]={0u,9u,0u,
                TF1_ZONE_FUSION_DECK,TF1_ZONE_DECK+32u,TF1_ZONE_GRAVEYARD,TF1_ZONE_BANISHED+32u,
                0u,9u,0u,
                TF1_ZONE_FUSION_DECK,TF1_ZONE_DECK,TF1_ZONE_GRAVEYARD|256u,TF1_ZONE_BANISHED|256u,
                TF1_ZONE_FUSION_DECK,TF1_ZONE_DECK,TF1_ZONE_GRAVEYARD,TF1_ZONE_BANISHED,
                0u,9u,TF1_ZONE_BANISHED,TF1_ZONE_DECK,17u,18u,19u};
            uint32_t *battle=chain_state(0x10C5A0u), *buffer=chain_state(0x10C664u);
            uint32_t old_battle[9], old_buffer[10];
            memcpy(old_battle,battle,sizeof(old_battle));
            memcpy(old_buffer,buffer,sizeof(old_buffer));
            for(unsigned k=0;k<sizeof(source_locations)/sizeof(source_locations[0]);++k) {
                unsigned accepted=native_observer_accepted;
                lp[0]=16600+(int)k;
                lp[1]=16600+(int)k;
                *hand_phase=0u;
                *hand_active=1u;
                hand_packet[0]=0x40u;
                hand_packet[1]=(source_locations[k]<<1)|(k&1u);
                hand_packet[2]=((k==2u ? TF1_ZONE_GRAVEYARD : TF1_ZONE_HAND)<<1)|1u;
                hand_packet[3]=0u;
                if(k>=7u) {
                    unsigned command=k==8u || k>=14u ? 0x46u : 0x31u;
                    *hand_phase=command==0x46u ? 3u : 2u;
                    hand_packet[0]=0x8000u|command;
                    hand_packet[1]=source_locations[k];
                    hand_packet[2]=TF1_ZONE_HAND;
                    hand_packet[3]=k==9u ? 142u : 143u;
                }
                if(k>=18u && k<=21u) {
                    *hand_phase=1u;
                    hand_packet[0]=0x41u;
                    hand_packet[1]=((k==21u ? 142u : 143u)<<6)|(source_locations[k]<<1)|(k&1u);
                    hand_packet[2]=(TF1_ZONE_HAND<<1)|1u;
                    hand_packet[3]=0u;
                }
                if(k>=22u) {
                    unsigned role=k==23u ? 1u : 0u;
                    battle[role]=1u;
                    battle[role^1u]=0u;
                    battle[7]=17u;
                    battle[8]=18u;
                    buffer[5u*role]=0u;
                    *hand_phase=2u;
                    hand_packet[0]=0x8032u;
                    hand_packet[1]=source_locations[k];
                    hand_packet[2]=TF1_ZONE_HAND;
                    hand_packet[3]=0u;
                }
                tf1_onp_test_hand(move_to_hand,1u,&hand_descriptor);
                assert(native_observer_accepted==accepted+3u);
                assert(lp[0]==16800+(int)k && lp[1]==16700+(int)k);
                *hand_count=old_count;
            }
            memcpy(battle,old_battle,sizeof(old_battle));
            memcpy(buffer,old_buffer,sizeof(old_buffer));
            memcpy(hand_packet,old_packet,sizeof(old_packet));
            *hand_phase=old_phase;
            *hand_active=old_active;
            lp[0]=5600;lp[1]=5300;
        }
        native_observer_requests=native_observer_accepted=0;
        tf1_onp_test_discard(0x1Eu,0xE000u|0x200u|143u);
        tf1_onp_test_discard(0x1Du,0xE000u|0x200u|144u);
        tf1_onp_test_discard(0x1Du,0xF000u|0x200u|143u);
        assert(attack_publications==17 && attack_native_code==0x1Du);
        assert(native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==5800 && lp[1]==5400);
        tf1_onp_test_discard(0x1Du,0xE000u|0x200u|143u);
        assert(native_observer_requests==6 && native_observer_accepted==3);
        native_observer_requests=native_observer_accepted=0;
        tf1_onp_test_banish(move_to_banished,banished_visibility,&empty_descriptor,1u);
        tf1_onp_test_banish(move_to_banished,banished_visibility,&hand_descriptor,1u);
        assert(banish_calls==2 && native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==6000 && lp[1]==5500);
        banish_visible=1u;
        tf1_onp_test_banish(move_to_banished,banished_visibility,&hand_descriptor,0u);
        assert(banish_calls==3 && native_observer_requests==6 && native_observer_accepted==6);
        assert(lp[0]==6200 && lp[1]==5600);
        native_observer_requests=native_observer_accepted=0;
        uint32_t *relation_active=(uint32_t*)((uintptr_t)original_module_mock+0x10D8CCu);
        expected_relation_class=10u;
        packet[0]=0x42u; packet[1]=1u<<8; packet[2]=(4u<<8)|1u; packet[3]=10u;
        *phase=1u; *relation_active=1u;
        relation_mode=0;
        tf1_onp_test_relation(original_relation_consumer);
        assert(native_observer_requests==0 && *relation_active==1u);
        relation_mode=2;
        tf1_onp_test_relation(original_relation_consumer);
        assert(native_observer_requests==0 && native_observer_accepted==0);
        --identity_field[1][4].serial;
        *relation_active=1u;
        relation_mode=3;
        tf1_onp_test_relation(original_relation_consumer);
        assert(native_observer_requests==0 && *relation_active==0u);
        *relation_active=1u;
        relation_mode=1;
        tf1_onp_test_relation(original_relation_consumer);
        assert(relation_calls==4 && native_observer_accepted==3);
        *relation_active=1u;
        tf1_onp_test_relation(original_relation_consumer);
        assert(relation_calls==5 && native_observer_accepted==3);
        assert(lp[0]==6400 && lp[1]==5700);
        expected_relation_class=11u;
        packet[3]=11u;
        *relation_active=1u;
        tf1_onp_test_relation(original_relation_consumer);
        assert(relation_calls==6 && native_observer_accepted==6);
        assert(lp[0]==6600 && lp[1]==5800);
        lp[0]=6400; lp[1]=5700;
        native_observer_requests=native_observer_accepted=0;
        *(uint32_t*)((uintptr_t)original_module_mock+0x10C5A0u)=1u;
        *(uint32_t*)((uintptr_t)original_module_mock+0x10C5BCu)=4u;
        tf1_onp_test_battle_step(0x13u,1u);
        tf1_onp_test_battle_step(0x12u,0u);
        assert(native_observer_requests==0);
        tf1_onp_test_battle_step(0x13u,0u);
        assert(attack_native_code==0x13u && attack_native_payload==0u);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert(lp[0]==6600 && lp[1]==5700);
        native_observer_requests=native_observer_accepted=0;
        tf1_onp_test_calculation(0x0Eu,0x12345678u);
        assert(native_observer_requests==0);
        tf1_onp_test_calculation(0x0Du,0x12345678u);
        assert(attack_native_code==0x0Du && attack_native_payload==0x12345678u);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert(lp[0]==6800 && lp[1]==5700);
        native_observer_requests=native_observer_accepted=0;
        expected_damage_code=0x0Eu;
        tf1_onp_test_pending_damage(0x0Eu,1u<<21);
        tf1_onp_test_pending_damage(0x0Fu,(1u<<21)|250u);
        assert(native_observer_requests==0);
        tf1_onp_test_pending_damage(0x0Eu,(1u<<21)|250u);
        assert(attack_native_code==0x0Eu && attack_native_payload==((1u<<21)|250u));
        assert(native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==7000 && lp[1]==5800);
        native_observer_requests=native_observer_accepted=0;
        packet[0]=0x8054u;
        *relation_active=1u; *phase=0u;
        relation_mode=1;
        tf1_onp_test_shuffle(original_relation_consumer);
        *relation_active=1u; *phase=1u;
        relation_mode=0;
        tf1_onp_test_shuffle(original_relation_consumer);
        assert(native_observer_requests==0);
        relation_mode=1;
        tf1_onp_test_shuffle(original_relation_consumer);
        assert(native_observer_requests==3 && native_observer_accepted==3);
        assert(lp[0]==7200 && lp[1]==5900);
        native_observer_requests=native_observer_accepted=0;
        tf1_onp_test_summon_attempt(0x20u,(4u<<10)|(1u<<9)|43u);
        assert(native_observer_requests==0);
        *(uint8_t*)chain_state(0x10D0BBu)=4u;
        *(uint32_t*)chain_state(0x10D0A4u)=9u|(6310u<<8)|(42u<<23);
        identity_field[1][4].serial=43u;
        tf1_onp_test_summon_attempt(0x21u,(4u<<10)|(1u<<9)|43u);
        assert(native_observer_requests==0 && attack_native_code==0x21u);
        *(uint8_t*)chain_state(0x10D0BBu)=2u;
        tf1_onp_test_summon_attempt(0x20u,(4u<<10)|(1u<<9)|43u);
        assert(native_observer_requests==0 && attack_native_code==0x20u);
        *(uint8_t*)chain_state(0x10D0BBu)=1u;
        tf1_onp_test_summon_attempt(0x1Fu,(4u<<10)|(1u<<9)|43u);
        assert(native_observer_requests==0 && attack_native_code==0x1Fu);
        identity_field[1][4].serial=42u;
        for(unsigned code=0x1Fu;code<=0x21u;++code) {
            *(uint8_t*)chain_state(0x10D0BBu)=code==0x21u ? 4u : code-0x1Eu;
            tf1_onp_test_summon_attempt(code,(4u<<10)|(1u<<9)|42u);
            assert(attack_native_code==code && attack_native_payload==((4u<<10)|(1u<<9)|42u));
        }
        *(uint8_t*)chain_state(0x10D0BBu)=0u;
        assert(native_observer_requests==9 && native_observer_accepted==6);
        assert(lp[0]==7800 && lp[1]==5900);
        native_observer_requests=native_observer_accepted=0;
        hide_position_subject=1;
        tf1_onp_test_summon_attempt(0x20u,(4u<<10)|(1u<<9)|42u);
        hide_position_subject=0;
        assert(native_observer_requests==2 && native_observer_accepted==0);
        assert(lp[0]==7800 && lp[1]==5900);
        native_observer_requests=native_observer_accepted=0;
        Tf1EffectContext *link=chain_state(0x10CCE0u);
        uint32_t *cursor=chain_state(0x10CE64u);
        *(uint32_t*)chain_state(0x10CE60u)=1;
        *(uint32_t*)chain_state(0x10CF7Cu)=6;
        *cursor=0;
        *link=(Tf1EffectContext){.card_id=6310,.source_event=0x8009,.runtime_flags=(42u<<6)|1u};
        assert(tf1_onp_test_chain_link(chain_selector)==1);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert(lp[0]==8000 && lp[1]==5900);
        native_observer_requests=native_observer_accepted=0;
        *cursor=0;
        link->runtime_flags=(43u<<6)|1u;
        assert(tf1_onp_test_chain_link(chain_selector)==1);
        assert(native_observer_requests==3 && native_observer_accepted==0);
        native_observer_requests=0;
        for(unsigned code=0x25u;code<=0x27u;++code) {
            *cursor=0;
            link->source_event=0x8009u|(code<<6);
            assert(tf1_onp_test_chain_link(chain_selector)==1);
            assert(native_observer_requests==0);
        }
        *cursor=0;
        link->source_event=0x8009;
        link->runtime_flags=42u<<6;
        assert(tf1_onp_test_chain_link(chain_selector)==1);
        assert(native_observer_requests==0);
        *cursor=0;
        link->runtime_flags=(42u<<6)|1u;
        assert(tf1_onp_test_chain_link(chain_selector_reject)==1);
        assert(native_observer_requests==0 && chain_selector_calls==7);
        *(uint32_t*)chain_state(0x10CE60u)=2;
        link[1]=(Tf1EffectContext){.card_id=6310,.runtime_flags=258u<<6};
        assert(tf1_onp_test_chain_resolution(chain_resolver,link+1,link)==0x7E);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert((link->runtime_flags&15u)==15u);
        native_observer_requests=native_observer_accepted=0;
        assert(tf1_onp_test_chain_resolution(chain_resolver,link+1,link)==0x7E);
        assert(tf1_onp_test_chain_resolution(chain_resolver,link+1,NULL)==0x7E);
        assert(native_observer_requests==0 && chain_resolver_calls==3);
        for(unsigned code=0x25u;code<=0x27u;++code) {
            link->source_event=0x8009u|(code<<6);
            link->runtime_flags=(42u<<6)|1u;
            assert(tf1_onp_test_chain_resolution(chain_resolver,link+1,link)==0x7E);
            assert((link->runtime_flags&15u)==15u);
            assert(native_observer_requests==0);
        }
        link->source_event=0x8009u;
        *(uint32_t*)chain_state(0x10CE60u)=1;
        link->runtime_flags=(42u<<6)|1u;
        assert(tf1_onp_test_chain_resolution(chain_resolver,link,NULL)==0x7E);
        assert(native_observer_requests==0);
        chain_resolver_result=0;
        assert(tf1_onp_test_chain_resolution(chain_resolver,link,NULL)==0);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        native_observer_requests=native_observer_accepted=0;
        link->runtime_flags|=2u;
        assert(tf1_onp_test_chain_resolution(chain_resolver,link,NULL)==0);
        link->runtime_flags&=~2u;
        link->source_event|=0x27u<<6;
        assert(tf1_onp_test_chain_resolution(chain_resolver,link,NULL)==0);
        assert(native_observer_requests==0 && chain_resolver_calls==10);
        Tf1EffectContext pre_replay=*link;
        *link=(Tf1EffectContext){.card_id=6310,.source_event=0x8009u,.runtime_flags=(42u<<6)|1u};
        chain_resolver_result=127;
        assert(tf1_onp_test_chain_replay(chain_resolver,link,NULL)==127);
        assert(native_observer_requests==0);
        chain_resolver_result=0;
        assert(tf1_onp_test_chain_replay(chain_resolver,link+1,NULL)==0);
        assert(native_observer_requests==0);
        assert(tf1_onp_test_chain_replay(chain_resolver,link,NULL)==0);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        native_observer_requests=native_observer_accepted=0;
        *link=pre_replay;
        Tf1EffectContext pre_receive=*link;
        for(unsigned mode=0;mode<7u;++mode) {
            *link=(Tf1EffectContext){.card_id=6310,.source_event=0x8009u,.runtime_flags=(42u<<6)|1u};
            *(uint32_t*)chain_state(0x10CF84u)=6u;
            *(uint32_t*)chain_state(0x10CF88u)=mode==6u ? 0u : 0x80u;
            *(uint32_t*)chain_state(0x111C7Cu)=1u;
            *(uint32_t*)chain_state(0x10C084u)=mode==5u;
            chain_read_length=mode==1u ? 2 : mode==2u ? 24 : 26;
            chain_received_command=mode==3u ? 0x18u : 0x19u;
            chain_replaces_identity=mode==4u;
            assert(tf1_onp_test_chain_receive(chain_receive,chain_read)==1);
            assert(native_observer_requests==(mode==0u ? 3u : 0u));
            assert(native_observer_accepted==(mode==0u ? 2u : 0u));
            native_observer_requests=native_observer_accepted=0;
        }
        *(uint32_t*)chain_state(0x10CE60u)=2u;
        for(unsigned mode=0;mode<4u;++mode) {
            link[0]=(Tf1EffectContext){.card_id=6310,.source_event=0x8009u,.runtime_flags=(42u<<6)|1u};
            link[1]=link[0];
            link[1].runtime_flags=(43u<<6)|1u;
            *(uint32_t*)chain_state(0x10CF88u)=0x80u;
            chain_read_length=mode==3u ? 48 : 50;
            chain_replaces_identity=mode==2u;
            chain_negates_previous=mode!=1u;
            assert(tf1_onp_test_chain_receive(chain_receive,chain_read)==1);
            assert(native_observer_requests==(mode==0u ? 6u : mode==3u ? 0u : 3u));
            assert(native_observer_accepted==(mode==0u ? 2u : 0u));
            native_observer_requests=native_observer_accepted=0;
        }
        chain_negates_previous=chain_replaces_identity=0u;
        *(uint32_t*)chain_state(0x10CE60u)=1u;
        *link=pre_receive;
        *(uint32_t*)chain_state(0x111C7Cu)=0u;
        Tf1EffectContext saved_source=*link;
        int previous_lp[]={lp[0],lp[1]};
        *(uint32_t*)chain_state(0x10CE60u)=3;
        link[0]=(Tf1EffectContext){.card_id=6310,.source_event=0x8009u,.runtime_flags=(42u<<6)|1u};
        link[1]=(Tf1EffectContext){.card_id=6310,.source_event=0x8009u,.runtime_flags=(43u<<6)|1u};
        link[2]=(Tf1EffectContext){.card_id=6001,.runtime_flags=258u<<6,.event_payload=1u};
        assert(tf1_onp_test_chain_resolution(ancestor_chain_resolver,link+2,link+1)==0x7E);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        assert((link[0].runtime_flags&15u)==15u && (link[1].runtime_flags&15u)==1u);
        assert(tf1_onp_test_chain_resolution(ancestor_chain_resolver,link+2,link+1)==0x7E);
        assert(native_observer_requests==3 && native_observer_accepted==2);
        uint32_t *chain_depth=chain_state(0x10CE60u);
        *chain_depth=16u;
        link[0].runtime_flags=(42u<<6)|1u;
        link[15]=link[2];
        for(unsigned i=2;i<15u;++i) link[i]=link[1];
        link[15].event_payload=14u;
        assert(tf1_onp_test_chain_resolution(ancestor_chain_resolver,link+15,link+14)==0x7E);
        assert(native_observer_requests==6 && native_observer_accepted==4);
        native_observer_requests=native_observer_accepted=0;
        lp[0]=previous_lp[0]; lp[1]=previous_lp[1];
        *(uint32_t*)chain_state(0x10CE60u)=1;
        *link=saved_source;
        *(uint32_t*)chain_state(0x111C60u)=1;
        unsigned published_before=attack_publications;
        tf1_onp_test_main_end(4u,0u);
        tf1_onp_test_main_end(3u,1u);
        assert(native_observer_requests==0);
        tf1_onp_test_main_end(3u,0u);
        assert(attack_publications==published_before+3);
        assert(attack_native_code==3u && attack_native_payload==0u);
        assert(native_observer_requests==3 && native_observer_accepted==3);
        tf1_onp_test_main_end_alt(3u,1u);
        assert(native_observer_requests==3);
        tf1_onp_test_main_end_alt(3u,0u);
        assert(attack_publications==published_before+5);
        assert(native_observer_requests==6 && native_observer_accepted==6);
        published_before+=2;
        native_observer_requests=native_observer_accepted=3;
        tf1_onp_test_main_final(3u,0u);
        tf1_onp_test_main_final(4u,1u);
        assert(native_observer_requests==3);
        tf1_onp_test_main_final(4u,0u);
        assert(attack_publications==published_before+6);
        assert(attack_native_code==4u && attack_native_payload==0u);
        assert(native_observer_requests==6 && native_observer_accepted==6);
        tf1_onp_test_draw_phase(0x19u,0u);
        tf1_onp_test_draw_phase(1u,1u);
        assert(native_observer_requests==6);
        tf1_onp_test_draw_phase(1u,0u);
        assert(attack_publications==published_before+9);
        assert(attack_native_code==1u && attack_native_payload==0u);
        assert(native_observer_requests==9 && native_observer_accepted==9);
        native_observer_requests=native_observer_accepted=0;
        packet[0]=0x8034u; packet[1]=4u; *phase=2u;
        position_mode=3u;
        tf1_onp_test_position(original_position_consumer);
        assert(native_observer_requests==4 && native_observer_accepted==4);
        tf1_onp_test_reveal(original_reveal_update,1u,4u,0u);
        assert(native_observer_requests==6 && native_observer_accepted==6);
        position_mode=4u;
        tf1_onp_test_position(original_position_consumer);
        assert(native_observer_requests==12 && native_observer_accepted==10);
        position_mode=0u;
        tf1_onp_test_position(original_position_consumer);
        assert(native_observer_requests==12 && native_observer_accepted==10);
        native_observer_requests=native_observer_accepted=6;
        covered_position_subject=0;
        tf1_onp_test_reveal(original_reveal_update,1u,4u,0u);
        assert(native_observer_requests==6);
        covered_position_subject=1;
        unsigned set_payload=(4u<<10)|(1u<<9)|42u;
        tf1_onp_test_monster_set(6u,set_payload);
        tf1_onp_test_monster_set(9u,set_payload+1u);
        tf1_onp_test_monster_set(9u,set_payload|0x8000u);
        assert(native_observer_requests==6);
        tf1_onp_test_monster_set(9u,set_payload);
        assert(native_observer_requests==8 && native_observer_accepted==8);
        assert(attack_native_code==9u && attack_native_payload==set_payload);
        covered_position_subject=0;
        tf1_onp_test_monster_set(9u,set_payload);
        assert(native_observer_requests==8);
        uint32_t battle_reveal=(1u<<31)|(0x15u<<25)|(1u<<21)|(4u<<16)|6310u;
        assert(tf1_onp_test_battle_reveal(battle_reveal,43u,0u)==1);
        assert(native_observer_requests==8);
        assert(tf1_onp_test_battle_reveal(battle_reveal,42u,0u)==1);
        assert(original_battle_reveal_calls==2);
        assert(native_observer_requests==11 && native_observer_accepted==10);
        covered_position_subject=1;
        assert(tf1_onp_test_battle_reveal(battle_reveal,42u,0u)==1);
        assert(original_battle_reveal_calls==3);
        assert(native_observer_requests==13 && native_observer_accepted==10);
        covered_position_subject=0;
        identity_field[1][5]=(Tf1FieldIdentity){.card_id=5535,.serial=55,.player=1,.position=5};
        assert(tf1_onp_test_forced_activation(original_forced_queue,0xC405159Fu,56u)==17);
        assert(native_observer_requests==13);
        assert(tf1_onp_test_forced_activation(original_forced_queue,0xC405159Fu,55u)==17);
        assert(native_observer_requests==16 && native_observer_accepted==12 && original_forced_calls==2);
        assert(tf1_onp_test_proxy(0xC64E1567u,511u,0u)==0);
        assert(native_observer_requests==16);
        assert(tf1_onp_test_proxy(0xC64E1567u,258u,0u)==1);
        assert(native_observer_requests==19 && native_observer_accepted==12 && original_proxy_calls==2);
        uint32_t *proxy_gy=graveyard_state(1u);
        uint32_t *proxy_entries=proxy_gy+TF1_DUEL_GRAVEYARD_ARRAY_OFFSET/4;
        proxy_gy[TF1_DUEL_GRAVEYARD_COUNT_OFFSET/4]=2;
        proxy_entries[0]=0x1567u|(130u<<22);
        proxy_entries[1]=0x1567u|(129u<<22);
        assert(tf1_onp_test_proxy(0xC64E1567u,258u,0u)==1);
        assert(native_observer_requests==22 && native_observer_accepted==15 && original_proxy_calls==3);
        *link=(Tf1EffectContext){.card_id=0x1567u,.source_event=0xA8DDu,.runtime_flags=(258u<<6)|1u};
        assert(tf1_onp_test_chain_resolution(chain_resolver,link,NULL)==0);
        assert(native_observer_requests==25 && native_observer_accepted==18);
        proxy_entries[1]=0x1568u|(129u<<22);
        assert(tf1_onp_test_proxy(0xC64E1567u,258u,0u)==1);
        assert(native_observer_requests==28 && native_observer_accepted==18);
        proxy_gy[TF1_DUEL_GRAVEYARD_COUNT_OFFSET/4]=UINT32_MAX;
        assert(tf1_onp_test_proxy(0xC64E1567u,258u,0u)==1);
        assert(native_observer_requests==31 && native_observer_accepted==18);
        proxy_gy[TF1_DUEL_GRAVEYARD_COUNT_OFFSET/4]=0;
        packet[0]=0x803Du; packet[1]=0x0401u; packet[2]=0x0300u;
        *phase=0u; *relation_active=1u;
        identity_field[0][3]=(Tf1FieldIdentity){0};
        unsigned before_control=native_observer_requests;
        unsigned moving_serial=identity_field[1][4].serial;
        tf1_onp_test_control(original_control_consumer);
        assert(*phase==1u && native_observer_requests==before_control);
        assert(identity_field[1][4].serial==moving_serial && identity_field[0][3].card_id==0);
        tf1_onp_test_control(original_control_consumer);
        assert(native_observer_requests==before_control+3 && native_observer_accepted==21);
        tf1_onp_test_control(original_control_consumer);
        assert(native_observer_requests==before_control+3);
        assert(identity_field[0][3].serial==moving_serial && identity_field[1][4].card_id==0);
        identity_field[0][3]=(Tf1FieldIdentity){.card_id=6310,.serial=42,.player=0,.position=3};
        identity_field[1][4]=(Tf1FieldIdentity){.card_id=6310,.serial=77,.player=1,.position=4};
        packet[0]=0x803Eu; packet[1]=0x0401u; packet[2]=0x0300u;
        *relation_active=1u;
        *phase=0u;
        tf1_onp_test_exchange(original_exchange_consumer);
        assert(native_observer_requests==before_control+3);
        *phase=2u;
        packet[3]=6310u;
        *(uint16_t*)chain_state(0x10D8D8u)=6310u;
        graveyard_state(1u)[(TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+4u*TF1_DUEL_FIELD_CARD_STRIDE)/4]=21u<<22;
        graveyard_state(0u)[(TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+3u*TF1_DUEL_FIELD_CARD_STRIDE)/4]=(38u<<22)|(1u<<13);
        tf1_onp_test_exchange(original_exchange_consumer);
        assert(native_observer_requests==before_control+11 && native_observer_accepted==29);
        tf1_onp_test_exchange(original_exchange_consumer);
        assert(native_observer_requests==before_control+11);
        packet[0]=0x8056u;
        *relation_active=1;
        uint32_t milled_descriptor=6310u|(1u<<13)|(128u<<22);
        placement_mode=0;
        tf1_onp_test_graveyard(place_in_graveyard,&milled_descriptor);
        assert(native_observer_requests==before_control+11);
        placement_mode=1;
        tf1_onp_test_graveyard(place_in_graveyard,&milled_descriptor);
        assert(native_observer_requests==before_control+19);
        packet[0]=0x8031u;
        tf1_onp_test_graveyard(place_in_graveyard,&milled_descriptor);
        assert(native_observer_requests==before_control+23);
        /* Public chain source categories are captured independently of the owner. */
        unsigned category_accepted=native_observer_accepted;
        public_chain_source=1;
        uint16_t sources[]={4844,5799};
        for(unsigned category=0;category<2;++category) {
            identity_field[1][5]=(Tf1FieldIdentity){
                .card_id=sources[category],.serial=77,.player=1,.position=5};
            *(uint32_t*)chain_state(0x10CF7Cu)=6;
            *cursor=0;
            *link=(Tf1EffectContext){
                .card_id=sources[category],.source_event=0x800B,.runtime_flags=(77u<<6)|1u};
            assert(tf1_onp_test_chain_link(chain_selector)==1);
            assert(native_observer_accepted==category_accepted+8u*(category+1u));
        }
        link->source_event|=3u<<12;
        *cursor=0;
        assert(tf1_onp_test_chain_link(chain_selector)==1);
        assert(native_observer_accepted==category_accepted+24u);
        link->source_event^=1u<<12;
        *cursor=0;
        assert(tf1_onp_test_chain_link(chain_selector)==1);
        assert(native_observer_accepted==category_accepted+28u);
        link->source_event&=~(3u<<12);
        category_accepted+=12u;
        unsigned before_replacement=native_observer_requests;
        ++identity_field[1][5].serial;
        *cursor=0;
        assert(tf1_onp_test_chain_link(chain_selector)==1);
        assert(native_observer_requests>before_replacement);
        assert(native_observer_accepted==category_accepted+16u);
        --identity_field[1][5].serial;
        Tf1FieldIdentity previous_copy_slot=identity_field[1][5];
        int previous_copy_lp[2]={lp[0],lp[1]};
        unsigned previous_requests=native_observer_requests,previous_accepted=native_observer_accepted;
        identity_field[1][5]=(Tf1FieldIdentity){.card_id=6206,.serial=77,.player=1,.position=5};
        Tf1EffectContext copied={.card_id=4844,.source_event=0x800Bu,.runtime_flags=77u<<6};
        Tf1EffectContext previous_spell={.card_id=4844,.source_event=0x800Du,.runtime_flags=80u<<6};
        native_observer_requests=native_observer_accepted=copied_calls=0;
        copied_result=127u;
        assert(tf1_onp_test_copied_spell_resolution(copied_spell_resolver,&copied,&previous_spell)==127);
        copied_result=0u;
        previous_spell.source_event^=1u;
        assert(tf1_onp_test_copied_spell_resolution(copied_spell_resolver,&copied,&previous_spell)==0);
        previous_spell.source_event^=1u;
        identity_field[1][5].serial=78u;
        assert(tf1_onp_test_copied_spell_resolution(copied_spell_resolver,&copied,&previous_spell)==0);
        assert(native_observer_requests==0);
        identity_field[1][5].serial=77u;
        assert(tf1_onp_test_copied_spell_resolution(copied_spell_resolver,&copied,&previous_spell)==0);
        assert(copied_calls==4 && native_observer_requests==4 && native_observer_accepted==4);
        uint16_t *fusion_packet=chain_state(0x10D0C0u);
        uint16_t previous_packet[4];
        memcpy(previous_packet,fusion_packet,sizeof(previous_packet));
        uint32_t *fusion_active=chain_state(0x10D8CCu),*fusion_phase=chain_state(0x10D8D0u);
        uint32_t previous_active=*fusion_active,previous_phase=*fusion_phase;
        fusion_material_calls=0;
        native_observer_requests=native_observer_accepted=0;
        for(unsigned test=0;test<6u;++test) {
            fusion_packet[0]=test==4u ? 0x804Eu : 0x804Du;
            fusion_packet[1]=6344u;
            fusion_packet[2]=511u;
            fusion_packet[3]=test==1u ? 0u : test==2u ? 129u : 3u;
            *fusion_active=1u;
            *fusion_phase=1u;
            fusion_material_mode=test==0u ? 0u : test==3u ? 2u : 1u;
            tf1_onp_test_fusion_materials(consume_fusion_materials);
            assert(native_observer_requests==(test==5u ? 4u : 0u));
        }
        tf1_onp_test_fusion_materials(consume_fusion_materials);
        assert(fusion_material_calls==7 && native_observer_requests==4 && native_observer_accepted==4);
        memcpy(fusion_packet,previous_packet,sizeof(previous_packet));
        *fusion_active=previous_active;*fusion_phase=previous_phase;
        native_observer_requests=previous_requests;
        native_observer_accepted=previous_accepted;
        lp[0]=previous_copy_lp[0];lp[1]=previous_copy_lp[1];
        identity_field[1][5]=previous_copy_slot;
        public_chain_source=0;
        *cursor=0;
        assert(tf1_onp_test_chain_link(chain_selector)==1);
        assert(native_observer_accepted==category_accepted+16u);
        *(uint32_t*)chain_state(0x10CE70u)=0;
        unsigned before_request=native_observer_requests;
        unsigned before_admission=native_observer_accepted;
        for(unsigned mode=0;mode<3;++mode) {
            spell_trap_match_mode=mode;
            assert(tf1_onp_test_spell_trap_request(original_spell_trap_matcher,0x800516A7u,77u)==27);
            if(mode==0) assert(native_observer_requests==before_request);
            if(mode==1) {
                assert(native_observer_requests>before_request);
                assert(native_observer_accepted>before_admission);
                before_request=native_observer_requests;
            }
            if(mode==2) assert(native_observer_requests==before_request);
        }
        assert(*(uint32_t*)chain_state(0x10CE70u)==2u);
        before_request=native_observer_requests;
        before_admission=native_observer_accepted;
        Tf1EffectContext preserved[2];
        memcpy(preserved,link,sizeof(preserved));
        for(unsigned mode=0;mode<3;++mode) {
            *(uint32_t*)chain_state(0x10CE60u)=2;
            spell_trap_match_mode=mode;
            const Tf1EffectContext *source=mode==2 ? link : link+1;
            assert(tf1_onp_test_paired_spell_trap_request(original_paired_spell_trap_matcher,
                                                        0x800516A7u,77u,source)==28);
            assert(!memcmp(link,preserved,sizeof(preserved)));
            if(mode==1) {
                assert(native_observer_requests>before_request);
                assert(native_observer_accepted>before_admission);
                before_request=native_observer_requests;
            } else assert(native_observer_requests==before_request);
        }
        uint32_t *hand_state=graveyard_state(1u);
        uint32_t *hand=hand_state+TF1_DUEL_HAND_ARRAY_OFFSET/4u;
        hand_state[TF1_DUEL_HAND_COUNT_OFFSET/4u]=1u;
        hand[0]=6310u|(129u<<22);
        *(uint32_t*)chain_state(0x111CE0u)=11u;
        *(uint32_t*)chain_state(0x111CE4u)=0u;
        *(uint32_t*)chain_state(0x111CDCu)=1u;
        *(uint32_t*)chain_state(0x111CB8u)=6310u;
        *(uint32_t*)chain_state(0x111CBCu)=258u;
        *(uint32_t*)chain_state(0x10CE70u)=0;
        before_request=native_observer_requests;
        before_admission=native_observer_accepted;
        spell_trap_match_mode=1;
        assert(tf1_onp_test_hand_effect_request(original_spell_trap_matcher,0x804E18A6u,258u)==27);
        assert(native_observer_requests>before_request && native_observer_accepted>before_admission);
        before_request=native_observer_requests;
        hand[0]=6310u|(130u<<22);
        assert(tf1_onp_test_hand_effect_request(original_spell_trap_matcher,0x804E18A6u,258u)==27);
        assert(native_observer_requests==before_request);
        hand[0]=6310u|(129u<<22);
        *(uint32_t*)chain_state(0x111CE0u)=14u;
        assert(tf1_onp_test_hand_effect_request(original_spell_trap_matcher,0x804E18A6u,258u)==27);
        assert(native_observer_requests==before_request);
        *(uint32_t*)chain_state(0x111CE0u)=11u;
        spell_trap_match_mode=0;
        assert(tf1_onp_test_hand_effect_request(original_spell_trap_matcher,0x804E18A6u,258u)==27);
        assert(native_observer_requests==before_request);
        spell_trap_match_mode=3;
        assert(tf1_onp_test_hand_effect_request(original_spell_trap_matcher,0x804E18A6u,258u)==27);
        assert(native_observer_requests==before_request);
        hand_state[TF1_DUEL_HAND_COUNT_OFFSET/4u]=0;
        *(uint32_t*)chain_state(0x10C5A0u)=1u;
        *(uint32_t*)chain_state(0x10C5A4u)=0u;
        *(uint32_t*)chain_state(0x10C5BCu)=17u;
        *(uint32_t*)chain_state(0x10C5C0u)=18u;
        packet[0]=0x2Du; packet[1]=0x0201u; packet[2]=258u;
        *relation_active=1u;
        before_request=native_observer_requests;
        before_admission=native_observer_accepted;
        static const unsigned return_keys[]={0u,1u,258u,511u};
        for(unsigned key_index=0;key_index<sizeof(return_keys)/sizeof(return_keys[0]);++key_index) {
            battle_return_serial=return_keys[key_index];
            packet[2]=(uint16_t)battle_return_serial;
            for(unsigned mode=0;mode<3;++mode) {
                battle_return_mode=mode;
                *phase=0u;
                *(uint32_t*)chain_state(0x10C664u)=6310u|((battle_return_serial>>1)<<22)|((battle_return_serial&1u)<<13);
                identity_field[1][2]=(Tf1FieldIdentity){0};
                tf1_onp_test_battle_return(battle_return_consumer,battle_return_lookup);
                if(mode==1) {
                    assert(native_observer_requests>before_request && native_observer_accepted>before_admission);
                    before_request=native_observer_requests;
                    before_admission=native_observer_accepted;
                } else assert(native_observer_requests==before_request);
            }
        }
        /* A native lookup can match the zero key of an empty descriptor. */
        battle_return_serial=0u;
        battle_return_mode=1u;
        packet[2]=0u;
        *phase=0u;
        *(uint32_t*)chain_state(0x10C664u)=0u;
        identity_field[1][2]=(Tf1FieldIdentity){0};
        tf1_onp_test_battle_return(battle_return_consumer,battle_return_lookup);
        assert(native_observer_requests==before_request);
        battle_return_source_player=0u;
        *(uint32_t*)chain_state(0x10C5A0u)=0u;
        *(uint32_t*)chain_state(0x10C5A4u)=1u;
        *phase=0u;
        *(uint32_t*)chain_state(0x10C664u)=6311u;
        identity_field[1][2]=(Tf1FieldIdentity){0};
        tf1_onp_test_battle_return(battle_return_consumer,battle_return_lookup);
        assert(native_observer_requests>before_request && native_observer_accepted>before_admission);
        packet[0]=0x8021u; packet[1]=2u; packet[2]=1u;
        before_request=native_observer_requests;
        before_admission=native_observer_accepted;
        for(unsigned covered=0;covered<2u;++covered) {
            covered_battle_buffer=(int)covered;
            for(unsigned mode=0;mode<3u;++mode) {
                battle_buffer_mode=mode;
                *phase=1u; *relation_active=1u;
                identity_field[1][2]=(Tf1FieldIdentity){
                    .card_id=6310,.serial=258u,.player=1,.position=2};
                tf1_onp_test_battle_buffer(battle_buffer_consumer);
                if(mode==1u) {
                    assert(native_observer_requests>before_request && native_observer_accepted>before_admission);
                    before_request=native_observer_requests;
                    before_admission=native_observer_accepted;
                } else assert(native_observer_requests==before_request);
            }
        }
        covered_battle_buffer=0;
        for(unsigned mode=0;mode<5u;++mode) {
            packet[0]=mode==3u ? 0x801Bu : 0x8020u;
            packet[1]=2u;
            *relation_active=1u;
            attack_negated_mode=mode;
            covered_battle_buffer=mode==4u;
            identity_field[1][2]=(Tf1FieldIdentity){
                .card_id=6310,.serial=258u,.player=1,.position=2};
            before_request=native_observer_requests;
            before_admission=native_observer_accepted;
            tf1_onp_test_attack_negated(attack_negated_consumer);
            if(!mode) {
                assert(native_observer_requests>before_request);
                assert(native_observer_accepted>before_admission);
            } else assert(native_observer_requests==before_request);
        }
        assert(attack_negated_calls==5u);
        covered_battle_buffer=1;
        uint32_t inserted_descriptor=6310u|(1u<<13)|(23u<<22);
        unsigned before_deck=native_observer_requests, accepted_deck=native_observer_accepted;
        packet[0]=0x8057u;
        packet[1]=13u;
        uint32_t *deck_count=(uint32_t*)chain_state(TF1_DUEL_PLAYER_STATE_OFFSET+
            TF1_DUEL_PLAYER_STATE_STRIDE+TF1_DUEL_DECK_COUNT_OFFSET);
        for(deck_arrival_route=0;deck_arrival_route<8u;++deck_arrival_route) {
            if(deck_arrival_route>=6u) {
                *deck_count=1u;
                *(deck_count+(TF1_DUEL_DECK_ARRAY_OFFSET-TF1_DUEL_DECK_COUNT_OFFSET)/4u)=inserted_descriptor;
                deck_arrival_mode=1;
                tf1_onp_test_deck_arrival(deck_arrival_route,1u,&inserted_descriptor,deck_arrival_append);
                assert(native_observer_requests==before_deck);
                *deck_count=0u;
            }
            deck_arrival_mode=0;
            tf1_onp_test_deck_arrival(deck_arrival_route,1u,&inserted_descriptor,deck_arrival_append);
            deck_arrival_mode=2;
            tf1_onp_test_deck_arrival(deck_arrival_route,1u,&inserted_descriptor,deck_arrival_append);
            assert(native_observer_requests==before_deck);
            deck_arrival_mode=1;
            tf1_onp_test_deck_arrival(deck_arrival_route,1u,&inserted_descriptor,deck_arrival_append);
            assert(native_observer_requests>before_deck && native_observer_accepted>accepted_deck);
            before_deck=native_observer_requests;
            accepted_deck=native_observer_accepted;
        }
        hand_shuffle_result=0;
        assert(tf1_onp_test_hand_shuffle(1u,hand_shuffle_consumer)==0);
        assert(hand_shuffle_calls==1 && native_observer_requests==before_deck);
        hand_shuffle_result=1;
        assert(tf1_onp_test_hand_shuffle(1u,hand_shuffle_consumer)==1);
        assert(hand_shuffle_calls==2 && native_observer_requests>before_deck &&
               native_observer_accepted>accepted_deck);
        before_deck=native_observer_requests;
        accepted_deck=native_observer_accepted;
        packet[0]=0x8052u;
        *relation_active=1u;
        *(uint32_t*)chain_state(0x10E4ECu+0xFACu+0x11Cu)=0u;
        for(unsigned desired=1u;;--desired) {
            *phase=0u;
            packet[1]=(uint16_t)desired;
            tf1_onp_test_hand_visibility(hand_visibility_consumer);
            assert(native_observer_requests>before_deck && native_observer_accepted>accepted_deck);
            before_deck=native_observer_requests;
            accepted_deck=native_observer_accepted;
            tf1_onp_test_hand_visibility(hand_visibility_consumer);
            *phase=0u;
            tf1_onp_test_hand_visibility(hand_visibility_consumer);
            assert(native_observer_requests==before_deck);
            if(!desired) break;
        }
        *(uint32_t*)chain_state(0x111C60u)=0;
        *(uint32_t*)chain_state(0x111C64u)=7;
        turn_advance_mode=0;
        tf1_onp_test_turn_change(turn_advance_consumer);
        assert(native_observer_requests==before_deck);
        *(uint32_t*)chain_state(0x111C60u)=0;
        turn_advance_mode=1;
        tf1_onp_test_turn_change(turn_advance_consumer);
        assert(*(uint32_t*)chain_state(0x111C64u)==8 &&
               native_observer_requests>before_deck && native_observer_accepted>accepted_deck);
        before_deck=native_observer_requests;
        accepted_deck=native_observer_accepted;
        for(unsigned target=0u;target<=5u;++target) {
            if(target<2u) {
                *(uint32_t*)chain_state(0x111C8Cu)=0;
                *(uint32_t*)chain_state(0x111C90u)=1;
                *(uint32_t*)chain_state(0x111C6Cu)=7;
                next_duel_phase=target;
                tf1_onp_test_phase_start(target,battle_phase_consumer);
                assert(native_observer_requests==before_deck);
                *(uint32_t*)chain_state(0x111C8Cu)=target+1;
            }
            *(uint32_t*)chain_state(0x111C6Cu)=7;
            next_duel_phase=7;
            tf1_onp_test_phase_start(target,battle_phase_consumer);
            assert(native_observer_requests==before_deck);
            next_duel_phase=target;
            tf1_onp_test_phase_start(target,battle_phase_consumer);
            assert(native_observer_requests>before_deck && native_observer_accepted>accepted_deck);
            before_deck=native_observer_requests;
            accepted_deck=native_observer_accepted;
            tf1_onp_test_phase_start(target,battle_phase_consumer);
            assert(native_observer_requests==before_deck);
        }
        *(uint32_t*)chain_state(0x111C9Cu)=0;
        *(uint32_t*)chain_state(0x111CA4u)=0;
        battle_skip_mode=0;
        assert(tf1_onp_test_battle_skip(1u,battle_skip_consumer,0u)==0);
        assert(native_observer_requests==before_deck);
        *(uint32_t*)chain_state(0x111C9Cu)=0;
        battle_skip_mode=1;
        assert(tf1_onp_test_battle_skip(1u,battle_skip_consumer,0u)==0);
        assert(native_observer_requests>before_deck && native_observer_accepted>accepted_deck);
        before_deck=native_observer_requests;
        assert(tf1_onp_test_battle_skip(1u,battle_skip_consumer,1u)==0);
        assert(native_observer_requests==before_deck);
        *(uint32_t*)chain_state(0x111C9Cu)=0;
        *(uint32_t*)chain_state(0x111CA4u)=0;
        assert(tf1_onp_test_battle_skip(1u,battle_skip_consumer,1u)==0);
        assert(native_observer_requests>before_deck);
        before_deck=native_observer_requests;
        assert(tf1_onp_test_battle_skip(1u,battle_skip_consumer,2u)==0);
        assert(native_observer_requests==before_deck);
        *(uint32_t*)chain_state(0x111C9Cu)=0;
        *(uint32_t*)chain_state(0x111CA4u)=0;
        assert(tf1_onp_test_battle_skip(1u,battle_skip_consumer,2u)==0);
        assert(native_observer_requests>before_deck);
        covered_battle_buffer=0;
        g_tf1_duel_text_addr=0;
        tf1_onp_forget();
        simulate_identity_field=0;
    }
    /* Lower LP enables Burstinatrix's extra Standby subscription. */
    check_standby_context(3500,1,100,200,300,400,500);
    check_standby_context(5000,0,100,0,0,400,0);
    check_standby_context(3500,0,100,200,0,400,0);
    /* Revisit one native window on the host: the broker never locks its G1
       subscription after a first successful activation. PPSSPP must still
       establish true once-per-window timing and any original native gate. */
    check_standby_context(5000,1,100,0,0,400,500);
    /* End Phase: 5 cards times 4 distinct state contexts. These are NOT
       native PPSSPP timing proofs; only real C+Lua callback tests. */
    check_end_context(5000,1,100,200,0,400,0);
    check_end_context(3500,1,100,0,0,400,500);
    check_end_context(5000,0,100,200,300,400,0);
    check_end_context(3500,0,100,0,300,400,0);
    /* Never admit a manually activated effect or another group. */
    {Tf1EffectContext bad={0};bad.card_id=6312;bad.source_event=6u<<6;
     assert(tf1_mtp_check(&bad,0)==0);bad.source_event=(1u<<12)|(6u<<6);
     bad.cardref_count=1;assert(tf1_mtp_check(&bad,0)==0);
     bad.cardref_count=0;bad.card_id=6393;assert(tf1_mtp_check(&bad,0)==0);}
    assert(tf1_stb_match(6312)==0);tf1_stb_test_set_installed(1);
    for(i=0;i<5;++i)assert(tf1_stb_match(ids[i])==1);
    assert(tf1_stb_match(6653)==0 && tf1_stb_match(6393)==0);
    assert(tf1_end_match(6312)==0);tf1_end_test_set_installed(1);
    for(i=0;i<5;++i)assert(tf1_end_match(ids[i])==1);
    assert(tf1_end_match(6653)==0 && tf1_end_match(6393)==0);
    active=0;assert(!pthread_join(worker_thread,NULL));
    tf1_lua_duel_end();tf1_registry_clear();tf1_lua_stop();
    puts("PASS 5G10.67: 80 legacy C/Lua windows + scoped Flip/Special OTHER + same-ID physical identity, one G1 per card");
    return 0;
}

#define TF1_HOST_CHAIN_CARD_CATEGORIES
#include "host_unused_field_actions.h"

int condition_card_is_spell(uint16_t id) {return id==4844;}
int condition_card_is_trap(uint16_t id) {return id==5799;}
int condition_card_is_monster(uint16_t id) {return id==6310;}
