#ifndef TF1_IMAGE_PROBE_H
#define TF1_IMAGE_PROBE_H

#ifndef __ASSEMBLER__
#include <stdint.h>

/* EU decrypted EBOOT virtual offsets, relative to its modehsys text base.
 * These are verified against the original unmodified binary at installation.
 */
#define TF1_IMAGE_REQUEST_OFFSET 0x0004DB7Cu
#define TF1_IMAGE_RESULT_OFFSET  0x0004DD24u
#define TF1_IMAGE_REQUEST_CONTINUE 0x0004DB84u
#define TF1_IMAGE_RESULT_CONTINUE  0x0004DD2Cu
#define TF1_IMAGE_REQUEST_WORD0 0x27BDFFE0u
#define TF1_IMAGE_REQUEST_WORD1 0xAFBF001Cu
#define TF1_IMAGE_RESULT_WORD0 0x27BDFFE0u
#define TF1_IMAGE_RESULT_WORD1 0xAFBF001Cu

/* The proof experiment is restricted to artwork of two EXISTING cards.
 * The NEW card 4661 is not enabled by this probe.
 */
#define TF1_IMAGE_TEST_TARGET 4348u
#define TF1_IMAGE_TEST_DONOR  4349u
/* During the FIRST metadata test, reuse a vanilla monster image from both
 * CIP paths; custom high/medium textures are not decoded yet. */
#define TF1_IMAGE_NEW_CARD_TARGET 4661u
#define TF1_IMAGE_NEW_CARD_DONOR_ID 4007u

/* Both functions share the image ID namespace; 1: request (a1), 2: result
 * (a2). This operation never changes CARD_IntID or the duel engine.
 */
uint32_t tf1_image_probe_id(uint32_t requested, uint32_t site);

/* A checked, data-only patch plan: the caller must separately verify module
 * identity, executable mapping and cache coherence before writing jumps.
 */
int tf1_image_probe_plan(const uint32_t *request_words,
                         const uint32_t *result_words,
                         uintptr_t text_base, uintptr_t request_hook,
                         uintptr_t result_hook, uint32_t out_jumps[2]);
#endif /* __ASSEMBLER__ */
#endif
