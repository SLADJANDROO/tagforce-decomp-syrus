#include "tf1_image_probe.h"
#include <assert.h>
#include <stdio.h>
static unsigned mask;
int tf1_external_graphics_ready_for_site(unsigned id, unsigned site)
{
    if (id != 4661u) return 0;
    return site == 1u ? !!(mask & 1u) : site == 2u ? !!(mask & 2u) : 0;
}
int main(void)
{
    mask=0;
    assert(tf1_image_probe_id(4661,1)==4007);
    assert(tf1_image_probe_id(4661,2)==4007);
    mask=1;
    assert(tf1_image_probe_id(4661,1)==4661);
    assert(tf1_image_probe_id(4661,2)==4007);
    mask=2;
    assert(tf1_image_probe_id(4661,1)==4007);
    assert(tf1_image_probe_id(4661,2)==4661);
    mask=3;
    assert(tf1_image_probe_id(4661,1)==4661);
    assert(tf1_image_probe_id(4661,2)==4661);
    assert(tf1_image_probe_id(4007,1)==4007);
    assert(tf1_image_probe_id(4008,1)==4008);
    puts("4Q ID routing: valid GIM direct 4661, missing GIM donor 4007: PASS");
    return 0;
}
