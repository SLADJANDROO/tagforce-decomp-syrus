#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <sys/mman.h>
#include "tf1_dynamic_cards.h"
#include "tf1_archetypes.h"

static int mock_vanilla(uint32_t id) { return id==6313 ? 2 : 0; }
static uint32_t encode_jump(uint32_t target) { return 0x08000000u | ((target>>2)&0x03ffffffu); }
static uint32_t word(volatile uint8_t *base, unsigned off) {
    return *(volatile uint32_t *)(void *)(base+off);
}
static void setword(volatile uint8_t *base, unsigned off, uint32_t w) {
    *(volatile uint32_t *)(void *)(base+off)=w;
}
int main(void) {
    const uint32_t base_addr=0x00100000u, image_size=0x00200000u;
    volatile uint8_t *image=mmap((void *)(uintptr_t)base_addr,image_size,
        PROT_READ|PROT_WRITE|PROT_EXEC,MAP_PRIVATE|MAP_ANONYMOUS|MAP_FIXED_NOREPLACE,-1,0);
    unsigned i;
    unsigned line=0;
    int status;
    const char *toml=
        "schema_version=2\nid=6833\nname=\"Test\"\n"
        "description=\"Shared bridge\"\npassword=\"28316833\"\n"
        "restriction=\"unlimited\"\narchetypes=[\"elemental_hero\",\"destiny_hero\",\"shadow_dragon\"]\n"
        "[properties]\nkind=\"normal\"\nattribute=\"dark\"\ntype=\"dragon\"\nlevel=4\n"
        "icon=\"normal\"\nrarity=0\natk=1000\ndef=1200\n";
    assert(image!=(void *)-1);
    assert((uintptr_t)&mock_vanilla < 0x10000000u);
    assert(tf1_dynamic_add_text(toml,6833,&line)==0);
    for(i=1;i<=25;++i) {
        const Tf1NativeArchetype *d=tf1_archetypes_native(i);
        unsigned n=(d->prx_stub_offset-0xFA218)/8;
        setword(image,0xFCE1C+4*n,d->nid);
        setword(image,d->prx_stub_offset,encode_jump((uintptr_t)&mock_vanilla));
        setword(image,d->prx_stub_offset+4,0);
    }
    /* Preflight must reject a bad NID with no stub patched. */
    setword(image,0xFCE1C+4*(0xFC320-0xFA218)/8,0);
    assert(tf1_archetypes_bridge_install(base_addr,image_size)==-3);
    assert(tf1_archetypes_bridge_installed()==0);
    assert(word(image,0xFC2D0)==encode_jump((uintptr_t)&mock_vanilla));
    setword(image,0xFCE1C+4*(0xFC320-0xFA218)/8,0x914562b0);
    /* Reject unresolved ACTIVE import, leaving all stubs unchanged. */
    setword(image,0xFC320,0x03e00008);
    assert(tf1_archetypes_bridge_install(base_addr,image_size)==-4);
    assert(word(image,0xFC2D0)==encode_jump((uintptr_t)&mock_vanilla));
    setword(image,0xFC320,encode_jump((uintptr_t)&mock_vanilla));
    status=tf1_archetypes_bridge_install(base_addr,image_size);
    assert(status==0);
    assert(tf1_archetypes_bridge_installed()==2);
    assert(word(image,0xFC2D0)!=encode_jump((uintptr_t)&mock_vanilla));
    assert(word(image,0xFC320)!=encode_jump((uintptr_t)&mock_vanilla));
    assert(word(image,0xFC180)==encode_jump((uintptr_t)&mock_vanilla));
    assert(tf1_archetypes_matches(6313,9)==2);
    assert(tf1_archetypes_matches(6833,9)==1);
    assert(tf1_archetypes_matches(6833,11)==1);
    {
        uint64_t custom;
        assert(tf1_archetypes_resolve("shadow_dragon",&custom)==0);
        assert(tf1_archetypes_matches(6833,custom)==1);
    }
    assert(tf1_archetypes_matches(6105,9)==0);
    assert(tf1_archetypes_matches(6833,7)==0);
    assert(tf1_archetypes_matches(99999,9)==0);
    assert(tf1_archetypes_bridge_install(base_addr,image_size)==0);
    tf1_archetypes_bridge_forget();
    assert(tf1_archetypes_bridge_installed()==0);
    assert(tf1_archetypes_matches(6833,9)==1);
    assert(munmap((void *)image,image_size)==0);
    puts("5D2 generic shared bridge: NID guards, atomic install, vanilla + custom, optional absent PASS");
    return 0;
}
