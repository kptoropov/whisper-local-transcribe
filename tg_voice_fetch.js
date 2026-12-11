(async () => {
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  let el = null;
  for (let i = 0; i < 80; i++) { el = window.__vtLast; if (el && el.currentSrc) break; await sleep(100); }
  if (!el || !el.currentSrc) return JSON.stringify({ error: 'no media element' });
  el.pause();
  const src = el.currentSrc, parts = [];
  let off = 0, total = null, mime = '';
  for (let k = 0; k < 200; k++) {
    let resp = null;
    for (let t = 0; t < 5 && !resp; t++) {
      try { resp = await fetch(src, src.startsWith('blob:') ? {} : { headers: { Range: 'bytes=' + off + '-' } }); }
      catch (e) { await sleep(400); }
    }
    if (!resp) return JSON.stringify({ error: 'fetch failed at ' + off, src: src.slice(0, 120) });
    mime = resp.headers.get('content-type') || mime;
    const b = new Uint8Array(await resp.arrayBuffer()); parts.push(b); off += b.length;
    const cr = resp.headers.get('content-range');
    if (cr) total = +cr.split('/')[1];
    if (!cr || !b.length || (total && off >= total)) break;
  }
  const buf = new Uint8Array(off); let p = 0; for (const b of parts) { buf.set(b, p); p += b.length; }
  let bin = ''; for (let i = 0; i < buf.length; i += 0x8000) bin += String.fromCharCode.apply(null, buf.subarray(i, i + 0x8000));
  return JSON.stringify({ mime, size: buf.length, total, b64: btoa(bin) });
})()
