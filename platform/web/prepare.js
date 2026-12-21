// First-boot asset preparation (a Worker): reads the disc image and writes every image and movie of the game as an
// ordinary, editable file into the browser's private file system (OPFS), under tagforce-assets/export/, mirroring the
// folders of the disc:
//   GIM textures (loose, inside EHP archives, inside .gz)  -> .png  (RGBA, lossless)
//   card images (card/cardh_*.cip, cardm_*.cpm)            -> .png, one per card slot
//   movie/*.pmf                                            -> .h264 (the video stream as it is; plays in VLC, ffmpeg)
// A file that already exists is never replaced, so edits survive; a finished run leaves a marker and the next boot
// skips the whole step. Messages in: {iso: File} to prepare, {zip: true} to pack the folder into one .zip.
// Messages out: {progress, total, written}, {done, written, skipped}, {zip: Blob}, {error}.
// The files are the game's own: they stay in this browser and are only handed out by the user's download.
'use strict';

const VERSION = 1;
const GIM_MAGIC = [77, 73, 71, 46, 48, 48, 46, 49, 80, 83, 80];   // "MIG.00.1PSP"

const crcTable = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  return t;
})();
function crc32(u8, c = 0) {
  c = ~c >>> 0;
  for (let i = 0; i < u8.length; i++) c = crcTable[(c ^ u8[i]) & 255] ^ (c >>> 8);
  return ~c >>> 0;
}

// ---- GIM decoder (port of tools/gim.py) ----
const u16 = (d, o) => d[o] | d[o + 1] << 8;
const u32 = (d, o) => (d[o] | d[o + 1] << 8 | d[o + 2] << 16 | d[o + 3] << 24) >>> 0;
const isGim = (d) => d.length > 11 && GIM_MAGIC.every((b, i) => d[i] === b);

function px(fmt, v) {
  if (fmt === 0) return [(v & 31) * 255 / 31 | 0, ((v >> 5) & 63) * 255 / 63 | 0, ((v >> 11) & 31) * 255 / 31 | 0, 255];
  if (fmt === 1) return [(v & 31) * 255 / 31 | 0, ((v >> 5) & 31) * 255 / 31 | 0, ((v >> 10) & 31) * 255 / 31 | 0, v >> 15 ? 255 : 0];
  if (fmt === 2) return [(v & 15) * 17, ((v >> 4) & 15) * 17, ((v >> 8) & 15) * 17, (v >> 12) * 17];
  return [v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >>> 24) & 255];
}

function dxt1(buf, w, h) {   // PSP order: the 32-bit indices first, then the two 565 colours
  const out = new Uint8Array(w * h * 4), bw = w >> 2, n = Math.min(buf.length >> 3, bw * (h >> 2));
  const c565 = (v) => [(v >> 11 & 31) * 255 / 31 | 0, (v >> 5 & 63) * 255 / 63 | 0, (v & 31) * 255 / 31 | 0];
  for (let bi = 0; bi < n; bi++) {
    const idx = u32(buf, bi * 8), c0 = u16(buf, bi * 8 + 4), c1 = u16(buf, bi * 8 + 6);
    const [r0, g0, b0] = c565(c0), [r1, g1, b1] = c565(c1);
    const pal = c0 > c1
      ? [[r0, g0, b0, 255], [r1, g1, b1, 255], [(2 * r0 + r1) / 3 | 0, (2 * g0 + g1) / 3 | 0, (2 * b0 + b1) / 3 | 0, 255],
         [(r0 + 2 * r1) / 3 | 0, (g0 + 2 * g1) / 3 | 0, (b0 + 2 * b1) / 3 | 0, 255]]
      : [[r0, g0, b0, 255], [r1, g1, b1, 255], [(r0 + r1) / 2 | 0, (g0 + g1) / 2 | 0, (b0 + b1) / 2 | 0, 255], [0, 0, 0, 0]];
    const bx = (bi % bw) * 4, by = (bi / bw | 0) * 4;
    for (let py = 0; py < 4; py++) for (let pxl = 0; pxl < 4; pxl++) {
      const o = ((by + py) * w + bx + pxl) * 4, c = pal[(idx >>> (2 * (py * 4 + pxl))) & 3];
      out[o] = c[0]; out[o + 1] = c[1]; out[o + 2] = c[2]; out[o + 3] = c[3];
    }
  }
  return out;
}

function gimHeader(d, blk) {
  const h = blk + 0x10;
  return { fmt: u16(d, h + 4), order: u16(d, h + 6), w: u16(d, h + 8), h: u16(d, h + 10), bpp: u16(d, h + 12),
           pa: u16(d, h + 14), ha: u16(d, h + 16), data: h + u32(d, h + 0x1C) };
}

function gimDecode(d) {   // -> {w, h, rgba}
  let img = null, pal = null, off = 0x10;
  while (off + 16 <= d.length) {
    const bid = u16(d, off), size = u32(d, off + 4);
    if (size === 0) break;
    if (bid === 4) img = gimHeader(d, off); else if (bid === 5) pal = gimHeader(d, off);
    off += bid === 2 || bid === 3 ? 16 : size;
  }
  if (!img) throw new Error('no image block');
  const { fmt, order, w, h, bpp, pa, ha, data } = img;
  if (fmt === 8) return { w, h, rgba: dxt1(d.subarray(data), w, h) };
  const pitch = Math.ceil(w * bpp / 8 / pa) * pa, rows = Math.ceil(h / ha) * ha;
  let buf = new Uint8Array(pitch * rows);
  buf.set(d.subarray(data, data + pitch * rows));
  if (order === 1) {   // PSP swizzle: 16-byte x 8-row blocks
    const out = new Uint8Array(buf.length), bw = pitch >> 4, bh = rows >> 3;
    let i = 0;
    for (let by = 0; by < bh; by++) for (let bx = 0; bx < bw; bx++) for (let y = 0; y < 8; y++) {
      out.set(buf.subarray(i, i + 16), (by * 8 + y) * pitch + bx * 16); i += 16;
    }
    buf = out;
  }
  let palette = null;
  if (pal) {
    const step = pal.bpp >> 3, n = pal.w * pal.h;
    palette = new Array(n);
    for (let i = 0; i < n; i++) {
      let v = 0;
      for (let k = step - 1; k >= 0; k--) v = (v * 256 + d[pal.data + i * step + k]) >>> 0;
      palette[i] = px(pal.fmt, v);
    }
  }
  const rgba = new Uint8Array(w * h * 4);
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const r = y * pitch;
    let v;
    if (fmt === 4) v = (buf[r + (x >> 1)] >> (4 * (x & 1))) & 15;
    else if (fmt === 5) v = buf[r + x];
    else {
      const s = fmt === 6 ? 2 : fmt === 7 ? 4 : bpp >> 3;
      v = 0;
      for (let k = s - 1; k >= 0; k--) v = (v * 256 + buf[r + x * s + k]) >>> 0;
    }
    const c = fmt >= 4 ? palette && palette[v] : px(fmt, v);
    if (!c) throw new Error('palette index out of range');
    const o = (y * w + x) * 4;
    rgba[o] = c[0]; rgba[o + 1] = c[1]; rgba[o + 2] = c[2]; rgba[o + 3] = c[3];
  }
  return { w, h, rgba };
}

// ---- PNG (lossless RGBA) ----
async function deflate(u8) {
  const cs = new Blob([u8]).stream().pipeThrough(new CompressionStream('deflate'));
  return new Uint8Array(await new Response(cs).arrayBuffer());
}
async function inflate(u8, kind) {
  const ds = new Blob([u8]).stream().pipeThrough(new DecompressionStream(kind));
  return new Uint8Array(await new Response(ds).arrayBuffer());
}
async function png(w, h, rgba) {
  const raw = new Uint8Array(h * (w * 4 + 1));
  for (let y = 0; y < h; y++) raw.set(rgba.subarray(y * w * 4, (y + 1) * w * 4), y * (w * 4 + 1) + 1);
  const z = await deflate(raw), parts = [new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10])];
  const chunk = (type, body) => {
    const c = new Uint8Array(12 + body.length), dv = new DataView(c.buffer);
    dv.setUint32(0, body.length);
    for (let i = 0; i < 4; i++) c[4 + i] = type.charCodeAt(i);
    c.set(body, 8);
    dv.setUint32(8 + body.length, crc32(c.subarray(4, 8 + body.length)));
    return c;
  };
  const ihdr = new Uint8Array(13), dv = new DataView(ihdr.buffer);
  dv.setUint32(0, w); dv.setUint32(4, h); ihdr[8] = 8; ihdr[9] = 6;
  parts.push(chunk('IHDR', ihdr), chunk('IDAT', z), chunk('IEND', new Uint8Array(0)));
  return new Blob(parts, { type: 'image/png' });
}

// ---- OPFS ----
let root, dirs = new Map();
async function dirOf(path) {   // path = 'a/b/c.png' -> directory handle of 'a/b'
  const parts = path.split('/').slice(0, -1);
  let key = '', d = root;
  for (const p of parts) {
    key += '/' + p;
    if (!dirs.has(key)) dirs.set(key, await d.getDirectoryHandle(p, { create: true }));
    d = dirs.get(key);
  }
  return d;
}
async function exists(path) {
  try { await (await dirOf(path)).getFileHandle(path.split('/').pop()); return true; } catch (e) { return false; }
}
async function put(path, data) {
  const fh = await (await dirOf(path)).getFileHandle(path.split('/').pop(), { create: true });
  const w = await fh.createWritable();
  await w.write(data);
  await w.close();
}

// ---- ISO9660 ----
async function readAt(file, off, len) { return new Uint8Array(await file.slice(off, off + len).arrayBuffer()); }

async function isoFiles(file) {   // [{path, lba, size}] of everything under PSP_GAME/USRDIR
  const pvd = await readAt(file, 16 * 2048, 2048);
  if (pvd[0] !== 1 || String.fromCharCode(...pvd.subarray(1, 6)) !== 'CD001') throw new Error('not an ISO9660 disc image');
  const out = [];
  async function walk(lba, size, prefix) {
    const d = await readAt(file, lba * 2048, size);
    for (let o = 0; o < size;) {
      const len = d[o];
      if (!len) { o = (o / 2048 | 0) * 2048 + 2048; continue; }
      const nl = d[o + 32];
      if (!(nl === 1 && (d[o + 33] === 0 || d[o + 33] === 1))) {
        let name = String.fromCharCode(...d.subarray(o + 33, o + 33 + nl)).replace(/;\d+$/, '');
        const e = { lba: u32(d, o + 2), size: u32(d, o + 10) }, p = prefix ? prefix + '/' + name : name;
        if (d[o + 25] & 2) await walk(e.lba, e.size, p); else out.push({ path: p, lba: e.lba, size: e.size });
      }
      o += len;
    }
  }
  await walk(u32(pvd, 158), u32(pvd, 166), '');
  return out.filter((f) => f.path.toUpperCase().startsWith('PSP_GAME/USRDIR/')).map((f) => ({ ...f, path: f.path.slice(16) }));
}

// ---- EHP ----
function ehpEntries(d) {
  const ver = d[3], total = u32(d, 4), count = u32(d, 12), ents = [];
  for (let i = 0; i < count; i++) ents.push([u32(d, 16 + 8 * i), u32(d, 20 + 8 * i)]);
  return ents.map(([noff, doff], i) => {
    let e = noff; while (d[e]) e++;
    const name = new TextDecoder('latin1').decode(d.subarray(noff, e));
    const size = ver >= 3 ? u32(d, e + 1) : (i + 1 < count ? ents[i + 1][1] : total) - doff;
    return { name, off: doff, size };
  });
}

// ---- the work ----
const stats = { written: 0, skipped: 0, failed: 0, files: 0 };
const safe = (n) => n.replace(/\\/g, '/').replace(/^\/+/, '').replace(/\.\./g, '_');
const base = (n) => /\.(gim|gz|ehp)$/i.test(n) ? n.replace(/\.[^.]*$/, '') : n;

async function writePng(path, w, h, rgba) {
  if (await exists(path)) return;
  await put(path, await png(w, h, rgba));
  stats.written++;
}

async function blob(name, d, depth = 0) {
  if (d[0] === 0x1f && d[1] === 0x8b && depth < 4) {
    try { return blob(name, await inflate(d, 'gzip'), depth + 1); } catch (e) { stats.skipped++; return; }
  }
  if (isGim(d)) {
    if (await exists(name + '.png')) return;
    try { const g = gimDecode(d); await writePng(name + '.png', g.w, g.h, g.rgba); } catch (e) { stats.failed++; }
    return;
  }
  if (d[0] === 0x45 && d[1] === 0x48 && d[2] === 0x50 && depth < 4) {   // "EHP"
    let ents;
    try { ents = ehpEntries(d); } catch (e) { stats.skipped++; return; }
    for (const { name: n, off, size } of ents) await blob(name + '/' + safe(base(n)), d.subarray(off, off + size), depth + 1);
    return;
  }
  stats.skipped++;
}

async function cards(rel, d) {
  const isCip = d[0] === 0x43 && d[1] === 0x49 && d[2] === 0x50;
  const tableSize = u32(d, 0x10), chunks = u32(d, 0x20), start = (0x30 + tableSize + 0x7FF) & ~0x7FF, slot = chunks * 0x800;
  const name = rel.replace(/\.[^.]*$/, '');
  for (let i = 0; i < Math.floor((d.length - start) / slot); i++) {
    const path = `${name}/${String(i).padStart(4, '0')}.png`, s = d.subarray(start + i * slot, start + (i + 1) * slot);
    if (await exists(path)) continue;
    try {
      if (isCip) {
        if (!isGim(s)) continue;   // slot without an image
        const g = gimDecode(s), half = g.w >> 1, out = new Uint8Array(half * g.h * 2 * 4);
        let o = 0;
        for (const x0 of [0, half]) for (let y = 0; y < g.h; y++) { out.set(g.rgba.subarray((y * g.w + x0) * 4, (y * g.w + x0 + half) * 4), o); o += half * 4; }
        await writePng(path, half, g.h * 2, out);
      } else if (s.some((b) => b)) {
        await writePng(path, 64, 64, dxt1(s, 64, 64));
      }
    } catch (e) { stats.failed++; }
  }
}

async function movie(rel, d) {   // the video elementary stream of the PSMF's MPEG-PS part
  const path = rel.replace(/\.[^.]*$/, '') + '.h264';
  if (await exists(path)) return;
  const be32 = (o) => ((d[o] << 24) | (d[o + 1] << 16) | (d[o + 2] << 8) | d[o + 3]) >>> 0;
  if (String.fromCharCode(...d.subarray(0, 4)) !== 'PSMF') { stats.skipped++; return; }
  const parts = [];
  let pos = be32(8);
  while (pos + 6 <= d.length && d[pos] === 0 && d[pos + 1] === 0 && d[pos + 2] === 1) {
    const len = d[pos + 4] << 8 | d[pos + 5], id = d[pos + 3];
    if (id === 0xBA) { pos += 14 + (d[pos + 13] & 7); continue; }
    if (id >= 0xE0 && id <= 0xEF) {
      const start = pos + 9 + d[pos + 8], end = Math.min(pos + 6 + len, d.length);
      if (start < end) parts.push(d.subarray(start, end));
    }
    pos += 6 + len;
  }
  if (!parts.length) { stats.failed++; return; }
  await put(path, new Blob(parts));
  stats.written++;
}

async function prepare(iso) {
  root = await (await navigator.storage.getDirectory()).getDirectoryHandle('tagforce-assets', { create: true });
  root = await root.getDirectoryHandle('export', { create: true });
  dirs = new Map();
  try {
    const m = await (await root.getFileHandle('.prepared')).getFile();
    if ((await m.text()).trim() === String(VERSION)) { postMessage({ done: true, written: 0, skipped: 0, already: true }); return; }
  } catch (e) { /* first boot */ }
  const files = (await isoFiles(iso)).filter((f) => /\.(ehp|gim|gz|cip|cpm|pmf)$/i.test(f.path));
  for (const f of files) {
    const d = await readAt(iso, f.lba * 2048, f.size), low = f.path.toLowerCase();
    try {
      if (low.endsWith('.cip') || low.endsWith('.cpm')) await cards(f.path, d);
      else if (low.endsWith('.pmf')) await movie(f.path, d);
      else await blob(f.path.replace(/\.[^.]*$/, ''), d);
    } catch (e) { stats.failed++; }
    stats.files++;
    if (stats.files % 5 === 0 || stats.files === files.length) postMessage({ progress: stats.files, total: files.length, written: stats.written });
  }
  await put('.prepared', String(VERSION));
  postMessage({ done: true, written: stats.written, skipped: stats.skipped, failed: stats.failed });
}

// ---- zip of the folder (store only: PNG is compressed already) ----
async function zip() {
  root = await (await navigator.storage.getDirectory()).getDirectoryHandle('tagforce-assets', { create: true });
  root = await root.getDirectoryHandle('export', { create: true });
  const list = [];
  async function walk(dir, prefix) {
    for await (const [name, h] of dir.entries()) {
      if (name === '.prepared' || name.endsWith('.crswap')) continue;
      if (h.kind === 'directory') await walk(h, prefix + name + '/'); else list.push([prefix + name, h]);
    }
  }
  await walk(root, '');
  const parts = [], central = [], enc = new TextEncoder();
  let off = 0;
  for (const [path, h] of list) {
    const f = await h.getFile(), crc = crc32(new Uint8Array(await f.arrayBuffer())), nm = enc.encode(path);
    const lh = new Uint8Array(30 + nm.length), dv = new DataView(lh.buffer);
    dv.setUint32(0, 0x04034b50, true); dv.setUint16(4, 20, true); dv.setUint16(6, 0x0800, true); dv.setUint32(14, crc, true);
    dv.setUint32(18, f.size, true); dv.setUint32(22, f.size, true); dv.setUint16(26, nm.length, true); lh.set(nm, 30);
    const ch = new Uint8Array(46 + nm.length), cv = new DataView(ch.buffer);
    cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true); cv.setUint16(8, 0x0800, true);
    cv.setUint32(16, crc, true); cv.setUint32(20, f.size, true); cv.setUint32(24, f.size, true); cv.setUint16(28, nm.length, true);
    cv.setUint32(42, off, true); ch.set(nm, 46);
    parts.push(lh, f); central.push(ch); off += lh.length + f.size;
    if (central.length % 500 === 0) postMessage({ zipProgress: central.length, total: list.length });
  }
  const csize = central.reduce((a, c) => a + c.length, 0), end = new Uint8Array(22), ev = new DataView(end.buffer);
  ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, central.length, true); ev.setUint16(10, central.length, true);
  ev.setUint32(12, csize, true); ev.setUint32(16, off, true);
  postMessage({ zip: new Blob([...parts, ...central, end], { type: 'application/zip' }), files: central.length });
}

onmessage = async (e) => {
  try {
    if (e.data.iso) await prepare(e.data.iso);
    else if (e.data.zip) await zip();
  } catch (err) { postMessage({ error: String(err && err.stack || err) }); }
};
