#include "tf1_image_probe.h"
#include <assert.h>
#include <stdio.h>

int main(void)
{
    const uint32_t correct[] = {TF1_IMAGE_REQUEST_WORD0, TF1_IMAGE_REQUEST_WORD1};
    const uint32_t wrong[] = {TF1_IMAGE_REQUEST_WORD0, 0};
    uint32_t jumps[2] = {0,0};
    assert(tf1_image_probe_plan(correct, correct, 0x08800000u,
        0x08e10000u, 0x08e11000u, jumps) == 0);
    assert(jumps[0] == (0x08000000u | ((0x08e10000u >> 2) & 0x03ffffffu)));
    assert(jumps[1] == (0x08000000u | ((0x08e11000u >> 2) & 0x03ffffffu)));
    assert(tf1_image_probe_plan(correct, wrong, 0x08800000u,
        0x08e10000u, 0x08e11000u, jumps) == -2);
    assert(tf1_image_probe_plan(correct, correct, 0x08800000u,
        0x18010000u, 0x08e11000u, jumps) == -3);
#ifdef TF1_IMAGE_NEW_CARD_DONOR
    assert(tf1_image_probe_id(4661, 1) == 4007u);
    assert(tf1_image_probe_id(4661, 2) == 4007u);
#else
    assert(tf1_image_probe_id(4661, 1) == 4661u);
#endif
#ifdef TF1_IMAGE_SWAP_TEST
    assert(tf1_image_probe_id(4348, 1) == 4349);
    assert(tf1_image_probe_id(4348, 2) == 4349);
#else
    assert(tf1_image_probe_id(4348, 1) == 4348);
#endif
    assert(tf1_image_probe_id(4349, 1) == 4349);
    puts("guarded EBOOT image redirect and vanilla fallback: OK");
    return 0;
}
