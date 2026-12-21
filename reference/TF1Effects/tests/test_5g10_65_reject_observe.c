/* Reuse the full native/Lua mock fixture; each rejection is a fresh process. */
#define main tf1_65_positive_fixture_main
#include "test_5g10_65_identity_lua.c"
#undef main
int main(int argc,char **argv) {
    assert(argc==2);
    assert(tf1_manifest_scan_once(argv[1])==1);
    assert(tf1_manifest_errors()==0);
    assert(tf1_lua_start()==0);
    assert(tf1_lua_native_scan_vanilla_manifests(argv[1])==0);
    assert(tf1_lua_native_program_count()==0);
    tf1_lua_stop();
    puts("PASS malformed observe rejected");
    return 0;
}
