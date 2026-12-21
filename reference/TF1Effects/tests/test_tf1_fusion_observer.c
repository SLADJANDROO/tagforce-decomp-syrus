#include "tf1_fusion_observer.h"
#include <assert.h>
#include <stdint.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    const uintptr_t base=0x08800000u;
    const uintptr_t wrappers[5]={0x08890000u,0x08890100u,0x08890200u,0x08890300u,0x08890400u};
    const size_t len=0xFE1B4u;
    uint32_t *text=(uint32_t *)calloc(1u,len);
    unsigned i,counts[5]={0,0,0,0,0};
    assert(text);
    assert(TF1_FOBS_SITE_COUNT==259u);
    for(i=0;i<TF1_FOBS_SITE_COUNT;++i) {
        const Tf1FobsSite *s=&tf1_fobs_sites[i];
        uint32_t vanilla,old,patch;
        unsigned j=(unsigned)(s->stage-1u);
        assert(s->stage>=1 && s->stage<=5);
        if(i>0) assert(s->offset>tf1_fobs_sites[i-1].offset);
        ++counts[j];
        vanilla=0x0C000000u | (((uint32_t)(base+s->callee)>>2) & 0x03FFFFFFu);
        text[s->offset/4u]=vanilla;
        text[s->offset/4u+1u]=s->expected_delay;
        assert(tf1_fobs_validate(text,len,base,i,wrappers[j],&old,&patch)==0);
        assert(old==vanilla);
        assert(patch==(0x0C000000u|((wrappers[j]>>2)&0x03FFFFFFu)));
        text[s->offset/4u]=patch;
        assert(tf1_fobs_validate(text,len,base,i,wrappers[j],&old,&patch)==1);
        text[s->offset/4u+1u]^=1u;
        assert(tf1_fobs_validate(text,len,base,i,wrappers[j],&old,&patch)==-3);
        text[s->offset/4u+1u]=s->expected_delay;
        text[s->offset/4u]=0;
        assert(tf1_fobs_validate(text,len,base,i,wrappers[j],&old,&patch)==-4);
        text[s->offset/4u]=vanilla;
        assert(tf1_fobs_validate(text,len,base,i,0x18890000u,&old,&patch)==-2);
        assert(tf1_fobs_validate(text,s->offset+4u,base,i,wrappers[j],&old,&patch)==-2);
    }
    assert(counts[0]==72u && counts[1]==31u && counts[2]==146u && counts[3]==9u && counts[4]==1u);
    assert(tf1_fobs_validate(text,len,base,TF1_FOBS_SITE_COUNT,wrappers[0],&(uint32_t){0},&(uint32_t){0})==-1);
    assert(sizeof(Tf1FobsFrame)==112u);
    assert(offsetof(Tf1FobsFrame,ra)==0u);
    assert(offsetof(Tf1FobsFrame,a3)==16u);
    assert(offsetof(Tf1FobsFrame,gp)==68u);
    assert(offsetof(Tf1FobsFrame,hi)==72u);
    assert(offsetof(Tf1FobsFrame,lo)==76u);
    assert(offsetof(Tf1FobsFrame,s0)==80u);
    assert(offsetof(Tf1FobsFrame,s7)==108u);
    free(text);
    puts("PASS TF1 observer 5G10.3: 259 sites, original delay slots, fail-closed, ABI frame");
    return 0;
}
