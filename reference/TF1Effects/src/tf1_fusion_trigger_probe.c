#include <stddef.h>
#include <stdint.h>
#include "tf1_fusion_trigger_probe.h"
#include "tf1_dynamic_cards.h"
#ifdef TF1_VANILLA_HERO_BATCH
#include "tf1_card_manifest.h"
#endif
#include "tf1_lua_native.h"
#include "tf1_lua_engine.h"
#ifdef TF1_NATIVE_MULTI_TRIGGER_PROBE
#include "tf1_multi_trigger_probe.h"
#endif

#ifndef TF1_FTP_AB_VARIANT
#define TF1_FTP_AB_VARIANT 0
#endif
#if TF1_FTP_AB_VARIANT != 0 && TF1_FTP_AB_VARIANT != 1
#error "TF1_FTP_AB_VARIANT must be 0 (Electrum) or 1 (native positive)"
#endif
#ifndef TF1_HOST_TEST
#include <pspkernel.h>
#endif

static uint16_t s_cards[TF1_DYNAMIC_MAX_CARDS];
static unsigned s_count;
static volatile uint32_t s_calls, s_matches, s_check_calls, s_resolve_calls;
static volatile uint32_t s_lua_dispatch_calls, s_rejected_resolves;
static volatile uint32_t s_last_source, s_last_id;
static uint32_t s_logged_matches, s_logged_checks, s_logged_resolves;
static uint32_t s_logged_dispatch, s_logged_rejected;
static unsigned s_ticks, s_installed;
volatile uint32_t g_tf1_ftp_match_pc, g_tf1_ftp_fallthrough_pc;

/* 5G10.8: read-only native candidate lookup + Group 1 callback observations.
 * Capture happens in the duel callback; all expensive logging happens in the
 * worker. The queue is single-producer (duel) / single-consumer (worker).
 * Never dereference raw native pointers or mutate the callback context.
 * `source_event` and runtime_flags are NOT known summon-method bitfields. */
#ifdef TF1_SUMMON_EVENT_TRACE
#define TF1_FTP_TRACE_CAP 64u /* power of two; bounded even under high traffic */
#define TF1_FTP_TRACE_BATCH 8u
static Tf1FtpTraceSample s_trace[TF1_FTP_TRACE_CAP];
static volatile uint32_t s_trace_head, s_trace_tail;
static uint32_t s_trace_seq, s_trace_dropped, s_trace_repeated;
static uint32_t s_trace_prev_dropped, s_trace_prev_repeated;
static Tf1FtpTraceSample s_trace_last;
static uint8_t s_trace_last_valid;

static int tf1_ftp_trace_equal(const Tf1FtpTraceSample *a,
                                const Tf1FtpTraceSample *b) {
    return a->card_id==b->card_id &&
        a->source_event==b->source_event &&
        a->runtime_flags==b->runtime_flags &&
        a->event_payload==b->event_payload &&
        a->first_operand==b->first_operand &&
        a->stage==b->stage && a->cardref_count==b->cardref_count &&
        a->operand_count==b->operand_count &&
        a->parameter==b->parameter && a->outcome==b->outcome;
}
/* The candidate lookup is upstream of the Group-1 callback. A successful
 * lookup is NOT an accepted Summon: a later vanilla gate can still reject it.
 * Keep one queue for this checkpoint and the established callback snapshots,
 * so sequence numbers preserve their observed ordering. */
static void tf1_ftp_trace_push(Tf1FtpTraceSample sample) {
    uint32_t head;
    sample.seq=++s_trace_seq;
    if (s_trace_last_valid && tf1_ftp_trace_equal(&sample,&s_trace_last)) {
        ++s_trace_repeated;
        return;
    }
    s_trace_last=sample;
    s_trace_last_valid=1u;
    head=s_trace_head;
    if ((uint32_t)(head-s_trace_tail)>=TF1_FTP_TRACE_CAP) {
        ++s_trace_dropped;
        return;
    }
    s_trace[head & (TF1_FTP_TRACE_CAP-1u)]=sample;
    __sync_synchronize();
    s_trace_head=head+1u;
}
static void tf1_ftp_trace_gate(uint32_t card_id) {
    Tf1FtpTraceSample sample={0};
    sample.stage=0u; /* Custom ID matched at original native lookup branch. */
    sample.card_id=(uint16_t)card_id;
    sample.outcome=1;
    /* There is no Tf1EffectContext at this upstream checkpoint. Do not
     * invent source_event/flags/method for this record. */
    tf1_ftp_trace_push(sample);
}
static void tf1_ftp_trace_record(unsigned stage, const Tf1EffectContext *ctx,
                                 int parameter, int outcome) {
    Tf1FtpTraceSample sample={0};
    if (!ctx || !tf1_ftp_is_eligible(ctx->card_id)) return;
    sample.stage=(uint8_t)stage;
    sample.card_id=ctx->card_id;
    sample.source_event=ctx->source_event;
    sample.runtime_flags=ctx->runtime_flags;
    sample.event_payload=ctx->event_payload;
    sample.cardref_count=ctx->cardref_count;
    sample.operand_count=ctx->operand_count;
    sample.first_operand=ctx->operand_count ? ctx->operand[0] : 0u;
    sample.parameter=parameter;
    sample.outcome=outcome;
    tf1_ftp_trace_push(sample);
}
static void tf1_ftp_trace_reset(void) {
    s_trace_head=s_trace_tail=0u;
    s_trace_seq=s_trace_dropped=s_trace_repeated=0u;
    s_trace_prev_dropped=s_trace_prev_repeated=0u;
    s_trace_last_valid=0u;
}
static void tf1_ftp_trace_drain(void) {
    unsigned n;
    for (n=0u;n<TF1_FTP_TRACE_BATCH && s_trace_tail!=s_trace_head;++n) {
        Tf1FtpTraceSample record=s_trace[s_trace_tail & (TF1_FTP_TRACE_CAP-1u)];
        __sync_synchronize();
        ++s_trace_tail;
#ifndef TF1_HOST_TEST
        /* Stage 0 lacks an effect context. Never label it as a Summon. */
        if (record.stage==0u) {
            sceKernelPrintf("[TF1ORIGIN] seq=%u candidate=%u\n",
                            (unsigned)record.seq,(unsigned)record.card_id);
            continue;
        }
        /* PPSSPP's sceKernelPrintf does not consistently support %04X/%08X.
         * Two ordinary decimal arguments per line preserve the exact bits. */
        sceKernelPrintf("[TF1EVT] seq=%u stage=%u\n", (unsigned)record.seq,(unsigned)record.stage);
        sceKernelPrintf("[TF1EVT] card=%u code=%u\n", (unsigned)record.card_id,
                        (unsigned)((record.source_event>>6)&63u));
        sceKernelPrintf("[TF1EVT] source=%u flags=%u\n",
                        (unsigned)record.source_event,(unsigned)record.runtime_flags);
        sceKernelPrintf("[TF1EVT] payload=%u parameter=%d\n",
                        (unsigned)record.event_payload,(int)record.parameter);
        sceKernelPrintf("[TF1EVT] operands=%u refs=%u\n",
                        (unsigned)record.operand_count,(unsigned)record.cardref_count);
        sceKernelPrintf("[TF1EVT] operand0=%u result=%d\n",
                        (unsigned)record.first_operand,(int)record.outcome);
#else
        (void)record;
#endif
    }
    /* Permit a repeated record after a worker tick, even if the values
     * equal a previously seen one. */
    if (s_trace_head==s_trace_tail) s_trace_last_valid=0u;
    if (s_trace_prev_dropped!=s_trace_dropped ||
        s_trace_prev_repeated!=s_trace_repeated) {
        s_trace_prev_dropped=s_trace_dropped;
        s_trace_prev_repeated=s_trace_repeated;
#ifndef TF1_HOST_TEST
        sceKernelPrintf("[TF1EVT] lost=%u collapsed=%u\n",
                        (unsigned)s_trace_dropped,(unsigned)s_trace_repeated);
#endif
    }
}
#ifdef TF1_HOST_TEST
unsigned tf1_ftp_trace_count(void) {
    return (unsigned)(s_trace_head-s_trace_tail);
}
int tf1_ftp_trace_at(unsigned index, Tf1FtpTraceSample *out) {
    if (!out || index>=s_trace_head-s_trace_tail) return 0;
    *out=s_trace[(s_trace_tail+index)&(TF1_FTP_TRACE_CAP-1u)];
    return 1;
}
unsigned tf1_ftp_trace_dropped(void) { return (unsigned)s_trace_dropped; }
#endif
#endif

void tf1_ftp_prepare(void)
{
    unsigned i;
    s_count=0;
    for (i=0;i<tf1_lua_native_program_count();++i) {
        const Tf1LuaNativeProgram *plan=tf1_lua_native_program_at(i);
        const Tf1NewCard *card;
        /* Limit the experiment to an existing runtime-Lua Group 3 plan with
         * no native target, activation condition, or cost. In particular,
         * never auto-run the existing bounce script with target(ctx): its
         * Group 1 entry has no native slot1/slot4 selection callbacks. */
        if (!plan || plan->group != TF1_EFFECT_GROUP_FACEUP_MANUAL ||
            !plan->runtime_mode || plan->dynamic_target || plan->dynamic_cost ||
            (plan->dynamic_condition && (plan->on_kind==TF1_LUA_ON_NONE ||
             plan->on_kind>TF1_LUA_ON_MAX)) ||
            plan->cost.kind != TF1_SPELL_COST_NONE ||
            plan->cost.amount != 0u) continue;
        card=tf1_dynamic_find(plan->card_id);
        if (!(card && (card->properties.kind == 3u
#ifdef TF1_NATIVE_MULTI_TRIGGER_PROBE
            || (card->properties.kind==1u && tf1_mtp_is_eligible(plan->card_id))
#endif
            ))
#ifdef TF1_VANILLA_HERO_BATCH
            && !tf1_mtp_is_eligible(plan->card_id)
#endif
            ) continue; /* registered broker or original custom fusion */
#ifdef TF1_NATIVE_TRIGGER_SUBSCRIPTIONS
        /* 5G10.59: only advertise subscribed SPECIAL candidates to the
         * native producer; Normal-only/Flip-only cards must not match here. */
        if (tf1_mtp_is_eligible(plan->card_id) &&
            !tf1_mtp_has_event(plan->card_id,TF1_NATIVE_EVENT_SPECIAL_SUMMON)) continue;
#endif
        if (s_count < TF1_DYNAMIC_MAX_CARDS) s_cards[s_count++]=plan->card_id;
    }
    s_calls=s_matches=s_check_calls=s_resolve_calls=0u;
    s_lua_dispatch_calls=s_rejected_resolves=0u;
    s_last_source=s_last_id=0u;
    s_logged_matches=s_logged_checks=s_logged_resolves=0u;
    s_logged_dispatch=s_logged_rejected=0u;
    s_ticks=s_installed=0u;
#ifdef TF1_SUMMON_EVENT_TRACE
    tf1_ftp_trace_reset();
#endif
}
unsigned tf1_ftp_ab_variant(void) { return (unsigned)TF1_FTP_AB_VARIANT; }
uint32_t tf1_ftp_ab_target_offset(void) {
    return TF1_FTP_AB_VARIANT ? TF1_FTP_ALT_PREDICATE_OFFSET : TF1_FTP_MATCH_OFFSET;
}
unsigned tf1_ftp_count(void) { return s_count; }
uint16_t tf1_ftp_card(unsigned i) { return i<s_count ? s_cards[i] : 0u; }
int tf1_ftp_is_eligible(uint32_t id)
{
    unsigned i;
    for(i=0;i<s_count;++i) if(s_cards[i]==id) return 1;
    return 0;
}
int tf1_ftp_match(uint32_t id)
{
    ++s_calls;
    if(!s_installed || !tf1_ftp_is_eligible(id)) return 0;
#if defined(TF1_NATIVE_MULTI_TRIGGER_PROBE) || defined(TF1_NATIVE_TRIGGER_SUBSCRIPTIONS)
    if(tf1_mtp_is_eligible(id) &&
       !tf1_mtp_has_event(id,TF1_NATIVE_EVENT_SPECIAL_SUMMON)) return 0;
#endif
    ++s_matches;
    s_last_id=id;
#ifdef TF1_SUMMON_EVENT_TRACE
    tf1_ftp_trace_gate(id);
#endif
    return 1;
}
/* Native slot2 feasibility check: no work or side effects. */
int tf1_ftp_check(Tf1EffectContext *ctx, int parameter)
{
    int allowed=0;
    ++s_check_calls;
    if(ctx) { s_last_source=ctx->source_event; s_last_id=ctx->card_id; }
    /* This is only the known native code-8 Group 1 callback gate.
     * Code 8 DOES NOT independently identify the method of Summoning. */
    if (ctx && tf1_ftp_is_eligible(ctx->card_id) &&
        ((ctx->source_event >> 6) & 0x3fu)==8u) {
#ifdef TF1_LUA_COST_V1
        const Tf1LuaNativeProgram *plan=tf1_lua_native_program_find(ctx->card_id);
        if (plan && (plan->on_kind&TF1_LUA_ON_MONSTER_SUMMONED))
            allowed=tf1_lua_native_check_trigger(ctx);
        else
#endif
            allowed=1;
    }
#ifdef TF1_SUMMON_EVENT_TRACE
    tf1_ftp_trace_record(1u,ctx,parameter,allowed); /* stage 1: slot2 */
#else
    (void)parameter;
#endif
    return allowed;
}
int tf1_ftp_lua_resolve(Tf1EffectContext *ctx, Tf1EffectContext *previous)
{
    int result;
    ++s_resolve_calls;
    if (ctx) { s_last_source=ctx->source_event; s_last_id=ctx->card_id; }
    /* Retain the 5G10.6 safety gate unmodified. */
    if (!ctx || !tf1_ftp_is_eligible(ctx->card_id) ||
        ((ctx->source_event >> 6) & 0x3fu) != 8u || ctx->cardref_count != 0u) {
        ++s_rejected_resolves;
#ifdef TF1_SUMMON_EVENT_TRACE
        tf1_ftp_trace_record(3u,ctx,0,0); /* stage 3: blocked slot0 */
#endif
        return 0;
    }
    ++s_lua_dispatch_calls;
    result=tf1_lua_native_resolve(ctx, previous);
#ifdef TF1_SUMMON_EVENT_TRACE
    /* stage 2: slot0 dispatched; result is native status, not LP gained. */
    tf1_ftp_trace_record(2u,ctx,0,result);
#endif
    return result;
}

int tf1_ftp_install(uintptr_t base, uint32_t text_size)
{
    volatile uint32_t *site;
    uintptr_t hook=(uintptr_t)&tf1_ftp_bridge;
    uint32_t jump;
#ifndef TF1_HOST_TEST
    unsigned irq;
#endif
    if(s_installed) return -10;
    if(!base || (base & 3u) || text_size <= TF1_FTP_MATCH_OFFSET+4u) return -1;
    if(!s_count) return 1; /* No eligible custom fusion script: vanilla unchanged. */
    if(((base+TF1_FTP_BRANCH_OFFSET+4u)^hook)&0xF0000000u) return -2;
    jump=0x08000000u | (((uint32_t)hook>>2)&0x03ffffffu);
    site=(volatile uint32_t *)(base+TF1_FTP_BRANCH_OFFSET);
#ifndef TF1_HOST_TEST
    irq=sceKernelCpuSuspendIntr();
#endif
    if(site[0]!=TF1_FTP_ORIG_ADDIU || site[1]!=TF1_FTP_ORIG_BEQ) {
#ifndef TF1_HOST_TEST
        sceKernelCpuResumeIntr(irq);
#endif
        return -3;
    }
    /* Only our custom ID takes this target. Native Electrum uses its original
     * branch in tf1_ftp_bridge and is entirely unaffected by variant B. */
    g_tf1_ftp_match_pc=(uint32_t)(base+tf1_ftp_ab_target_offset());
    g_tf1_ftp_fallthrough_pc=(uint32_t)(base+TF1_FTP_FALLTHROUGH_OFFSET);
    /* First neutralize original BEQ; then publish branch trampoline. */
    site[1]=0u;
    site[0]=jump;
#ifndef TF1_HOST_TEST
    sceKernelDcacheWritebackInvalidateAll();
    sceKernelIcacheInvalidateAll();
#endif
    if(site[0]!=jump || site[1]!=0u) {
        site[0]=TF1_FTP_ORIG_ADDIU;
        site[1]=TF1_FTP_ORIG_BEQ;
#ifndef TF1_HOST_TEST
        sceKernelDcacheWritebackInvalidateAll();
        sceKernelIcacheInvalidateAll();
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
void tf1_ftp_worker_tick(void)
{
    if(++s_ticks < 75u) return;
    s_ticks=0;
#ifdef TF1_SUMMON_EVENT_TRACE
    tf1_ftp_trace_drain();
#endif
    if(s_logged_matches==s_matches && s_logged_checks==s_check_calls &&
       s_logged_resolves==s_resolve_calls && s_logged_dispatch==s_lua_dispatch_calls &&
       s_logged_rejected==s_rejected_resolves) return;
    s_logged_matches=s_matches;
    s_logged_checks=s_check_calls;
    s_logged_resolves=s_resolve_calls;
    s_logged_dispatch=s_lua_dispatch_calls;
    s_logged_rejected=s_rejected_resolves;
#ifndef TF1_HOST_TEST
    /* Two arguments per sceKernelPrintf: PPSSPP cannot format the old 7-arg line. */
    sceKernelPrintf("[TF1TRIG] checks=%u custom_pass=%u\n", (unsigned)s_calls, (unsigned)s_matches);
    sceKernelPrintf("[TF1TRIG] slot2=%u slot0=%u\n", (unsigned)s_check_calls, (unsigned)s_resolve_calls);
    sceKernelPrintf("[TF1TRIG] lua_dispatch=%u rejected=%u\n", (unsigned)s_lua_dispatch_calls, (unsigned)s_rejected_resolves);
    sceKernelPrintf("[TF1TRIG] last_card=%u event=%u\n", (unsigned)s_last_id, (unsigned)((s_last_source >> 6) & 63u));
#endif
}
#if defined(TF1_HOST_TEST) && defined(TF1_SUMMON_EVENT_TRACE)
void tf1_ftp_test_set_installed(unsigned installed) { s_installed=installed ? 1u : 0u; }
#endif
void tf1_ftp_forget(void) {
    s_installed=0; g_tf1_ftp_match_pc=0u;g_tf1_ftp_fallthrough_pc=0u;
#ifdef TF1_SUMMON_EVENT_TRACE
    tf1_ftp_trace_reset();
#endif
}
