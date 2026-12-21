/* 5G10.57: original Standby candidate bridge; native context/queue retained.
 * NEVER calls Lua or changes game memory from the producer. */
#include <stdint.h>
#include "tf1_standby_trigger_probe.h"
#include "tf1_multi_trigger_probe.h"
#include "tf1_lua_native.h"
#ifndef TF1_HOST_TEST
#include <pspkernel.h>
#endif
static unsigned s_installed,s_count,s_ticks;
static volatile uint32_t s_seen,s_matched;
static uint32_t s_logged_seen,s_logged_matched;
volatile uint32_t g_tf1_stb_match_pc,g_tf1_stb_fallthrough_pc;
void tf1_stb_prepare(void) {
    unsigned i;
    s_count=s_installed=s_ticks=0;
    s_seen=s_matched=s_logged_seen=s_logged_matched=0;
    g_tf1_stb_match_pc=g_tf1_stb_fallthrough_pc=0;
    for(i=0;i<tf1_mtp_count();++i)
        if(tf1_mtp_has_event(tf1_mtp_card_at(i),TF1_NATIVE_EVENT_STANDBY_PHASE))++s_count;
}
unsigned tf1_stb_count(void){return s_count;}
int tf1_stb_match(uint32_t id) {
    ++s_seen;
    if(!s_installed || !tf1_mtp_has_event(id,TF1_NATIVE_EVENT_STANDBY_PHASE))return 0;
    ++s_matched;
    return 1;
}
int tf1_stb_install(uintptr_t base,uint32_t text_size) {
    volatile uint32_t *site;
    uintptr_t hook=(uintptr_t)&tf1_stb_bridge;
    uint32_t jump;
#ifndef TF1_HOST_TEST
    unsigned irq;
#endif
    if(s_installed)return -10;
    if(!s_count)return 1;
    if(!base || (base&3u) || text_size<=TF1_STB_FALLTHROUGH_OFFSET+4u)return -1;
    if(((base+TF1_STB_BRANCH_OFFSET+4u)^hook)&0xF0000000u)return -2;
    jump=0x08000000u|(((uint32_t)hook>>2)&0x03ffffffu);
    site=(volatile uint32_t*)(base+TF1_STB_BRANCH_OFFSET);
#ifndef TF1_HOST_TEST
    irq=sceKernelCpuSuspendIntr();
#endif
    if(site[0]!=TF1_STB_ORIG_BRANCH || site[1]!=TF1_STB_ORIG_DELAY) {
#ifndef TF1_HOST_TEST
        sceKernelCpuResumeIntr(irq);
#endif
        return -3;
    }
    g_tf1_stb_match_pc=(uint32_t)(base+TF1_STB_MATCH_OFFSET);
    g_tf1_stb_fallthrough_pc=(uint32_t)(base+TF1_STB_FALLTHROUGH_OFFSET);
    /* Original delay slot is nop; publish safe jump and nop only after
       verifying both words and protecting the writes under IRQ lock. */
    site[1]=0u;site[0]=jump;
#ifndef TF1_HOST_TEST
    sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();
#endif
    if(site[0]!=jump || site[1]!=0u) {
        site[0]=TF1_STB_ORIG_BRANCH;site[1]=TF1_STB_ORIG_DELAY;
#ifndef TF1_HOST_TEST
        sceKernelDcacheWritebackInvalidateAll();sceKernelIcacheInvalidateAll();
        sceKernelCpuResumeIntr(irq);
#endif
        return -4;
    }
    s_installed=1;
#ifndef TF1_HOST_TEST
    sceKernelCpuResumeIntr(irq);
#endif
    return 0;
}
void tf1_stb_forget(void){s_installed=0;g_tf1_stb_match_pc=g_tf1_stb_fallthrough_pc=0;}
void tf1_stb_worker_tick(void){
    if(++s_ticks<75u)return;
    s_ticks=0;
    if(s_seen==s_logged_seen && s_matched==s_logged_matched)return;
    s_logged_seen=s_seen;s_logged_matched=s_matched;
#ifndef TF1_HOST_TEST
    sceKernelPrintf("[TF1STANDBY] seen=%u matched=%u\n",(unsigned)s_seen,(unsigned)s_matched);
#endif
}
#ifdef TF1_HOST_TEST
void tf1_stb_test_set_installed(unsigned on){s_installed=on?1u:0u;}
#endif
