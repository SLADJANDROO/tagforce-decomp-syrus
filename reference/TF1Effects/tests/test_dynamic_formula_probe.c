#include <assert.h>
#include "../probes/dynamic_formula/provider.h"
static unsigned occupied, reads;
static int failed_slot = -1;
Tf1Status tf1_capture_field_identity(int p, int pos, Tf1FieldIdentity *out)
{
    unsigned slot = p*5+pos;
    assert(p>=0 && p<2 && pos>=0 && pos<5); ++reads;
    if ((int)slot == failed_slot) return TF1_STATUS_ENGINE_UNAVAILABLE;
    if (!(occupied & (1u<<slot))) return TF1_STATUS_TARGET_UNAVAILABLE;
    *out = (Tf1FieldIdentity){4008, 1, p, pos}; return TF1_STATUS_OK;
}
int main(void)
{
    Tf1StatFormulaInput input = {.provider_card_id=4675, .kind=TF1_STAT_SOURCE_CONTINUOUS};
    Tf1StatDelta out;
    unsigned mask;
    /* Exhaust all 1024 occupied/empty Monster Zone combinations. */
    for (mask=0; mask<1024; ++mask) {
        unsigned i, count=0; occupied=mask; reads=0;
        for(i=0;i<10;++i) count+=(mask>>i)&1;
        assert(probe_shadow_formula(&input,0,&out)==TF1_STATUS_OK);
        assert(reads==10 && out.attack==(int)count*200 && out.defense==-(int)count*100);
    }
    occupied=1; assert(probe_shadow_formula(&input,0,&out)==TF1_STATUS_OK && out.attack==200);
    occupied=3; assert(probe_shadow_formula(&input,0,&out)==TF1_STATUS_OK && out.attack==400);
    occupied=1; assert(probe_shadow_formula(&input,0,&out)==TF1_STATUS_OK && out.attack==200);
    failed_slot=5; out=(Tf1StatDelta){9,8};
    assert(probe_shadow_formula(&input,0,&out)==TF1_STATUS_ENGINE_UNAVAILABLE);
    assert(out.attack==9 && out.defense==8);
    input.provider_card_id=4348;
    assert(probe_shadow_formula(&input,0,&out)==TF1_STATUS_INVALID_ARGUMENT);
    assert(probe_shadow_formula(0,0,&out)==TF1_STATUS_INVALID_ARGUMENT);
    return 0;
}
