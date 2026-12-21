#include "tf1_stat_formula_backend.h"
#include "tf1_engine.h"
#include <pspkernel.h>
#include <pspintrman.h>
#include <psputilsforkernel.h>
#define SITE 0xED650u
static uint32_t bound_base, owned_jump;
static Tf1StatFormulaPlan active_plan;
static unsigned evaluating;
static volatile uint32_t *site(uint32_t base)
{ return (volatile uint32_t *)(uintptr_t)(base + SITE); }
/* Normalize PPSSPP instruction markers outside interrupt critical sections,
 * then demand exact ownership. Never accept an arbitrary marker as our code. */
static int code_matches(uint32_t base, uint32_t first, uint32_t second)
{
    volatile uint32_t *words = site(base);
    if (words[0] != first || words[1] != second || words[2] != 0x8FA200ACu)
        sceKernelIcacheInvalidateRange((void *)(uintptr_t)(base + SITE), 12);
    return words[0] == first && words[1] == second && words[2] == 0x8FA200ACu;
}
static void flush(void)
{ sceKernelDcacheWritebackInvalidateAll(); sceKernelIcacheInvalidateAll(); }
int tf1_stat_formula_backend_bind(uint32_t base, const Tf1StatFormulaPlan *plan)
{
    Tf1StatFormulaPlan checked;
    uintptr_t target;
    volatile uint32_t *words;
    unsigned i, interrupt_state, continuous=0;
    if (!base || (base & 3u) || base != g_tf1_duel_text_addr || base > UINT32_MAX - SITE - 12u
        || !plan || !plan->count
        || tf1_stat_formula_plan_init(&checked, plan->providers, plan->count) != TF1_STATUS_OK) return -1;
    for (i = 0; i < checked.count; ++i)
        if (checked.providers[i].kind == TF1_STAT_SOURCE_CONTINUOUS) continuous=1;
    if(!continuous)return -1;
    words = site(base);
    if (bound_base) return bound_base == base && active_plan.providers == checked.providers
        && active_plan.count == checked.count && code_matches(base, owned_jump, 0) ? 0 : -1;
    if (!code_matches(base, 0x24031A7Cu, 0x50430098u)) return -1;
#ifdef TF1_HOST_TEST
    target = base + 0x1000u;
#else
    extern void tf1_stat_continuous_hook(void);
    target = (uintptr_t)tf1_stat_continuous_hook;
#endif
    if (((target ^ (base + SITE + 4u)) & 0xF0000000u) != 0) return -1;
    interrupt_state = sceKernelCpuSuspendIntr();
    if (words[0] != 0x24031A7Cu || words[1] != 0x50430098u || words[2] != 0x8FA200ACu) {
        sceKernelCpuResumeIntr(interrupt_state); return -1;
    }
    active_plan = checked;
    bound_base = base;
    owned_jump = 0x08000000u | (((uint32_t)target >> 2) & 0x03FFFFFFu);
    words[0] = owned_jump; words[1] = 0;
    flush(); sceKernelCpuResumeIntr(interrupt_state); return 0;
}
int tf1_stat_formula_backend_restore(void)
{
    volatile uint32_t *words;
    unsigned interrupt_state;
    if (!bound_base || evaluating) return -1;
    if (!code_matches(bound_base, owned_jump, 0)) return -1;
    words = site(bound_base);
    interrupt_state = sceKernelCpuSuspendIntr();
    if (words[0] != owned_jump || words[1] != 0 || words[2] != 0x8FA200ACu) {
        sceKernelCpuResumeIntr(interrupt_state); return -1;
    }
    words[0] = 0x24031A7Cu; words[1] = 0x50430098u;
    flush(); tf1_stat_formula_backend_forget();
    sceKernelCpuResumeIntr(interrupt_state); return 0;
}
void tf1_stat_formula_backend_forget(void)
{ bound_base = 0; owned_jump = 0; active_plan = (Tf1StatFormulaPlan){0}; evaluating = 0; }
static int dispatch(Tf1StatSourceKind kind,int sp,int sl,int tp,int tl,unsigned id,Tf1StatDelta *out)
{
    Tf1FieldIdentity source, target;
    Tf1StatDelta result = {0, 0};
    unsigned interrupt_state;
    if (!out) return 0;
    *out = result;
    if (!bound_base || bound_base != g_tf1_duel_text_addr || evaluating || id > TF1_CARD_ID_MASK
        || !tf1_find_stat_formula_provider(&active_plan, kind, (uint16_t)id)) return 0;
    /* A registered provider replaces the native card calculation. Failure
     * contributes zero instead of accidentally restoring its vanilla bonus. */
    interrupt_state = sceKernelCpuSuspendIntr();
    if (tf1_capture_field_identity(sp, sl, &source) != TF1_STATUS_OK
        || tf1_capture_field_identity(tp, tl, &target) != TF1_STATUS_OK) {
        sceKernelCpuResumeIntr(interrupt_state); return 1;
    }
    evaluating = 1;
    if (tf1_evaluate_source_stat_formula(&active_plan, kind,
        (uint16_t)id, &source, &target, &result) == TF1_STATUS_OK) *out = result;
    evaluating = 0;
    sceKernelCpuResumeIntr(interrupt_state);
    return 1;
}

int tf1_stat_formula_backend_has_provider(uint16_t id,Tf1StatSourceKind kind)
{return bound_base&&bound_base==g_tf1_duel_text_addr&&tf1_find_stat_formula_provider(&active_plan,kind,id)!=NULL;}
int tf1_stat_continuous_dispatch(int sp,int sl,int tp,int tl,unsigned id,Tf1StatDelta *out)
{return dispatch(TF1_STAT_SOURCE_CONTINUOUS,sp,sl,tp,tl,id,out);}
int tf1_stat_equipment_dispatch(int sp,int sl,int tp,int tl,unsigned id,Tf1StatDelta *out,unsigned cls)
{return cls==10||cls==11?dispatch(cls==10?TF1_STAT_SOURCE_EQUIPMENT:TF1_STAT_SOURCE_UNION,sp,sl,tp,tl,id,out):0;}
