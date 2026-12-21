#define _GNU_SOURCE
#include <assert.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_stat_formula_backend.h"
volatile uint32_t g_tf1_duel_text_addr;
static unsigned calls, flushes, range_flushes;
static uint32_t *jit_site;
static uint32_t jit_original;
static unsigned interrupts_suspended;
static uint32_t *mutation_site;
static Tf1Status validity = TF1_STATUS_OK;
static Tf1Status formula_status = TF1_STATUS_OK;
static unsigned zero_formula;
unsigned sceKernelCpuSuspendIntr(void)
{
    assert(!interrupts_suspended); interrupts_suspended = 1;
    if (mutation_site) { mutation_site[0] = 123; mutation_site = NULL; }
    return 13;
}
void sceKernelCpuResumeIntr(unsigned state)
{ assert(interrupts_suspended && state == 13); interrupts_suspended = 0; }
void sceKernelDcacheWritebackInvalidateAll(void) { assert(interrupts_suspended); ++flushes; }
void sceKernelIcacheInvalidateAll(void) { assert(interrupts_suspended); ++flushes; }
void sceKernelIcacheInvalidateRange(void *address, unsigned size)
{
    assert(!interrupts_suspended && size == 12);
    ++range_flushes;
    if (address == jit_site && jit_site[0] == 0x68001234u) {
        jit_site[0] = jit_original; jit_site = NULL;
    }
}
Tf1Status tf1_capture_field_identity(int player, int position, Tf1FieldIdentity *out)
{
    if (player < 0 || player > 1 || position < 0 || position >= 11) return TF1_STATUS_INVALID_ARGUMENT;
    *out = position == 10 ? (Tf1FieldIdentity){4348, 511, 1, 10} : (Tf1FieldIdentity){4008, 9, 0, 2};
    return validity;
}
Tf1Status tf1_revalidate_field_identity(const Tf1FieldIdentity *identity)
{ assert(identity); return validity; }
static Tf1Status calculate(const Tf1StatFormulaInput *input, const void *parameters, Tf1StatDelta *out)
{
    (void)parameters;
    assert(input->provider_card_id == 4390 && input->source.card_id == 4348);
    assert(input->source.position == 10 && input->target.position == 2);
    assert(interrupts_suspended);
    ++calls; *out = zero_formula ? (Tf1StatDelta){0, 0} : (Tf1StatDelta){500, -200};
    return formula_status;
}
int main(void)
{
    void *memory = mmap(NULL, 0x120000, PROT_READ | PROT_WRITE, MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
    const Tf1StatFormulaProvider provider = {4390, TF1_STAT_SOURCE_CONTINUOUS, calculate, NULL};
    const Tf1StatFormulaProvider equip = {4390, TF1_STAT_SOURCE_EQUIPMENT, calculate, NULL};
    Tf1StatFormulaPlan plan, invalid;
    Tf1StatDelta out = {1, 2};
    uint32_t *words, jump;
    assert(memory != MAP_FAILED && (uintptr_t)memory <= UINT32_MAX);
    memset(memory, 0, 0x120000);
    g_tf1_duel_text_addr = (uint32_t)(uintptr_t)memory;
    words = (uint32_t *)((unsigned char *)memory + 0xED650);
    assert(tf1_stat_formula_plan_init(&plan, &provider, 1) == TF1_STATUS_OK);
    assert(tf1_stat_formula_plan_init(&invalid, &equip, 1) == TF1_STATUS_OK);
    assert(tf1_stat_formula_backend_bind(g_tf1_duel_text_addr, &plan) < 0 && flushes == 0);
    words[0] = 0x24031A7C; words[1] = 0x50430098; words[2] = 0x8FA200AC;
    assert(tf1_stat_formula_backend_bind(g_tf1_duel_text_addr, &invalid) < 0 && flushes == 0);
    mutation_site = words;
    assert(tf1_stat_formula_backend_bind(g_tf1_duel_text_addr, &plan) < 0);
    assert(words[0] == 123 && !interrupts_suspended && flushes == 0);
    jit_site = words; jit_original = 0x24031A7C; words[0] = 0x68001234;
    assert(tf1_stat_formula_backend_bind(g_tf1_duel_text_addr, &plan) == 0 && flushes == 2);
    jump = words[0];
    jit_site = words; jit_original = jump; words[0] = 0x68001234;
    assert(tf1_stat_formula_backend_bind(g_tf1_duel_text_addr, &plan) == 0 && flushes == 2);
    assert(tf1_stat_continuous_dispatch(1, 10, 0, 2, 4390, &out) == 1);
    assert(calls == 1 && out.attack == 500 && out.defense == -200);
    assert(!interrupts_suspended);
    assert(tf1_stat_continuous_dispatch(1, 10, 0, 2, 4348, &out) == 0);
    assert(calls == 1 && out.attack == 0 && out.defense == 0);
    validity = TF1_STATUS_TARGET_UNAVAILABLE;
    assert(tf1_stat_continuous_dispatch(1, 10, 0, 2, 4390, &out) == 1);
    assert(calls == 1 && out.attack == 0 && out.defense == 0);
    assert(!interrupts_suspended);
    validity = TF1_STATUS_OK;
    formula_status = TF1_STATUS_ENGINE_UNAVAILABLE;
    assert(tf1_stat_continuous_dispatch(1, 10, 0, 2, 4390, &out) == 1);
    assert(calls == 2 && out.attack == 0 && out.defense == 0 && !interrupts_suspended);
    formula_status = TF1_STATUS_OK; zero_formula = 1;
    assert(tf1_stat_continuous_dispatch(1, 10, 0, 2, 4390, &out) == 1);
    assert(calls == 3 && out.attack == 0 && out.defense == 0 && !interrupts_suspended);
    words[0] = 123;
    assert(tf1_stat_formula_backend_restore() < 0 && words[0] == 123);
    assert(!interrupts_suspended);
    words[0] = jump; words[2] = 0;
    assert(tf1_stat_formula_backend_restore() < 0 && words[2] == 0);
    words[2] = 0x8FA200AC;
    jit_site = words; jit_original = jump; words[0] = 0x68001234;
    assert(tf1_stat_formula_backend_restore() == 0 && flushes == 4);
    assert(!interrupts_suspended);
    assert(words[0] == 0x24031A7C && words[1] == 0x50430098);
    assert(tf1_stat_continuous_dispatch(1, 10, 0, 2, 4390, &out) == 0);
    assert(range_flushes >= 5);
    {
        const Tf1StatFormulaProvider providers[2]={provider,equip};
        Tf1StatFormulaPlan combined;
        uint32_t *eq=(uint32_t *)((unsigned char *)memory+0xED9E8);
        assert(tf1_stat_formula_plan_init(&combined,providers,2)==TF1_STATUS_OK);
        assert(tf1_stat_formula_backend_bind(g_tf1_duel_text_addr,&combined)==0);
        eq[0]=0x24031917;eq[1]=0x520301AD;eq[2]=0x8FA30040;
        assert(tf1_equipment_formula_bind(g_tf1_duel_text_addr)==0);
        assert(tf1_stat_formula_backend_has_provider(4390,TF1_STAT_SOURCE_EQUIPMENT));
        assert(tf1_stat_equipment_dispatch(1,10,0,2,4390,&out,10)==1);
        assert(tf1_stat_equipment_dispatch(1,10,0,2,4390,&out,11)==0);
        eq[1]=1;assert(tf1_equipment_formula_restore()<0&&eq[1]==1);eq[1]=0;
        assert(tf1_equipment_formula_restore()==0&&eq[0]==0x24031917&&eq[1]==0x520301AD);
        assert(tf1_stat_formula_backend_restore()==0);
    }
    munmap(memory, 0x120000);
    return 0;
}
