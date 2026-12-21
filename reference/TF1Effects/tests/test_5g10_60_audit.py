#!/usr/bin/env python3
"""5G10.60: check availability of optional native producers and immutable EVENT.
Host only: not a PSPDEV build or PPSSPP proof.
"""
import tempfile
from pathlib import Path
from test_5g10_50_multi import ROOT, run, lua_link_args
from test_5g10_52_flip import FLAGS, SRC


def check_readiness():
    c = r'''
#include <assert.h>
#include "tf1_trigger_readiness.h"
int main(void) {
  unsigned count;
  for (count = 0; count <= 3; ++count) {
    assert(tf1_trigger_producer_ready(count ? 0 : 1, count));
    assert(!tf1_trigger_producer_ready(count ? 1 : 0, count));
    assert(!tf1_trigger_producer_ready(-3, count));
    assert(!tf1_trigger_producer_ready(-10, count));
  }
  /* Standby-only is valid even when the other three producers skip. */
  assert(tf1_trigger_producer_ready(1,0) &&
         tf1_trigger_producer_ready(1,0) &&
         tf1_trigger_producer_ready(1,0) &&
         tf1_trigger_producer_ready(0,1));
  /* A Standby hook failure prevents broker readiness. */
  assert(!tf1_trigger_producer_ready(-3,1));
  return 0;
}
'''
    with tempfile.TemporaryDirectory(prefix='tf1-5g1060-ready-') as t:
        source=Path(t)/'ready.c';out=Path(t)/'ready'
        source.write_text(c)
        run(['cc','-std=c99','-Wall','-Wextra','-Werror','-Iinclude',str(source),'-o',str(out)])
        run([str(out)])
    s=(ROOT/'src/main.c').read_text()
    assert 'tf1_trigger_producer_ready(r,tf1_ftp_count())' in s
    assert 'tf1_trigger_producer_ready(r,tf1_ntp_count())' in s
    assert 'tf1_trigger_producer_ready(r,tf1_flp_count())' in s
    assert 'tf1_trigger_producer_ready(r,tf1_stb_count())' in s
    assert s.index('int r=tf1_stb_install(')<s.index('tf1_mtp_set_ready(all_ok);')
    assert s.count('tf1_mtp_set_ready(')==1
    print('PASS 5G10.60: zero-subscriber producer skipped, subscribed producer required, fail-closed Standby, late readiness')


def check_event_immutable():
    inc,libs=lua_link_args()
    flags=FLAGS+['-DTF1_VANILLA_HERO_BATCH','-DTF1_NATIVE_STANDBY_TRIGGER']
    cases=[
      'on = {(function() EVENT.NORMAL_SUMMON = EVENT.SPECIAL_SUMMON; return EVENT.NORMAL_SUMMON end)()}',
      'on = {(function() EVENT.UNKNOWN = 6; return EVENT.UNKNOWN end)()}',
      'on = {(function() EVENT.FLIP_SUMMON = nil; return EVENT.FLIP_SUMMON end)()}',
    ]
    with tempfile.TemporaryDirectory(prefix='tf1-5g1060-symbol-') as t:
        root=Path(t);exe=root/'reject'
        run(['cc',*flags,'-DTF1_LUA_FIELD_QUERY','-DTF1_LUA_NATIVE_SELECTION',
             '-DTF1_LUA_R5_LUA_BRIDGE',*inc,'src/tf1_card_manifest.c',
             'src/tf1_lua_engine.c','src/tf1_lua_native.c',*SRC,
             'src/tf1_standby_trigger_probe.c','tests/test_5g10_58_reject_on.c',
             *libs,'-lm','-o',str(exe)])
        card=root/'cards'/'hero-clayman';card.mkdir(parents=True)
        (card/'card.toml').write_text('schema_version = 2\nid = 6312\nmode = "vanilla_effect"\n')
        for expr in cases:
            (card/'effect.lua').write_text('return effect { '+expr+', resolve = function(ctx) ctx:gain_lp(1) end }\n')
            run([str(exe),str(root/'cards')])
    print('PASS 5G10.60: 3 attempted EVENT symbol mutations rejected by real Lua 5.4')


if __name__=='__main__':
    check_readiness()
    check_event_immutable()
