#!/usr/bin/env python3
"""Convert 22x30 PNG into independent 32x32 PSP DXT1 thumbnail.gim.

The padding is performed in the external file, so no renderer-time format
conversion, atlas synthesis, atlas patching or changes to the game image.
"""
import argparse
import struct
from pathlib import Path
from PIL import Image

WIDTH, HEIGHT, PAD = 22, 30, 32


def rgb565(r, g, b):
    return ((r * 31 + 127) // 255 << 11) | ((g * 63 + 127) // 255 << 5) | ((b * 31 + 127) // 255)


def unpack565(x):
    return (((x >> 11) & 31) * 255 // 31, ((x >> 5) & 63) * 255 // 63, (x & 31) * 255 // 31)


def bc1_block(px):
    # Select endpoints on brightness, then fit indices to the DXT1 palette.
    bright = lambda c: (c[0] * 299 + c[1] * 587 + c[2] * 114)
    lo = min(px, key=bright)
    hi = max(px, key=bright)
    c0 = rgb565(*hi)
    c1 = rgb565(*lo)
    if c0 <= c1:
        if c1 > 0:
            c1 -= 1
            c0 = max(c0, c1 + 1)
        else:
            c0 = 1
            c1 = 0
    a, b = unpack565(c0), unpack565(c1)
    palette = [a, b,
               tuple((2 * a[i] + b[i]) // 3 for i in range(3)),
               tuple((a[i] + 2 * b[i]) // 3 for i in range(3))]
    indices = 0
    for i, color in enumerate(px):
        best = min(range(4), key=lambda j: sum((color[k] - palette[j][k]) ** 2 for k in range(3)))
        indices |= best << (2 * i)
    return struct.pack('<HHI', c0, c1, indices)


def make_gim(im):
    if im.size != (WIDTH, HEIGHT):
        raise ValueError('Thumbnail source must be exactly 22x30 pixels')
    rgba = im.convert('RGBA')
    # Extend edge colors in right/bottom padding so DXT1 blocks have no
    # black fringe along the 22x30 visible rectangle.
    src = rgba.load()
    canvas = [[tuple(src[min(x, WIDTH-1), min(y, HEIGHT-1)][:3]) for x in range(PAD)]
              for y in range(PAD)]
    pixels = bytearray()
    for by in range(0, PAD, 4):
        for bx in range(0, PAD, 4):
            block = [canvas[by + dy][bx + dx] for dy in range(4) for dx in range(4)]
            pixels += bc1_block(block)
    assert len(pixels) == 512

    # Canonical 0x80-byte DXT1 GIM header, as used by TF1 cardm.gim.
    header = bytearray(0x80)
    header[:11] = b'MIG.00.1PSP'
    for off, kind, block_size in [(0x10, 2, 0x270), (0x20, 3, 0x260), (0x30, 4, 0x250)]:
        # Original PSP GIM root/image-parent links retain 0x10 in the
        # second size/child field; only the image DATA block uses size twice.
        child = block_size if kind == 4 else 16
        struct.pack_into('<HHIII', header, off, kind, 0, block_size, child, 16)
    struct.pack_into('<HHHHHHHHHH', header, 0x40,
                     0x30, 0, 8, 0, 32, 32, 4, 4, 4, 2)
    struct.pack_into('<IIII', header, 0x58, 0x30, 0x40, 0x40 + len(pixels), 0)
    struct.pack_into('<HHHH', header, 0x68, 1, 1, 3, 1)
    struct.pack_into('<I', header, 0x70, 0x40)
    return bytes(header) + pixels


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--png', type=Path, required=True)
    ap.add_argument('--out-gim', type=Path, required=True)
    a = ap.parse_args()
    with Image.open(a.png) as im:
        data = make_gim(im)
    a.out_gim.parent.mkdir(parents=True, exist_ok=True)
    a.out_gim.write_bytes(data)
    print('Wrote', a.out_gim, len(data), 'bytes (32x32 DXT1; 22x30 visible)')

if __name__ == '__main__':
    main()
