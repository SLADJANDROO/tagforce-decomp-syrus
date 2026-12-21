#include "tf1_secondary_registry.h"
#include <pspkernel.h>

typedef struct OriginalRow { unsigned group, index; uint32_t offset, id, handler; } OriginalRow;
static const OriginalRow originals[] = {
#define TF1_SECONDARY_ROW(g, i, off, id, handler) {g, i, off, id, handler},
#include "tf1_secondary_rows.inc"
#undef TF1_SECONDARY_ROW
};
enum { ROW_COUNT = sizeof(originals) / sizeof(originals[0]) };
static unsigned selected[ROW_COUNT];
static uint32_t replacements[ROW_COUNT];
static size_t selected_count;
static uint32_t bound_base;

int tf1_secondary_get_source(const Tf1SecondaryContext *context,
    Tf1SecondarySource *source)
{
    const unsigned char *bytes = (const unsigned char *)context;
    unsigned packed_source, flags;
    Tf1SecondarySource value;
    if (!context || !source) return TF1_SECONDARY_ERROR_ARGUMENT;
    /* Native buffers are 24 bytes, but only these six statically established
     * identity bytes are read. Do not interpret the remaining lifecycle data. */
    value.card_id = (uint16_t)(bytes[0] | ((unsigned)bytes[1] << 8));
    packed_source = bytes[2] | ((unsigned)bytes[3] << 8);
    flags = bytes[4] | ((unsigned)bytes[5] << 8);
    value.player = packed_source & 1u;
    value.location = (packed_source >> 1) & 31u;
    value.serial = (uint16_t)((flags >> 6) & 511u);
    if (!value.card_id || value.location > 11u) return TF1_SECONDARY_ERROR_ARGUMENT;
    *source = value;
    return TF1_SECONDARY_OK;
}

static volatile uint32_t *word(uint32_t base, uint32_t offset)
{ return (volatile uint32_t *)(uintptr_t)(base + offset); }

int tf1_secondary_disabled(Tf1SecondaryContext *context, int argument)
{ (void)context; (void)argument; return 0; }

static int find_row(const Tf1SecondaryOverride *override)
{
    unsigned i, alternative = 0;
    for (i = 0; i < ROW_COUNT; ++i) {
        if (originals[i].id == override->card_id && originals[i].group == override->group) {
            if (alternative++ == override->alternative) return (int)i;
        }
    }
    return -1;
}

int tf1_secondary_apply(uint32_t base, uint32_t image_size,
    const Tf1SecondaryOverride *plan, size_t count)
{
    unsigned i;
    size_t j, k;
    if (bound_base) return TF1_SECONDARY_ERROR_STATE;
    if (!base || (base & 3u) || image_size > UINT32_MAX - base
        || (!plan && count) || count > ROW_COUNT) return TF1_SECONDARY_ERROR_ARGUMENT;
    /* Validate complete original identity/pointer layout, including relocation. */
    for (i = 0; i < ROW_COUNT; ++i) {
        const OriginalRow *r = &originals[i];
        if (r->offset > image_size || image_size - r->offset < 8u
            || r->handler >= image_size) return TF1_SECONDARY_ERROR_IMAGE;
        if (*word(base, r->offset) != r->id
            || *word(base, r->offset + 4) != base + r->handler)
            return TF1_SECONDARY_ERROR_IMAGE;
    }
    /* Validate the whole plan before the first write; alternatives are ordered. */
    for (j = 0; j < count; ++j) {
        int row = find_row(&plan[j]);
        if (row < 0) return TF1_SECONDARY_ERROR_PLAN;
        for (k = 0; k < j; ++k)
            if (selected[k] == (unsigned)row) return TF1_SECONDARY_ERROR_PLAN;
        selected[j] = (unsigned)row;
        replacements[j] = (uint32_t)(uintptr_t)(plan[j].policy
            ? plan[j].policy : tf1_secondary_disabled);
    }
    bound_base = base;
    selected_count = count;
    for (j = 0; j < count; ++j)
        *word(base, originals[selected[j]].offset + 4) = replacements[j];
    if (count) { sceKernelDcacheWritebackInvalidateAll(); sceKernelIcacheInvalidateAll(); }
    return TF1_SECONDARY_OK;
}

int tf1_secondary_restore(void)
{
    size_t j;
    if (!bound_base) return TF1_SECONDARY_ERROR_STATE;
    /* Do not overwrite patches installed by another owner after us. */
    for (j = 0; j < selected_count; ++j)
        if (*word(bound_base, originals[selected[j]].offset + 4) != replacements[j])
            return TF1_SECONDARY_ERROR_STATE;
    for (j = 0; j < selected_count; ++j) {
        const OriginalRow *r = &originals[selected[j]];
        *word(bound_base, r->offset + 4) = bound_base + r->handler;
    }
    if (selected_count) { sceKernelDcacheWritebackInvalidateAll(); sceKernelIcacheInvalidateAll(); }
    tf1_secondary_forget();
    return TF1_SECONDARY_OK;
}

void tf1_secondary_forget(void)
{ bound_base = 0; selected_count = 0; }
