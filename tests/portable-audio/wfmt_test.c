#undef NDEBUG
#include <assert.h>

int host_format(unsigned short *, const unsigned short *, ...);

int test_length(const unsigned short *s)
{
    int count = 0;
    while (*s++)
        count++;
    return count;
}

int main(void)
{
    const unsigned short pattern[] = {'%', 'c', '/', '%', '.', '2', 'f', '/', '%', 'd', 0};
    const unsigned short expected[] = {0x3042, '/', '1', '.', '2', '5', '/', '4', '2', 0};
    unsigned short output[32] = {0};
    int i;
    assert(host_format(output, pattern, 0x3042, 1.25, 42) == 9);
    for (i = 0; i <= 9; i++)
        assert(output[i] == expected[i]);
    return 0;
}
