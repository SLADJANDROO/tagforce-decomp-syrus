/* 5G10.10 reverse engineering: four existing-original JAL sites only.
 * No test calls these sites a recognized/successful Summon. */
#include "tf1_fusion_observer.h"
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>

int main(void) {
    const uintptr_t base=0x08800000u;
    const uintptr_t wrappers[]={0x08890000u,0x08890100u,0x08890200u,0x08890300u,0x08890400u};
    uint32_t *text=(uint32_t *)calloc(1u,0xA193Cu);
    unsigned i,n=0, stages[5]={0};
    assert(text && tf1_fobs_active_site_count()==4u);
    for (i=0;i<TF1_FOBS_SITE_COUNT;++i) {
        const Tf1FobsSite *site=&tf1_fobs_sites[i];
        uint32_t original=0,patched=0,vanilla;
        if (!tf1_fobs_site_is_active(i)) continue;
        assert(site->offset==0xA1934u || site->offset==0x200A0u ||
               site->offset==0x49EA8u || site->offset==0x4E108u);
        assert(site->stage==1u || site->stage==3u ||
               site->stage==4u || site->stage==5u);
        assert(site->offset+8u<=0xA193Cu);
        vanilla=0x0C000000u | (((uint32_t)(base+site->callee)>>2)&0x03FFFFFFu);
        text[site->offset/4u]=vanilla;
        text[site->offset/4u+1u]=site->expected_delay;
        assert(tf1_fobs_validate(text,0xA193Cu,base,i,wrappers[site->stage-1u],&original,&patched)==0);
        assert(original==vanilla && patched!=original);
        text[site->offset/4u+1u]^=1u;
        assert(tf1_fobs_validate(text,0xA193Cu,base,i,wrappers[site->stage-1u],&original,&patched)==-3);
        text[site->offset/4u+1u]=site->expected_delay;
        stages[site->stage-1u]++;
        n++;
    }
    assert(n==4u && stages[0]==1 && stages[1]==0 && stages[2]==1 && stages[3]==1 && stages[4]==1);
    assert(!tf1_fobs_site_is_active(TF1_FOBS_SITE_COUNT));
    free(text);
    puts("PASS 5G10.10 four original EU JAL callsites, fail-closed delay slots");
    return 0;
}
