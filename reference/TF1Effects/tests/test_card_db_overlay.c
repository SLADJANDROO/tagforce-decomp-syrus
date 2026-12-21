#include <assert.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "tf1_card_db_overlay.h"

static void put16(uint8_t *p, uint16_t n) { p[0] = (uint8_t)n; p[1] = (uint8_t)(n >> 8); }
static void put32(uint8_t *p, uint32_t n)
{
    p[0]=(uint8_t)n; p[1]=(uint8_t)(n>>8); p[2]=(uint8_t)(n>>16); p[3]=(uint8_t)(n>>24);
}
static uint16_t get16(const uint8_t *p) { return (uint16_t)((unsigned)p[0] | ((unsigned)p[1]<<8)); }
static uint32_t get32(const uint8_t *p)
{
    return (uint32_t)p[0] | ((uint32_t)p[1]<<8) | ((uint32_t)p[2]<<16) | ((uint32_t)p[3]<<24);
}
static void test_locale(uint32_t name_bytes, uint32_t desc_bytes)
{
    Tf1DbOriginalTables v = {0};
    Tf1DbOverlay o = {0};
    const Tf1NewCard *card = tf1_new_card_find(4661u);
    uint32_t prop[2];
    assert(card && card->properties.password == 22222222u);
    v.name = calloc(1, name_bytes);
    v.description = calloc(1, desc_bytes);
    v.index = calloc(1, TF1_DB_INDEX_BYTES);
    v.sort = calloc(1, TF1_DB_SORT_BYTES);
    v.genre = calloc(1, TF1_DB_GENRE_BYTES);
    v.property = calloc(1, TF1_DB_PROPERTY_BYTES);
    v.password = calloc(1, TF1_DB_PASSWORD_BYTES);
    v.internal_id = calloc(1, TF1_DB_INTID_BYTES);
    assert(v.name && v.description && v.index && v.sort && v.genre && v.property
        && v.password && v.internal_id);
    put16((uint8_t*)v.internal_id + 7u*2u, 1u);
    put32((uint8_t*)v.property + 8u, 0x80000000u | 4007u);
    put32((uint8_t*)v.index + 2480u*8u, name_bytes);
    put32((uint8_t*)v.index + 2480u*8u + 4u, desc_bytes);
    { uint32_t actual_name = 0, actual_desc = 0;
      assert(tf1_db_original_text_sizes(v.index, &actual_name, &actual_desc) == TF1_DB_OK);
      assert(actual_name == name_bytes && actual_desc == desc_bytes); }
    assert(tf1_db_overlay_build(&o, &v, card) == TF1_DB_OK);
    assert(o.source_name_size == name_bytes);
    assert(o.source_description_size == desc_bytes);
    #ifdef TF1_DB_DIAG_HIDE_ID
    assert(get16(o.internal_id + (4661u - 4000u)*2u) == 0u);
#else
    assert(get16(o.internal_id + (4661u - 4000u)*2u) == 2480u);
#endif
    assert(get16(v.internal_id + (4661u - 4000u)*2u) == 0u); /* original unchanged */
    assert(get32(o.password + 2480u*4u) == 22222222u);
    assert(tf1_new_card_pack_prop(card, prop) == TF1_NEW_CARD_OK);
    assert(get32(o.property + 2480u*8u) == prop[0]);
    assert(get32(o.property + 2480u*8u+4u) == prop[1]);
    assert((get32(o.property + 2480u*8u+4u) & 0xfu) == 0); /* Normal Monster */
    assert((get32(o.genre + 2480u*6u) & (1u << 10u)) != 0); /* tag */
    assert(get32(o.index + 2480u*8u) == name_bytes);
    assert(get32(o.index + 2480u*8u+4u) == desc_bytes);
    assert(get32(o.index + 2481u*8u) == o.name_size);
    assert(get32(o.index + 2481u*8u+4u) == o.description_size);
    assert(get16(o.name + name_bytes) == 'C');
    assert(get16(o.description + desc_bytes) == 'A');
    assert(get16(o.sort + 2480u*2u) == 2480u);
    assert(get16(o.name + o.name_size-2u) == 0);
    assert(get16(o.description + o.description_size-2u) == 0);
    tf1_db_overlay_free(&o);
    assert(!o.name && !o.internal_id);
    /* Fail closed: a slot already occupied in vanilla must NOT be stolen. */
    put16((uint8_t*)v.internal_id + (4661u - 4000u)*2u, 5);
    assert(tf1_db_overlay_build(&o, &v, card) == TF1_DB_INVALID);
    free((void*)v.name);free((void*)v.description);free((void*)v.index);
    free((void*)v.sort);free((void*)v.genre);free((void*)v.property);
    free((void*)v.password);free((void*)v.internal_id);
}


/* Reproducer for the former two-pointer false positive: internal_id and
 * password remain attached but any other CardInfo member was reloaded. */
static void test_native_root_pointer_consistency(void)
{
    Tf1DbOverlay o = {0};
    Tf1CardDbRoot root = {0};
    const uint32_t base = 0x09400000u;
    uint32_t *fields[] = {&root.name, &root.description, &root.index,
        &root.sort, &root.genre, &root.property, &root.password, &root.internal_id};
    uint8_t *buffers[8];
    unsigned i;
    /* Fixed PSP-shaped addresses in a host-only comparator test.  Never deref. */
    for (i = 0; i < 8u; ++i) {
        buffers[i] = (uint8_t *)(uintptr_t)(base + i * 0x1000u);
        *fields[i] = (uint32_t)(uintptr_t)buffers[i];
    }
    o.name=buffers[0];o.description=buffers[1];o.index=buffers[2];
    o.sort=buffers[3];o.genre=buffers[4];o.property=buffers[5];
    o.password=buffers[6];o.internal_id=buffers[7];
    assert(tf1_db_overlay_attached_mask(&o, &root) == 0xffu);
    assert(tf1_db_overlay_is_attached(&o, &root));
    for (i = 0; i < 8u; ++i) {
        const uint32_t old = *fields[i];
        *fields[i] = 0x09200000u;
        assert(tf1_db_overlay_attached_mask(&o, &root) == (0xffu ^ (1u << i)));
        assert(!tf1_db_overlay_is_attached(&o, &root));
        *fields[i] = old;
    }
    root.name = 0u;
    root.sort = 0u;
    assert(tf1_db_overlay_attached_mask(&o, &root) == (0xffu ^ 1u ^ 8u));
    assert(!tf1_db_overlay_is_attached(&o, &root));
    assert(!tf1_db_overlay_is_attached(NULL, &root));
    assert(!tf1_db_overlay_is_attached(&o, NULL));
}

int main(void)
{
    test_native_root_pointer_consistency();
    static const uint32_t originals[][2] = {
        {85780u,801952u}, {97132u,915728u}, {97492u,912824u},
        {93844u,965408u}, {98832u,892020u}, {82964u,735008u}
    };
    uint8_t bad_index[TF1_DB_INDEX_BYTES] = {0};
    uint32_t name = 0, desc = 0;
    unsigned i;
    for (i = 0; i < sizeof(originals)/sizeof(originals[0]); ++i)
        test_locale(originals[i][0], originals[i][1]);
    put32(bad_index + 2480u*8u, 1u);
    put32(bad_index + 2480u*8u + 4u, 1u);
    assert(tf1_db_original_text_sizes(bad_index, &name, &desc) == TF1_DB_INVALID);
    put32(bad_index + 2480u*8u, 85780u);
    put32(bad_index + 2480u*8u + 4u, 915728u);
    assert(tf1_db_original_text_sizes(bad_index, &name, &desc) == TF1_DB_INVALID);
    puts("RAM CardInfo overlay six EU languages: OK");
    return 0;
}
