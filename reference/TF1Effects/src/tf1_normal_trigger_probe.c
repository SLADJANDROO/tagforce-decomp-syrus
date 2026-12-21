/* 5G10.27 isolated Normal Summon candidate bridge. Opt-in, one card ID only.
 * Native Breaker comparator is preserved for original ID 5655, and the
 * remaining normal-catalog entries remain reachable. */
#include <stddef.h>
#include <stdint.h>
#include "tf1_normal_trigger_probe.h"
#include "tf1_dynamic_cards.h"
#include "tf1_lua_native.h"
#ifdef TF1_NATIVE_TRIGGER_SUBSCRIPTIONS
#include "tf1_multi_trigger_probe.h"
#endif
#ifndef TF1_NORMAL_PROBE_CARD_ID
#define TF1_NORMAL_PROBE_CARD_ID 0
#endif
#ifndef TF1_HOST_TEST
#include <pspkernel.h>
#endif
static uint16_t s_cards[TF1_DYNAMIC_MAX_CARDS];
static unsigned s_count;
static unsigned s_installed, s_ticks;
static volatile uint32_t s_calls, s_matches, s_check_calls, s_resolve_calls, s_rejected;
static uint32_t s_logged_calls, s_logged_matches, s_logged_checks, s_logged_resolves, s_logged_rejected;
static volatile uint32_t s_last_event;
volatile uint32_t g_tf1_ntp_match_pc, g_tf1_ntp_fallthrough_pc;
void tf1_ntp_prepare(void) {
    unsigned i;
    s_count=0;s_installed=s_ticks=0;
    s_calls=s_matches=s_check_calls=s_resolve_calls=s_rejected=0;
    s_logged_calls=s_logged_matches=s_logged_checks=s_logged_resolves=s_logged_rejected=0;
    s_last_event=0;
#ifdef TF1_NATIVE_TRIGGER_SUBSCRIPTIONS
    for(i=0;i<tf1_mtp_count() && s_count<TF1_DYNAMIC_MAX_CARDS;++i)
        if (tf1_mtp_has_event(tf1_mtp_card_at(i),TF1_NATIVE_EVENT_NORMAL_SUMMON))
            s_cards[s_count++]=tf1_mtp_card_at(i);
#else
    if (TF1_NORMAL_PROBE_CARD_ID < 6830u || TF1_NORMAL_PROBE_CARD_ID > 8191u) return;
    for (i=0;i<tf1_lua_native_program_count();++i) {
        const Tf1LuaNativeProgram *plan=tf1_lua_native_program_at(i);
        const Tf1NewCard *card;
        if (!plan || plan->card_id!=(uint16_t)TF1_NORMAL_PROBE_CARD_ID ||
            plan->group!=TF1_EFFECT_GROUP_FACEUP_MANUAL ||
            plan->on_kind!=TF1_LUA_ON_MONSTER_SUMMONED ||
            !plan->runtime_mode || plan->dynamic_target || plan->dynamic_cost ||
            plan->cost.kind!=TF1_SPELL_COST_NONE || plan->cost.amount!=0u) continue;
        card=tf1_dynamic_find(plan->card_id);
        if (!card || card->properties.kind!=1u) continue;
        s_cards[s_count++]=plan->card_id;
        break;
    }
#endif
}
unsigned tf1_ntp_count(void) {return s_count;}
uint16_t tf1_ntp_card(unsigned i) {return i<s_count?s_cards[i]:0u;}
int tf1_ntp_is_eligible(uint32_t id) {
    unsigned i;
    for(i=0;i<s_count;++i) if(s_cards[i]==id) return 1;
    return 0;
}
int tf1_ntp_match(uint32_t id) {
    ++s_calls;
    if (!s_installed || !tf1_ntp_is_eligible(id)) return 0;
    ++s_matches;
    return 1;
}
int tf1_ntp_check(Tf1EffectContext *ctx,int parameter) {
    int allowed=0;
    (void)parameter;
    ++s_check_calls;
    if (ctx) s_last_event=ctx->source_event;
    if (ctx && tf1_ntp_is_eligible(ctx->card_id) &&
        ((ctx->source_event>>6)&0x3fu)==6u) {
#ifdef TF1_LUA_COST_V1
        allowed=tf1_lua_native_check_trigger(ctx);
#else
        allowed=1;
#endif
    }
    return allowed;
}
int tf1_ntp_resolve(Tf1EffectContext *ctx,Tf1EffectContext *previous) {
    ++s_resolve_calls;
    if (ctx) s_last_event=ctx->source_event;
    if (!ctx || !tf1_ntp_is_eligible(ctx->card_id) ||
        ((ctx->source_event>>6)&0x3fu)!=6u || ctx->cardref_count!=0u) {
        ++s_rejected;
        return 0;
    }
    return tf1_lua_native_resolve(ctx,previous);
}
int tf1_ntp_install(uintptr_t base,uint32_t text_size) {
    volatile uint32_t *site;
    uintptr_t hook=(uintptr_t)&tf1_ntp_bridge;
    uint32_t jump;
#ifndef TF1_HOST_TEST
    unsigned irq;
#endif
    if (s_installed) return -10;
    if (!s_count) return 1;
    if (!base || (base&3u) || text_size<=TF1_NTP_MATCH_OFFSET+4u) return -1;
    if (((base+TF1_NTP_BRANCH_OFFSET+4u)^hook)&0xF0000000u) return -2;
    jump=0x08000000u | (((uint32_t)hook>>2)&0x03ffffffu);
    site=(volatile uint32_t*)(base+TF1_NTP_BRANCH_OFFSET);
#ifndef TF1_HOST_TEST
    irq=sceKernelCpuSuspendIntr();
#endif
    if (site[0]!=TF1_NTP_ORIG_ADDIU || site[1]!=TF1_NTP_ORIG_BEQ) {
#ifndef TF1_HOST_TEST
        sceKernelCpuResumeIntr(irq);
#endif
        return -3;
    }
    g_tf1_ntp_match_pc=(uint32_t)(base+TF1_NTP_MATCH_OFFSET);
    g_tf1_ntp_fallthrough_pc=(uint32_t)(base+TF1_NTP_FALLTHROUGH_OFFSET);
    site[1]=0u;
    site[0]=jump;
#ifndef TF1_HOST_TEST
    sceKernelDcacheWritebackInvalidateAll(); sceKernelIcacheInvalidateAll();
#endif
    if (site[0]!=jump || site[1]!=0u) {
        site[0]=TF1_NTP_ORIG_ADDIU; site[1]=TF1_NTP_ORIG_BEQ;
#ifndef TF1_HOST_TEST
        sceKernelDcacheWritebackInvalidateAll(); sceKernelIcacheInvalidateAll();
        sceKernelCpuResumeIntr(irq);
#endif
        return -4;
    }
    s_installed=1u;
#ifndef TF1_HOST_TEST
    sceKernelCpuResumeIntr(irq);
#endif
    return 0;
}
void tf1_ntp_forget(void) {s_installed=0;g_tf1_ntp_match_pc=g_tf1_ntp_fallthrough_pc=0u;}
void tf1_ntp_worker_tick(void) {
    if (++s_ticks<75u) return;
    s_ticks=0u;
    if (s_calls==s_logged_calls && s_matches==s_logged_matches &&
        s_check_calls==s_logged_checks && s_resolve_calls==s_logged_resolves &&
        s_rejected==s_logged_rejected) return;
    s_logged_calls=s_calls;s_logged_matches=s_matches;
    s_logged_checks=s_check_calls;s_logged_resolves=s_resolve_calls;s_logged_rejected=s_rejected;
#ifndef TF1_HOST_TEST
    sceKernelPrintf("[TF1NORMAL] seen=%u matched=%u\n",(unsigned)s_calls,(unsigned)s_matches);
    sceKernelPrintf("[TF1NORMAL] checks=%u resolves=%u\n",(unsigned)s_check_calls,(unsigned)s_resolve_calls);
    sceKernelPrintf("[TF1NORMAL] rejected=%u event_code=%u\n",(unsigned)s_rejected,(unsigned)((s_last_event>>6)&63u));
#endif
}
#ifdef TF1_HOST_TEST
void tf1_ntp_test_set_installed(unsigned value) {s_installed=value?1u:0u;}
#endif
