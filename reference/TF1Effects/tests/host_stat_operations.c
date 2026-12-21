/* Registry/candidate tests do not execute stat resolution; dedicated stat and
 * relation tests exercise those implementations separately. Fail closed here. */
#include "tf1_stats.h"
Tf1Status tf1_capture_field_identity(int player, int position, Tf1FieldIdentity *out)
{ (void)player; (void)position; (void)out; return TF1_STATUS_ENGINE_UNAVAILABLE; }
Tf1Status effect_modify_stats_until_end_turn(Tf1EffectContext *ctx,
    const Tf1FieldIdentity *target, Tf1Stat stat, int delta)
{ (void)ctx; (void)target; (void)stat; (void)delta; return TF1_STATUS_ENGINE_UNAVAILABLE; }

__attribute__((weak)) int tf1_host_exact2_selector(Tf1EffectContext *ctx,Tf1EffectContext *previous)
{(void)ctx;(void)previous;return 1;}

__attribute__((weak)) int tf1_host_up_to2_selector(Tf1EffectContext *c,Tf1EffectContext *p){(void)c;(void)p;return 1;}

__attribute__((weak)) void tf1_host_top_add(int p,int z,int i){(void)p;(void)z;(void)i;}

__attribute__((weak)) int tf1_host_append1_selector(Tf1EffectContext *c,Tf1EffectContext *p)
{(void)c;(void)p;return -1;}
