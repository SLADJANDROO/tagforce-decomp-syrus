#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_relations.h"
volatile uint32_t g_tf1_duel_text_addr;
int get_card_kind(uint16_t id){return id==4348?13:1;}
static int face=TF1_FACE_STATE_UP;
Tf1FaceState get_field_face_state(int p,int pos){(void)p;(void)pos;return face;}
static unsigned calls;
static int unique_test;
static unsigned direct_calls, notify_calls;
static unsigned direct_class;
static unsigned expected_command = 0x8042, expected_source = 0x0A01, expected_target;
void tf1_host_emit_relation_command(unsigned command, unsigned source, unsigned target, unsigned kind)
{
    assert(command == expected_command && source == expected_source && target == expected_target);
    assert(kind == 10 || kind == 11);
    assert(direct_calls == notify_calls);
    ++direct_calls; direct_class = kind;
}
void tf1_host_notify_relation_event(unsigned event, unsigned payload)
{
    assert(event == 0x18 && payload == (expected_source | (expected_target << 16)));
    assert(direct_calls == notify_calls + 1);
    ++notify_calls;
}
static uint32_t got_source, got_target;
static int got_kind, got_controller;
void tf1_host_create_relation(int controller, uint32_t source, uint32_t target, int kind)
{ ++calls; got_controller=controller; got_source=source; got_target=target; got_kind=kind; }
static unsigned retarget_calls, find_calls;
static uint32_t related_target = 0x0201;
uint32_t tf1_host_find_related(int player, int position)
{ assert(player == 1 && (position == 10 || (unique_test && position == 5))); ++find_calls; return related_target; }
void tf1_host_retarget_relation(uint32_t source, uint32_t target)
{ assert(source == 0x0A01 && target == 0); ++retarget_calls; }
static unsigned remove_calls;
static int source_class = 10;
int tf1_host_source_bound_class(int player, int position, int source_player, int source_position)
{ assert(player == 0 && position == 0 && source_player == 1 && (source_position == 10 || (unique_test && source_position == 5))); return source_class; }
void tf1_host_remove_source_bound(int player, int position, uint32_t source, int flag)
{ assert(player == 0 && position == 0 && source == 0x0A01 && flag == 1); ++remove_calls; }
int main(void)
{
    const size_t size = 0x120000;
    void *memory = mmap(NULL, size, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
    unsigned char *entry;
    Tf1FieldIdentity identity = {0}, target = {0};
    Tf1EffectContext ctx = {0};
    assert(memory != MAP_FAILED && (uintptr_t)memory <= UINT32_MAX);
    assert(tf1_capture_field_identity(0, 0, &identity) == TF1_STATUS_ENGINE_UNAVAILABLE);
    g_tf1_duel_text_addr = (uint32_t)(uintptr_t)memory;
    memset(memory, 0, size);
    entry = (unsigned char *)memory + TF1_DUEL_PLAYER_STATE_OFFSET + TF1_DUEL_PLAYER_STATE_STRIDE
        + TF1_DUEL_FIELD_CARD_ARRAY_OFFSET + 10 * TF1_DUEL_FIELD_CARD_STRIDE;
    entry[0] = 0xFC; entry[1] = 0x30; /* 4348, serial low bit 1 */
    entry[2] = 0xC0; entry[3] = 0x3F; /* serial upper 8 bits 255 */
    assert(tf1_capture_field_identity(1, 10, &identity) == TF1_STATUS_OK);
    assert(identity.card_id == 4348 && identity.serial == 511 && identity.player == 1 && identity.position == 10);
    assert(tf1_revalidate_field_identity(&identity) == TF1_STATUS_OK);
    {
        Tf1FieldIdentity source = {0}, saved;
        Tf1EffectContext effect = {0};
        effect.card_id = 4348;
        effect.source_event = 1u | (10u << 1) | (3u << 12);
        effect.runtime_flags = (511u << 6) | 0x0Eu;
        assert(tf1_capture_effect_source_identity(&effect, &source) == TF1_STATUS_OK);
        assert(source.card_id == 4348 && source.serial == 511 && source.player == 1 && source.position == 10);
        saved = source;
        effect.runtime_flags ^= 1u << 6;
        assert(tf1_capture_effect_source_identity(&effect, &source) == TF1_STATUS_TARGET_UNAVAILABLE);
        assert(memcmp(&source, &saved, sizeof(source)) == 0);
        effect.runtime_flags ^= 1u << 6;
        effect.card_id = 4008;
        assert(tf1_capture_effect_source_identity(&effect, &source) == TF1_STATUS_TARGET_UNAVAILABLE);
        effect.source_event = 11u << 1;
        assert(tf1_capture_effect_source_identity(&effect, &source) == TF1_STATUS_TARGET_UNAVAILABLE);
        assert(tf1_capture_effect_source_identity(NULL, &source) == TF1_STATUS_INVALID_ARGUMENT);
        assert(tf1_capture_effect_source_identity(&effect, NULL) == TF1_STATUS_INVALID_ARGUMENT);
    }
    {
        unsigned char *t = (unsigned char *)memory + TF1_DUEL_PLAYER_STATE_OFFSET + TF1_DUEL_FIELD_CARD_ARRAY_OFFSET;
        t[0] = 0xA8; t[1] = 0x0F; /* 4008 */
    }
    assert(tf1_capture_field_identity(0, 0, &target) == TF1_STATUS_OK);
    ctx.source_event = 1;
    assert(effect_attach_card_relation(&ctx, &identity, &target, TF1_RELATION_EQUIPMENT) == TF1_STATUS_OK);
    assert(direct_calls == 1 && notify_calls == 1 && direct_class == 10 && calls == 0);
    assert(effect_attach_card_relation(&ctx, &identity, &target, TF1_RELATION_UNION) == TF1_STATUS_OK);
    assert(direct_calls == 2 && notify_calls == 2 && direct_class == 11);
    assert(effect_attach_card_relation(&ctx, &identity, &identity, TF1_RELATION_UNION) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_attach_card_relation(NULL, &identity, &target, TF1_RELATION_UNION) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_attach_card_relation(&ctx, &identity, &target, (Tf1RelationKind)9) == TF1_STATUS_INVALID_ARGUMENT);
    assert(direct_calls == 2 && notify_calls == 2);
    expected_command = 0x42; expected_source = 0; expected_target = 0x0A01;
    ctx.source_event = 0;
    assert(effect_attach_card_relation(&ctx, &target, &identity, TF1_RELATION_EQUIPMENT) == TF1_STATUS_OK);
    assert(direct_calls == 3 && notify_calls == 3);
    ctx.source_event = 1;
    assert(effect_create_card_relation(&ctx, &identity, &target, TF1_RELATION_EQUIPMENT) == TF1_STATUS_OK);
    assert(calls == 1 && got_source == 0x0A01 && got_target == 0 && got_kind == 10 && got_controller == 1);
    assert(effect_create_card_relation(&ctx, &identity, &target, TF1_RELATION_UNION) == TF1_STATUS_OK);
    assert(calls == 2 && got_kind == 11);
    assert(effect_create_card_relation(&ctx, &identity, &identity, TF1_RELATION_UNION) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_create_card_relation(&ctx, &identity, &target, (Tf1RelationKind)9) == TF1_STATUS_INVALID_ARGUMENT);
    assert(effect_retarget_card_relation(&identity, &target) == TF1_STATUS_OK);
    assert(retarget_calls == 1 && find_calls == 1);
    related_target = 0; /* already attached to the desired target */
    assert(effect_retarget_card_relation(&identity, &target) == TF1_STATUS_OK);
    assert(retarget_calls == 1);
    related_target = 0xffff;
    assert(effect_retarget_card_relation(&identity, &target) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(retarget_calls == 1); /* do not create implicit default Equipment */
    related_target = 0x0202;
    assert(effect_retarget_card_relation(&identity, &target) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(effect_retarget_card_relation(&identity, &identity) == TF1_STATUS_INVALID_ARGUMENT);
    {
        Tf1FieldIdentity related = {0}, saved;
        unsigned before;
        related_target = 0;
        assert(tf1_capture_related_target_identity(&identity, &related) == TF1_STATUS_OK);
        assert(related.card_id == target.card_id && related.serial == target.serial
            && related.player == 0 && related.position == 0);
        saved = related;
        related_target = 0xffff;
        assert(tf1_capture_related_target_identity(&identity, &related) == TF1_STATUS_TARGET_UNAVAILABLE);
        assert(memcmp(&related, &saved, sizeof(related)) == 0);
        related_target = 0x0b00;
        assert(tf1_capture_related_target_identity(&identity, &related) == TF1_STATUS_TARGET_UNAVAILABLE);
        related_target = 2;
        assert(tf1_capture_related_target_identity(&identity, &related) == TF1_STATUS_TARGET_UNAVAILABLE);
        related_target = 0x0100; /* empty position */
        assert(tf1_capture_related_target_identity(&identity, &related) == TF1_STATUS_TARGET_UNAVAILABLE);
        assert(memcmp(&related, &saved, sizeof(related)) == 0);
        before = find_calls;
        assert(tf1_capture_related_target_identity(NULL, &related) == TF1_STATUS_INVALID_ARGUMENT);
        assert(tf1_capture_related_target_identity(&identity, NULL) == TF1_STATUS_INVALID_ARGUMENT);
        assert(find_calls == before);
    }
    assert(effect_remove_source_bound_records(&identity, &target) == TF1_STATUS_OK);
    assert(remove_calls == 1);
    source_class = 0;
    assert(effect_remove_source_bound_records(&identity, &target) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(remove_calls == 1);
    assert(effect_remove_source_bound_records(&identity, &identity) == TF1_STATUS_INVALID_ARGUMENT);
    entry[1] ^= 0x20; /* same Card ID, different physical serial */
    assert(effect_attach_card_relation(&ctx, &identity, &target, TF1_RELATION_EQUIPMENT) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(direct_calls == 3 && notify_calls == 3);
    assert(tf1_revalidate_field_identity(&identity) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(effect_create_card_relation(&ctx, &identity, &target, TF1_RELATION_EQUIPMENT) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(calls == 2);
    assert(effect_remove_source_bound_records(&identity, &target) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(remove_calls == 1);
    assert(effect_retarget_card_relation(&identity, &target) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(retarget_calls == 1);
    {
        Tf1FieldIdentity related;
        unsigned before = find_calls;
        assert(tf1_capture_related_target_identity(&identity, &related) == TF1_STATUS_TARGET_UNAVAILABLE);
        assert(find_calls == before);
    }
    assert(tf1_capture_field_identity(0, 11, &identity) == TF1_STATUS_INVALID_ARGUMENT);
    assert(tf1_capture_field_identity(2, 0, &identity) == TF1_STATUS_INVALID_ARGUMENT);
    assert(tf1_capture_field_identity(0, 1, &identity) == TF1_STATUS_TARGET_UNAVAILABLE);
    assert(tf1_revalidate_field_identity(NULL) == TF1_STATUS_INVALID_ARGUMENT);
    {
        Tf1FieldIdentity source_out={0},target_out={0};
        unsigned char *state=(unsigned char *)memory+TF1_DUEL_PLAYER_STATE_OFFSET;
        unsigned char *source_entry=state+TF1_DUEL_PLAYER_STATE_STRIDE+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+10*TF1_DUEL_FIELD_CARD_STRIDE;
        unsigned char *extra_entry=state+TF1_DUEL_PLAYER_STATE_STRIDE+TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+5*TF1_DUEL_FIELD_CARD_STRIDE;
        memset(memory,0,size);unique_test=1;related_target=0;source_class=10;
        source_entry[0]=0xfc;source_entry[1]=0x10;
        state[TF1_DUEL_FIELD_CARD_ARRAY_OFFSET]=0xa8;state[TF1_DUEL_FIELD_CARD_ARRAY_OFFSET+1]=0x0f;
        assert(tf1_find_unique_equipment(1,&source_out,&target_out)==TF1_STATUS_OK);
        assert(source_out.position==10 && target_out.player==0 && target_out.position==0);
        source_out.card_id=123;target_out.card_id=456;source_class=9;
        assert(tf1_find_unique_equipment(1,&source_out,&target_out)==TF1_STATUS_TARGET_UNAVAILABLE);
        assert(source_out.card_id==123 && target_out.card_id==456);
        source_class=10;extra_entry[0]=0xfc;extra_entry[1]=0x10;
        assert(tf1_find_unique_equipment(1,&source_out,&target_out)==TF1_STATUS_TARGET_UNAVAILABLE);
        assert(source_out.card_id==123 && target_out.card_id==456);
        {Tf1FieldIdentity chosen={0},got={0};
         assert(tf1_capture_field_identity(1,5,&chosen)==TF1_STATUS_OK);
         assert(tf1_get_equipment_target(&chosen,&got)==TF1_STATUS_OK&&got.position==0);
         face=TF1_FACE_STATE_DOWN;assert(tf1_get_equipment_target(&chosen,&got)==TF1_STATUS_TARGET_UNAVAILABLE);face=TF1_FACE_STATE_UP;
         source_class=11;assert(tf1_get_equipment_target(&chosen,&got)==TF1_STATUS_TARGET_UNAVAILABLE);
        }
    }
    munmap(memory, size);
    return 0;
}
