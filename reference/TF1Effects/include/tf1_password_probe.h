#ifndef TF1_PASSWORD_PROBE_H
#define TF1_PASSWORD_PROBE_H
#ifndef __ASSEMBLER__
#include <stdint.h>
#include <stddef.h>
/* EU modehsys EBOOT: exact original libpassword call target.
 * libpassword.prx 0x27C4 calls exported EBOOT 0x475E8 with decimal
 * uint32_t password in a0; result is Card ID, -1 if absent.
 * This only intercepts the password-to-ID conversion; the native card
 * database, ownership/save and rendering are separate dependencies. */
#define TF1_PASSWORD_SEARCH_OFFSET 0x000475E8u
#define TF1_PASSWORD_SEARCH_CONTINUE 0x000475F0u
#define TF1_PASSWORD_ORIGINAL_0 0x27BDFFF0u
#define TF1_PASSWORD_ORIGINAL_1 0xAFBF000Cu
#define TF1_PASSWORD_TEST_DONOR 4348u
#define TF1_PASSWORD_NO_OVERRIDE (-1)
/* Requires native metadata integration before exposing new Card IDs. */
#if defined(TF1_PASSWORD_CUSTOM_TEST) && !defined(TF1_NEW_CARD_RUNTIME_READY)
#error "Unsafe: new cards lack native DB and save integration"
#endif
int32_t tf1_password_probe_route(uint32_t password);
int tf1_password_probe_plan(const uint32_t words[2], uintptr_t text_base,
    uintptr_t hook, uint32_t *jump);
#endif
#endif
