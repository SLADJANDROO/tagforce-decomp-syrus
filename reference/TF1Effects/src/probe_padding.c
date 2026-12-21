/* Deliberately resident padding for the high-load scalability probe. */
#ifndef TF1_PROBE_PADDING_SIZE
#define TF1_PROBE_PADDING_SIZE 0x18000
#endif

const unsigned char g_tf1_probe_padding[TF1_PROBE_PADDING_SIZE] = {
    0x54, 0x46, 0x31, 0x48
};
