/* Shares native mocks with the 5G10.58 integration fixture; separate process
 * for every malformed manifest, so VM/manifest caches are fresh. */
#define main tf1_58_positive_fixture_main
#include "test_5g10_58_multi_lua.c"
#undef main
int main(int argc, char **argv) {
    assert(argc==2);
    assert(tf1_manifest_scan_once(argv[1])==1);
    assert(tf1_manifest_errors()==0);
    assert(tf1_lua_start()==0);
    assert(tf1_lua_native_scan_vanilla_manifests(argv[1])==0);
    assert(tf1_lua_native_program_count()==0);
    tf1_lua_stop();
    puts("PASS invalid Lua on list rejected");
    return 0;
}
