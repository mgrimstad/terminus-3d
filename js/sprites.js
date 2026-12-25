// Terminus 3D: the pictures. Every building, ship and landscape is a real 3D model rendered ahead of time (see
// art/src); this file loads those pictures, lights them for the hour, and draws them in metres where the game asks.
//
// Each picture has a day version and, if it has any lamps or windows, a night version holding only their light. For a
// given size and light the two are put together once, kept, and simply copied to the screen after that.
import { ART, VER } from '../art/manifest.js';
const IMG = new Map(), LIT = new Map();
let litPx = 0, clock = 0;
const MAXPX = 34e6;                       // how much finished picture to keep (about 135 MB)
const cl = (v, a = 0, b = 1) => v < a ? a : v > b ? b : v;
export const has = key => key in ART;
export const rect = key => ART[key];      // [x0, z0, x1, z1, width px, height px, has night]
const url = (key, n) => `art/${key}${n ? '_n' : ''}.webp?v=${VER}`;
function load(key, n) {
  const id = key + (n ? '|n' : ''); let e = IMG.get(id);
  if (e) return e;
  e = { im: new Image(), ok: false, bad: false, at: 0 }; IMG.set(id, e);
  e.im.decoding = 'async'; e.im.onload = () => { const go = () => { e.ok = true; e.at = performance.now(); }; e.im.decode ? e.im.decode().then(go, go) : go(); };
  e.im.onerror = () => { e.bad = true; setTimeout(() => IMG.delete(id), 4000); }; e.im.src = url(key, n);
  return e;
}
export function image(key) { if (!has(key)) return null; const e = load(key, 0); return e.ok ? e.im : null; }
export const ready = key => !has(key) || !!image(key);
// fetched ahead so that the game opens complete and also works offline
export async function preload(keys, step) {
  let n = 0; await Promise.all(keys.filter(has).flatMap(k => ART[k][6] ? [[k, 0], [k, 1]] : [[k, 0]]).map(async ([k, nn], i, all) => {
    const e = load(k, nn); const t0 = performance.now(); while (!e.ok && !e.bad && performance.now() - t0 < 20000) await new Promise(r => setTimeout(r, 40)); step && step(++n / all.length); }));
}
export async function cacheAll() {        // the rest, quietly, a few at a time (the service worker keeps them)
  const q = Object.keys(ART).flatMap(k => ART[k][6] ? [url(k, 0), url(k, 1)] : [url(k, 0)]);
  const w = async () => { while (q.length) { try { await (await fetch(q.pop())).blob(); } catch (e) { return; } } }; await Promise.all([w(), w(), w()]);
}
function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
// a picture at about the size it will be shown, in the light asked for. o: night 0..1, tint 'r,g,b', ta (tint strength)
export function lit(key, ppm, o = {}) {
  const A = ART[key]; if (!A) return null;
  const nq = Math.round(cl(o.night || 0) * 12), tq = o.ta ? Math.round(cl(o.ta) * 16) : 0;
  let l = 0; const full = A[4] / (A[2] - A[0]); while (l < 5 && full / 2 ** (l + 1) > ppm * 1.05) l++;
  const id = `${key}|${l}|${nq}|${tq ? o.tint + '|' + tq : ''}`; let c = LIT.get(id); clock++;
  if (c) { c.used = clock; return c; }
  const im = image(key); if (!im) return null;
  let nim = null; if (A[6] && nq > 1) { const e = load(key, 1); if (!e.ok && !e.bad) return LIT.get(key + '|last') || null; nim = e.ok ? e.im : null; }
  const w = Math.max(1, Math.round(im.naturalWidth / 2 ** l)), h = Math.max(1, Math.round(im.naturalHeight / 2 ** l));
  c = canvas(w, h); const g = c.getContext('2d'); g.imageSmoothingQuality = 'high'; g.drawImage(im, 0, 0, w, h);
  if (tq) { g.globalCompositeOperation = 'source-atop'; g.fillStyle = `rgba(${o.tint},${tq / 16})`; g.fillRect(0, 0, w, h); }
  if (nq) { g.globalCompositeOperation = 'source-atop'; g.fillStyle = `rgba(5,8,17,${0.84 * nq / 12})`; g.fillRect(0, 0, w, h); }
  if (nim) { g.globalCompositeOperation = 'lighter'; g.globalAlpha = cl(nq / 12 * 1.25 - 0.1) * (o.glow ?? 1); g.drawImage(nim, 0, 0, w, h); g.globalAlpha = 1; }
  c.used = clock; c.px = w * h; litPx += c.px; LIT.set(id, c);
  if (litPx > MAXPX) for (const [k2, v] of [...LIT].filter(x => x[1] !== c).sort((a, b) => a[1].used - b[1].used)) { LIT.delete(k2); litPx -= v.px; v.width = v.height = 0; if (litPx < MAXPX * 0.7) break; }
  return c;
}
const pxOf = ctx => { const m = ctx.getTransform(); return Math.max(Math.hypot(m.a, m.b), Math.hypot(m.c, m.d)) || 1; };
// draws a picture with its origin at (0, 0), k units to the metre, up = -y. Returns false only if there is no such picture
export function draw(ctx, key, k, o = {}) {
  const A = ART[key]; if (!A) return false;
  const sx = o.sx ?? 1, sy = o.sy ?? 1, c = lit(key, k * Math.max(Math.abs(sx), Math.abs(sy)) * pxOf(ctx), o);
  if (!c) return !((IMG.get(key) || {}).bad);
  const x = A[0] * k, y = -A[3] * k, w = (A[2] - A[0]) * k, h = (A[3] - A[1]) * k;
  if (sx !== 1 || sy !== 1) { ctx.save(); ctx.scale(sx, sy); ctx.drawImage(c, x, y, w, h); ctx.restore(); } else ctx.drawImage(c, x, y, w, h);
  return true;
}
// the same, stretched to fill a box
export function fit(ctx, key, x, y, w, h, o = {}) {
  const A = ART[key]; if (!A) return false; if (!(Math.abs(w) > 0.1 && Math.abs(h) > 0.1)) return true;
  const c = lit(key, Math.max(Math.abs(w) / (A[2] - A[0]), Math.abs(h) / (A[3] - A[1])) * pxOf(ctx), o); if (!c) return !((IMG.get(key) || {}).bad);
  if (w < 0 || h < 0) { ctx.save(); ctx.translate(x + (w < 0 ? -w : 0), y + (h < 0 ? -h : 0)); ctx.scale(Math.sign(w), Math.sign(h)); ctx.drawImage(c, 0, 0, Math.abs(w), Math.abs(h)); ctx.restore(); } else ctx.drawImage(c, x, y, w, h);
  return true;
}
// a landscape strip repeated across [x0, x1]; `off` slides it, `base` is where its height 0 sits, k units per metre
export function strip(ctx, key, x0, x1, base, k, off = 0, o = {}) {
  const A = ART[key]; if (!A) return false; const c = lit(key, k * pxOf(ctx), o); if (!c) return !((IMG.get(key) || {}).bad);
  const w = (A[2] - A[0]) * k, h = (A[3] - A[1]) * k; if (w < 4) return true;
  const y = o.down ? base : base - A[3] * k; let x = x0 - (((x0 + off) % w) + w) % w;
  for (let n = 0; x < x1 && n < 400; x += w, n++) ctx.drawImage(c, x, y, w + 0.6 / pxOf(ctx), h);
  return true;
}
// a length of girder between two points, w units deep, tiled from the rendered one
export function girder(ctx, x0, y0, x1, y1, w, o = {}) {
  const A = ART.s_truss; if (!A) return false; const L = Math.hypot(x1 - x0, y1 - y0); if (L < 0.5) return true;
  const k = w / 1.3, c = lit('s_truss', k * pxOf(ctx), o); if (!c) return true;
  const T = 20 * k, h = (A[3] - A[1]) * k, q = c.width / (A[2] - A[0]), sx0 = (-10 - A[0]) * q;
  ctx.save(); ctx.translate(x0, y0); ctx.rotate(Math.atan2(y1 - y0, x1 - x0));
  for (let x = 0; x < L; x += T) { const p = Math.min(T, L - x); ctx.drawImage(c, sx0, 0, Math.max(1, p / k * q), c.height, x, -h / 2, p, h); }
  ctx.restore(); return true;
}
