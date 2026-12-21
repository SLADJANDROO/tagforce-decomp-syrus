// The "Textures" menu of the page. Texture patches are PPSSPP texture packs (a .zip with textures.ini and PNGs named by
// the hash of the texture, the format platform/pc/texmod.c reads), so the packs made for the emulator install as they
// are. Installed packs live in the browser's private file system (OPFS, tagforce-assets/packs/<name>/...) and are copied
// into the game's /mods when it starts (pre.js). Everything is local: nothing is uploaded.
'use strict';
const TX = (() => {
  const enc = new TextEncoder(), dec = new TextDecoder();
  const crcTable = (() => { const t = new Uint32Array(256); for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xEDB88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; } return t; })();
  const crc32 = (u8) => { let c = ~0 >>> 0; for (let i = 0; i < u8.length; i++) c = crcTable[(c ^ u8[i]) & 255] ^ (c >>> 8); return ~c >>> 0; };

  // ---- zip: reading (stored or deflated entries, read lazily from the File) and writing (stored) ----
  async function zipEntries(file) {
    const tailLen = Math.min(file.size, 65557), tail = new Uint8Array(await file.slice(file.size - tailLen).arrayBuffer());
    let e = tailLen - 22;
    while (e >= 0 && !(tail[e] === 0x50 && tail[e + 1] === 0x4b && tail[e + 2] === 5 && tail[e + 3] === 6)) e--;
    if (e < 0) throw new Error('not a zip file');
    const dv = new DataView(tail.buffer), count = dv.getUint16(e + 10, true), csize = dv.getUint32(e + 12, true), coff = dv.getUint32(e + 16, true);
    if (count === 0xFFFF || coff === 0xFFFFFFFF) throw new Error('zip64 archives are not supported');
    const cd = new Uint8Array(await file.slice(coff, coff + csize).arrayBuffer()), cv = new DataView(cd.buffer), out = [];
    for (let o = 0, i = 0; i < count; i++) {
      const flags = cv.getUint16(o + 8, true), nl = cv.getUint16(o + 28, true), xl = cv.getUint16(o + 30, true), ml = cv.getUint16(o + 32, true);
      out.push({ name: dec.decode(cd.subarray(o + 46, o + 46 + nl)), method: cv.getUint16(o + 10, true), csize: cv.getUint32(o + 20, true),
                 size: cv.getUint32(o + 24, true), off: cv.getUint32(o + 42, true), utf8: !!(flags & 0x800) });
      o += 46 + nl + xl + ml;
    }
    return out;
  }
  async function zipRead(file, ent) {
    const lh = new DataView(await file.slice(ent.off, ent.off + 30).arrayBuffer());
    const start = ent.off + 30 + lh.getUint16(26, true) + lh.getUint16(28, true);
    const raw = file.slice(start, start + ent.csize);
    if (ent.method === 0) return new Uint8Array(await raw.arrayBuffer());
    if (ent.method !== 8) throw new Error('unsupported zip method ' + ent.method);
    return new Uint8Array(await new Response(raw.stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  }
  function zipBuild(files) {   // [{path, data: Uint8Array}] -> Blob
    const parts = [], central = [];
    let off = 0;
    for (const f of files) {
      const nm = enc.encode(f.path), crc = crc32(f.data);
      const lh = new Uint8Array(30 + nm.length), dv = new DataView(lh.buffer);
      dv.setUint32(0, 0x04034b50, true); dv.setUint16(4, 20, true); dv.setUint16(6, 0x0800, true); dv.setUint32(14, crc, true);
      dv.setUint32(18, f.data.length, true); dv.setUint32(22, f.data.length, true); dv.setUint16(26, nm.length, true); lh.set(nm, 30);
      const ch = new Uint8Array(46 + nm.length), cv = new DataView(ch.buffer);
      cv.setUint32(0, 0x02014b50, true); cv.setUint16(4, 20, true); cv.setUint16(6, 20, true); cv.setUint16(8, 0x0800, true);
      cv.setUint32(16, crc, true); cv.setUint32(20, f.data.length, true); cv.setUint32(24, f.data.length, true); cv.setUint16(28, nm.length, true);
      cv.setUint32(42, off, true); ch.set(nm, 46);
      parts.push(lh, f.data); central.push(ch); off += lh.length + f.data.length;
    }
    const csize = central.reduce((a, c) => a + c.length, 0), end = new Uint8Array(22), ev = new DataView(end.buffer);
    ev.setUint32(0, 0x06054b50, true); ev.setUint16(8, central.length, true); ev.setUint16(10, central.length, true);
    ev.setUint32(12, csize, true); ev.setUint32(16, off, true);
    return new Blob([...parts, ...central, end], { type: 'application/zip' });
  }

  // ---- installed packs in OPFS ----
  async function assetsDir() { return (await navigator.storage.getDirectory()).getDirectoryHandle('tagforce-assets', { create: true }); }
  async function meta() {
    const root = await assetsDir();
    try { return JSON.parse(await (await (await root.getFileHandle('packs.json')).getFile()).text()); } catch (e) { return { order: [], disabled: [] }; }
  }
  async function saveMeta(m) {
    const w = await (await (await assetsDir()).getFileHandle('packs.json', { create: true })).createWritable();
    await w.write(JSON.stringify(m)); await w.close();
  }
  async function deepDir(root, parts) { let d = root; for (const p of parts) d = await d.getDirectoryHandle(p, { create: true }); return d; }

  async function install(file, progress) {
    const all = (await zipEntries(file)).filter((e) => !e.name.endsWith('/'));
    // the pack's root is the folder of its textures.ini (the zip may hold it at the top or inside ULUS10136/...)
    const inis = all.filter((e) => /(^|\/)textures\.ini$/i.test(e.name)).sort((a, b) => a.name.length - b.name.length);
    if (!inis.length) throw new Error('no textures.ini in the zip: this is not a texture pack');
    const prefix = inis[0].name.slice(0, inis[0].name.length - 'textures.ini'.length);
    let name = file.name.replace(/\.zip$/i, '').replace(/[^\w.-]+/g, '_') || 'pack';
    const m = await meta();
    if (m.order.includes(name)) await remove(name);
    const packs = await (await assetsDir()).getDirectoryHandle('packs', { create: true });
    const base = await packs.getDirectoryHandle(name, { create: true });
    const files = all.filter((e) => e.name.startsWith(prefix));
    let n = 0;
    for (const e of files) {
      const rel = e.name.slice(prefix.length).split('/').filter(Boolean);
      const dir = await deepDir(base, rel.slice(0, -1));
      const w = await (await dir.getFileHandle(rel[rel.length - 1], { create: true })).createWritable();
      await w.write(await zipRead(file, e)); await w.close();
      if (progress && ++n % 20 === 0) progress(n, files.length);
    }
    const m2 = await meta();
    m2.order = m2.order.filter((x) => x !== name).concat(name);
    m2.disabled = m2.disabled.filter((x) => x !== name);
    await saveMeta(m2);
    return { name, files: files.length };
  }
  async function remove(name) {
    const packs = await (await assetsDir()).getDirectoryHandle('packs', { create: true });
    try { await packs.removeEntry(name, { recursive: true }); } catch (e) { /* already gone */ }
    const m = await meta();
    m.order = m.order.filter((x) => x !== name); m.disabled = m.disabled.filter((x) => x !== name);
    await saveMeta(m);
  }
  async function setEnabled(name, on) {
    const m = await meta();
    m.disabled = m.disabled.filter((x) => x !== name);
    if (!on) m.disabled.push(name);
    await saveMeta(m);
  }
  return { zipEntries, zipRead, zipBuild, install, remove, setEnabled, meta, crc32 };
})();
