#define _GNU_SOURCE
#include <assert.h>
#include <stdint.h>
#include <string.h>
#include <sys/mman.h>
#include "tf1_secondary_registry.h"
typedef struct Row { unsigned group; uint32_t offset, id, handler; } Row;
static const Row rows[] = {
#define TF1_SECONDARY_ROW(g, i, off, id, handler) {g, off, id, handler},
#include "tf1_secondary_rows.inc"
#undef TF1_SECONDARY_ROW
};
static unsigned flushes;
void sceKernelDcacheWritebackInvalidateAll(void) { ++flushes; }
void sceKernelIcacheInvalidateAll(void) { ++flushes; }
static uint32_t *at(uint32_t base, uint32_t offset)
{ return (uint32_t *)(uintptr_t)(base + offset); }
int main(void)
{
    unsigned char context[24] = {0};
    Tf1SecondarySource source = {0};
    const size_t size = 0x120000;
    void *memory = mmap(NULL, size, PROT_READ | PROT_WRITE,
                       MAP_PRIVATE | MAP_ANONYMOUS | MAP_32BIT, -1, 0);
    uint32_t base;
    unsigned i, j, first = 0, second = 0;
    Tf1SecondaryOverride plan[2];
    assert(memory != MAP_FAILED && (uintptr_t)memory <= UINT32_MAX);
    context[0] = 0xFC; context[1] = 0x10; /* 4348 */
    context[2] = (11u << 1) | 1u;
    context[4] = 0xC0; context[5] = 0x7F; /* serial 511 */
    assert(tf1_secondary_get_source((const Tf1SecondaryContext *)context, &source) == TF1_SECONDARY_OK);
    assert(source.card_id == 4348 && source.player == 1 && source.location == 11 && source.serial == 511);
    context[2] = 0;
    assert(tf1_secondary_get_source((const Tf1SecondaryContext *)context, &source) == TF1_SECONDARY_OK);
    assert(source.player == 0 && source.location == 0);
    context[2] = 24; /* invalid position */
    source.card_id = 123;
    assert(tf1_secondary_get_source((const Tf1SecondaryContext *)context, &source) == TF1_SECONDARY_ERROR_ARGUMENT);
    assert(source.card_id == 123); /* invalid read never publishes partial data */
    assert(tf1_secondary_get_source(NULL, &source) == TF1_SECONDARY_ERROR_ARGUMENT);
    base = (uint32_t)(uintptr_t)memory;
    memset(memory, 0, size);
    for (i = 0; i < sizeof(rows)/sizeof(rows[0]); ++i) {
        *at(base, rows[i].offset) = rows[i].id;
        *at(base, rows[i].offset + 4) = base + rows[i].handler;
        for (j = 0; j < i; ++j)
            if (rows[i].group == rows[j].group && rows[i].id == rows[j].id) {
                first = j; second = i;
            }
    }
    assert(second != 0);
    /* Bootstrap diagnostic verifies without modifying a single callback. */
    assert(tf1_secondary_apply(base, size, NULL, 0) == TF1_SECONDARY_OK);
    for (i = 0; i < sizeof(rows)/sizeof(rows[0]); ++i)
        assert(*at(base, rows[i].offset + 4) == base + rows[i].handler);
    assert(flushes == 0);
    tf1_secondary_forget();
    plan[0] = (Tf1SecondaryOverride){rows[first].id, rows[first].group, 0, NULL};
    plan[1] = plan[0];
    assert(tf1_secondary_apply(base, size, plan, 2) == TF1_SECONDARY_ERROR_PLAN);
    assert(*at(base, rows[first].offset + 4) == base + rows[first].handler);
    assert(flushes == 0);
    *at(base, rows[0].offset + 4) = rows[0].handler; /* unrelocated pointer */
    assert(tf1_secondary_apply(base, size, plan, 1) == TF1_SECONDARY_ERROR_IMAGE);
    assert(flushes == 0);
    *at(base, rows[0].offset + 4) = base + rows[0].handler;
    assert(tf1_secondary_apply(base, rows[0].offset, plan, 1) == TF1_SECONDARY_ERROR_IMAGE);
    plan[1].group = 8;
    assert(tf1_secondary_apply(base, size, plan, 2) == TF1_SECONDARY_ERROR_PLAN);
    assert(tf1_secondary_apply(base, size, plan, 1) == TF1_SECONDARY_OK);
    assert(*at(base, rows[first].offset + 4) == (uint32_t)(uintptr_t)tf1_secondary_disabled);
    assert(*at(base, rows[second].offset + 4) == base + rows[second].handler);
    assert(tf1_secondary_disabled(NULL, 0) == 0);
    assert(tf1_secondary_apply(base, size, plan, 1) == TF1_SECONDARY_ERROR_STATE);
    *at(base, rows[first].offset + 4) = 123;
    assert(tf1_secondary_restore() == TF1_SECONDARY_ERROR_STATE);
    assert(*at(base, rows[first].offset + 4) == 123);
    *at(base, rows[first].offset + 4) = (uint32_t)(uintptr_t)tf1_secondary_disabled;
    assert(tf1_secondary_restore() == TF1_SECONDARY_OK);
    for (i = 0; i < sizeof(rows)/sizeof(rows[0]); ++i) {
        assert(*at(base, rows[i].offset) == rows[i].id);
        assert(*at(base, rows[i].offset + 4) == base + rows[i].handler);
    }
    assert(flushes == 4);
    plan[0].alternative = 1;
    assert(tf1_secondary_apply(base, size, plan, 1) == TF1_SECONDARY_OK);
    assert(*at(base, rows[first].offset + 4) == base + rows[first].handler);
    assert(*at(base, rows[second].offset + 4) == (uint32_t)(uintptr_t)tf1_secondary_disabled);
    assert(tf1_secondary_restore() == TF1_SECONDARY_OK);
    assert(*at(base, rows[second].offset + 4) == base + rows[second].handler);
    munmap(memory, size);
    return 0;
}
