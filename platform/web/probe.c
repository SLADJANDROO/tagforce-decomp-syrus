/* wasm32 layout probe, browser side: prints what probe_layout.c measured with the game's own headers. */
#include <stdio.h>

unsigned probe_ptr(void), probe_ds(void), probe_shop(void), probe_title(void), probe_duel(void);

int main(void) {
    printf("pointer size : %u   (PSP: 4)\n", probe_ptr());
    printf("DsState      : 0x%X (PSP: 0x2EC)\n", probe_ds());
    printf("ShopState    : 0x%X\n", probe_shop());
    printf("Title        : 0x%X\n", probe_title());
    printf("TDuelCfg     : 0x%X\n", probe_duel());
    printf("layout checks: OK (compile-time, wasm32)\n");
    return 0;
}
