#!/usr/bin/env python3
"""Exports every image and movie of the extracted disc to an editable folder (stdlib only, ffmpeg for movies).

  GIM textures (standalone, inside EHP archives, inside .gz)  -> PNG, folder tree mirrors the disc
  card images (card/cardh_*.cip, cardm_*.cpm)                 -> one PNG per card slot
  movie/*.pmf                                                 -> .mp4 with the H.264 stream copied (no re-encoding)

Nothing that already exists in the output is replaced, so edited files survive a second run.
These are the game's own files: the output stays on your machine (assets/ is gitignored).

usage: assets_export.py [EXTRACTED_DIR [OUT_DIR]]      (defaults: extracted, assets/export)
Sanity check: assets_export.py --selftest
"""
import gzip
import os
import struct
import subprocess
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ehp  # noqa: E402
import gim  # noqa: E402

GIM_MAGIC = b"MIG.00.1PSP"


def safe(name):
    return name.replace("\\", "/").lstrip("/").replace("..", "_")


def write_png(path, w, h, rgba):
    if os.path.exists(path):
        return 0
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(gim.png(w, h, rgba))
    os.replace(tmp, path)
    return 1


def blob(name, data, out, stats, depth=0):
    """name: path without extension under out. data: bytes of a GIM, an EHP, a gzip of one of them."""
    if data[:2] == b"\x1f\x8b" and depth < 4:
        try:
            return blob(name, gzip.decompress(data), out, stats, depth + 1)
        except Exception:
            stats["skipped"] += 1
            return
    if data[:11] == GIM_MAGIC:
        try:
            w, h, rgba = gim.decode(data)
            stats["png"] += write_png(os.path.join(out, name + ".png"), w, h, rgba)
        except (SystemExit, Exception):
            stats["failed"] += 1
        return
    if data[:3] == b"EHP" and depth < 4:
        try:
            tmp = ehp_entries(data)
        except Exception:
            stats["skipped"] += 1
            return
        for ename, off, size in tmp:
            base = ename.rsplit(".", 1)[0] if ename.lower().endswith((".gim", ".gz", ".ehp")) else ename
            blob(name + "/" + safe(base), data[off:off + size], out, stats, depth + 1)
        return
    stats["skipped"] += 1


def ehp_entries(d):
    ver, total = d[3], struct.unpack_from("<I", d, 4)[0]
    count = struct.unpack_from("<I", d, 12)[0]
    ents = [struct.unpack_from("<II", d, 16 + 8 * i) for i in range(count)]
    res = []
    for i, (noff, doff) in enumerate(ents):
        name = d[noff:d.index(b"\0", noff)].decode("ascii", "replace")
        size = struct.unpack_from("<I", d, noff + len(name) + 1)[0] if ver >= 3 else \
            (ents[i + 1][1] if i + 1 < count else total) - doff
        res.append((name, doff, size))
    return res


def cards(path, name, out, stats):
    d = open(path, "rb").read()
    table_size, chunks = struct.unpack_from("<I", d, 0x10)[0], struct.unpack_from("<I", d, 0x20)[0]
    base = (0x30 + table_size + 0x7FF) & ~0x7FF
    slot = chunks * 0x800
    for i in range((len(d) - base) // slot):
        s = d[base + i * slot:base + (i + 1) * slot]
        dst = os.path.join(out, "%s/%04d.png" % (name, i))
        if os.path.exists(dst):
            continue
        try:
            if d[:3] == b"CIP":
                w, h, rgba = gim.decode(s)
                half = w // 2
                rows = [rgba[(y * w + x0) * 4:(y * w + x0 + half) * 4] for x0 in (0, half) for y in range(h)]
                stats["png"] += write_png(dst, half, h * 2, b"".join(rows))
            else:
                stats["png"] += write_png(dst, 64, 64, gim.dxt1_psp(s, 64, 64))
        except (SystemExit, Exception):
            stats["failed"] += 1


def movie(path, dst, stats):
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    tmp = dst + ".tmp.mp4"
    r = subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "fatal", "-y", "-i", path, "-an", "-c:v", "copy",
                        "-movflags", "+faststart", tmp], capture_output=True)
    if r.returncode == 0 and os.path.exists(tmp):
        os.replace(tmp, dst)
        stats["mp4"] += 1
    else:
        stats["failed"] += 1
        if os.path.exists(tmp):
            os.remove(tmp)


def one(job):
    root, out, rel = job
    stats = {"png": 0, "mp4": 0, "skipped": 0, "failed": 0}
    path = os.path.join(root, rel)
    low = rel.lower()
    name = rel.rsplit(".", 1)[0]
    if low.endswith((".cip", ".cpm")):
        cards(path, name, out, stats)
    elif low.endswith(".pmf"):
        movie(path, os.path.join(out, name + ".mp4"), stats)
    elif low.endswith((".gim", ".ehp", ".gz")):
        blob(name, open(path, "rb").read(), out, stats)
    return stats


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "extracted"
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join("assets", "export")
    jobs = []
    for dp, _, fs in os.walk(os.path.join(root, "PSP_GAME", "USRDIR")):
        for f in fs:
            if f.lower().endswith((".cip", ".cpm", ".pmf", ".gim", ".ehp", ".gz")):
                jobs.append((root, out, os.path.relpath(os.path.join(dp, f), os.path.join(root, "PSP_GAME", "USRDIR"))))
    jobs = [(os.path.join(root, "PSP_GAME", "USRDIR"), out, j[2]) for j in jobs]
    total = {"png": 0, "mp4": 0, "skipped": 0, "failed": 0}
    with Pool() as p:
        for i, s in enumerate(p.imap_unordered(one, jobs, chunksize=1), 1):
            for k in total:
                total[k] += s[k]
            if i % 25 == 0 or i == len(jobs):
                print("%d/%d files  %s" % (i, len(jobs), total), flush=True)
    print("done: %d PNG, %d mp4 written (existing files kept), %d entries not images, %d failed -> %s" %
          (total["png"], total["mp4"], total["skipped"], total["failed"], out))


def selftest():
    import tempfile
    d = tempfile.mkdtemp()
    st = {"png": 0, "mp4": 0, "skipped": 0, "failed": 0}
    p = os.path.join(d, "a.png")
    assert write_png(p, 2, 2, bytes(16)) == 1 and write_png(p, 2, 2, bytes(16)) == 0   # never replaces
    blob("x", b"not an image", d, st)
    assert st["skipped"] == 1 and safe("../a\\b") == "_/a/b"
    print("selftest ok")


if __name__ == "__main__":
    selftest() if len(sys.argv) > 1 and sys.argv[1] == "--selftest" else main()
