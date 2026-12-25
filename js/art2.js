// Terminus 3D — the bridge from the game to the v10 art (dev/kit.js and dev/designs). The designs are drawn in
// metres; each call here picks the scale, switches the art kit to the v10 palette and finish for the length of the
// draw, sets its clock and its light, and puts everything back afterwards, so nothing else that shares the kit (the
// developer gallery) is touched. Every entry point is wrapped so that if a drawing ever throws, the game falls back to
// its previous art for that object instead of breaking the frame.
import * as K from '../dev/kit.js';
import { App } from './app.js';
import * as SP from './sprites.js';
// the light on the Space Center: { day, dusk }, set by the renderer before it draws the base
export const sunNow = { day: 1, dusk: 0 };
const lightOf = night => ({ night, tint: '255,138,66', ta: 0.3 * sunNow.dusk * sunNow.day });
import { drawBuilding3 } from '../dev/designs/buildings3.js';
import { drawBuilding2 } from '../dev/designs/buildings.js';
import { drawSolarTower, drawWindFarm } from '../dev/designs/power9.js';
import { drawModule2, MOD2, berth, drawSat2, drawPayload2, drawStore2 } from '../dev/designs/craft.js';
import { drawArk3, ARK_BOX } from '../dev/designs/ark3.js';
import { colonyModule10 } from '../dev/designs/colony7.js';
import { drawLevel, LVL_W } from '../dev/designs/colonylvl.js';
import { drawJovus3, jovusLayout3, drawSkyhook3, skyLayout, scoopXs, orbHubLevel, ORB_POP } from '../dev/designs/orbital3.js';
export { orbHubLevel, ORB_POP };

export { ARK_BOX, LVL_W };
let failed = new Set();                 // anything that threw once is not tried again this session
export const failedArt = () => [...failed];      // (for tests)
// (the canvas's own pixel scale, which is capped below the phone's: the phone's made every drawing pick less detail)
const dpr = () => (App && App.dpr) || (typeof window !== 'undefined' && window.devicePixelRatio) || 1;
// A negative radius makes canvas ellipse() and arc() throw, and a throw switches that drawing to its old art for the rest
// of the session. Shapes that grow in as they are built pass through tiny and inset sizes, so clamp radii at zero
// (a zero-size shape draws nothing) rather than lose the drawing over one frame's arithmetic.
if (typeof CanvasRenderingContext2D !== 'undefined' && !CanvasRenderingContext2D.prototype.__gfSafe) {
  for (const P of [CanvasRenderingContext2D.prototype, typeof OffscreenCanvasRenderingContext2D !== 'undefined' && OffscreenCanvasRenderingContext2D.prototype, typeof Path2D !== 'undefined' && Path2D.prototype].filter(Boolean)) {
    const el = P.ellipse, ar = P.arc;
    if (el) P.ellipse = function (x, y, rx, ry, ...r) { return el.call(this, x, y, rx > 0 ? rx : 0, ry > 0 ? ry : 0, ...r); };
    if (ar) P.arc = function (x, y, rr, ...r) { return ar.call(this, x, y, rr > 0 ? rr : 0, ...r); };
  }
  CanvasRenderingContext2D.prototype.__gfSafe = true;
}
function run(key, ctx, t, night, bias, fn) {
  if (failed.has(key)) return false;
  const ps = K.style(); ctx.save();
  try {
    K.setStyle(10); K.setTime(t); K.setNight(night);
    const m = ctx.getTransform(); K.setDetailBias(Math.max(0.3, Math.hypot(m.a, m.b) / dpr()) * bias);
    fn(); return true;
  } catch (e) { failed.add(key); console.warn('art2 fallback', key, e); return false; }
  finally { ctx.restore(); K.setStyle(ps); K.setDetailBias(1); K.setNight(0); }
}

// ---------------------------------------------------------------- base buildings
// the base draws each plot at 140 units wide; the designs are 64 m wide plots, so 1 m = 1.875 units
export const BK = 2.1;
export function building(ctx, type, L, t, night, rocket, ghost, drawRocket, rocketH, towerH) {
  const k = BK, o = lightOf(night), lv = Math.max(1, Math.min(10, L)), lg = Math.max(1, Math.min(5, L));
  if (type === 'complex') return SP.draw(ctx, 'b_complex1', k, o);
  return run('b:' + type, ctx, t, night, 1.4, () => {
    if (type === 'pad') {
      const deck = 5.2, th = Math.max(22, towerH || 40), tx = -14.5;
      tower(ctx, tx, 3.5, th, k, o);
      SP.draw(ctx, 'b_pad' + lg, k, o);
      if (rocket && !ghost && drawRocket) { ctx.save(); ctx.translate(0, -deck * k); drawRocket(ctx, k); ctx.restore(); }
      const reach = -tx - 3.4 - 1.6, on = rocket && !ghost ? 1 : 0.3, H = rocketH || 30;
      [[0.3, 0], [0.62, 0], [0.86, 1]].forEach(([f, c]) => { const y = Math.min(th - 5, deck + H * f); SP.draw(ctxAt(ctx, (tx + 3.3) * k, -y * k), 'p_arm' + c, k, { ...o, sx: reach * on / 10, sy: 0.9 }); ctx.restore(); });
      if (rocket && !ghost) K.vapor(ctx, 2.2, -deck - H * 0.55, k, 0.8, 5, 1.1, 5);
      return;
    }
    SP.draw(ctx, 'b_' + type + (type === 'hangar' ? lg : lv), k, o);
    if (type === 'wind') {
      const h = 26 + lv * 0.42, T = [[1.6, h, 1]]; if (lv >= 6) T.push([22, h * 0.86, 0.82]); if (lv >= 10) T.push([-13.5, h * 0.8, 0.75]);
      T.forEach(([x, hh, s], i) => { ctx.save(); ctx.translate((x + 0.35) * k, -(hh * 0.95 + 0.95 * s + 0.15) * k); ctx.rotate(t * (0.75 + i * 0.12) + i); SP.draw(ctx, 'p_blades', k * s, o); ctx.restore(); });
    } else if (type === 'fuel') {
      for (let i = 0; i < 3; i++) K.vapor(ctx, -27.1 + i * 4.5, -10.4 - lv * 0.12, k, 0.8, i + 3, 0.8, 5);
      const x = 28.5 * k, y = -(36.4 + lv * 0.42) * k, fl = 1 + 0.18 * Math.sin(t * 13) + 0.12 * Math.sin(t * 23.7);       // the flare
      ctx.globalCompositeOperation = 'lighter';
      for (const [r, a, c] of [[7, 0.10 + 0.22 * night, '255,130,50'], [2.4, 0.6, '255,150,60'], [1.1, 0.95, '255,232,180']]) { const R = r * k * fl, g = ctx.createRadialGradient(x, y, 0, x, y, R); g.addColorStop(0, `rgba(${c},${a})`); g.addColorStop(1, `rgba(${c},0)`); ctx.fillStyle = g; ctx.save(); ctx.translate(x, y); ctx.scale(0.75, 1.35); ctx.translate(-x, -y); ctx.fillRect(x - R, y - R, 2 * R, 2 * R); ctx.restore(); }
    } else if (type === 'mine' && lv >= 4) { for (let i = 0; i < (lv < 8 ? 2 : 3); i++) K.vapor(ctx, 21.7 + i * 3.4, -(21 + lv * 0.35 - i * 1.4), k, 1.3, i + 11, 1.4, 7); }
    else if (type === 'solar') { K.vapor(ctx, 14.8, -10.4, k, 0.7, 4, 0.8, 4); }
  });
}
const ctxAt = (ctx, x, y) => { ctx.save(); ctx.translate(x, y); return ctx; };
// the service tower: rendered 12 m bays, stacked, with its crane on top. x: its middle, z0..z1: heights
export function tower(ctx, x, z0, z1, k, o) {
  ctx.save(); ctx.translate(x * k, 0);
  for (let z = z0; z < z1 - 0.5; z += 12) { const p = Math.min(1, (z1 - z) / 12); ctx.save(); ctx.translate(0, -z * k); if (p < 1) { ctx.beginPath(); ctx.rect(-9 * k, -12 * p * k, 18 * k, 13 * k); ctx.clip(); } SP.draw(ctx, 'p_tower', k, o); ctx.restore(); }
  ctx.translate(0, -z1 * k); SP.draw(ctx, 'p_towertop', k, o); ctx.restore();
}
export const siteLight = lightOf;

// ---------------------------------------------------------------- station modules and the joints between them
// the station's layout keeps its own module sizes (a little larger than the design modules); scale to fit
export const lights = K.lights;          // (lit windows collected while drawing: see kit windows)
const GAME_L = { core: 11.5, lab: 8.5, hab: 7, depot: 7.5, bio: 8, air: 5, obs: 7.5 };
export function stationModule(ctx, m, k, t, sel, seed, night) {
  if (SP.has('s_' + m)) { SP.draw(ctx, 's_' + m, k, { night }); if (sel) { const L = GAME_L[m] || 8.5, D = { core: 5.75, hab: 6.2, bio: 4.4 }[m] || 4.2; ctx.save(); ctx.strokeStyle = '#f06a2c'; ctx.lineWidth = 1.5; ctx.strokeRect(-L / 2 * k - 3, -D / 2 * k - 3, L * k + 6, D * k + 6); ctx.restore(); } return true; }
  const s = (GAME_L[m] || 8.5) / (MOD2[m] || MOD2.lab).L;
  return run('m:' + m, ctx, t, night, 1, () => {
    drawModule2(ctx, m, k * s, t, seed);
    if (sel) { const d = MOD2[m] || MOD2.lab; ctx.strokeStyle = '#f06a2c'; ctx.lineWidth = 1.5; ctx.strokeRect(-d.L / 2 * k * s - 3, -d.D / 2 * k * s - 3, d.L * k * s + 6, d.D * k * s + 6); }
  });
}
export function berthAt(ctx, x, y, axis, gap, D, k, t, seed, night) {
  if (SP.has('s_berth')) { const g2 = gap * k * 1.15, d2 = D * k * 0.8; ctx.save(); ctx.translate(x * k, y * k); if (axis === 'v') ctx.rotate(Math.PI / 2); SP.fit(ctx, 's_berth', -g2 / 2, -d2 / 2, g2, d2, { night }); ctx.restore(); return true; }
  return run('berth', ctx, t, night, 1, () => berth(ctx, x, y, axis, gap, D, k, t, seed));
}

// ---------------------------------------------------------------- satellites (f = how far the wings have unfolded)
export function satellite(ctx, id, k, t, f, night) {
  const key = 'sat_' + id;
  if (SP.has(key)) {
    const u = Math.max(0, Math.min(1, f)); if (u >= 0.999) return SP.draw(ctx, key, k, { night });
    // the wings slide out from the body as they unfold
    const A = SP.rect(key), bx = id === 'sat1' ? [-99, 1.5] : [-1.45, 1.45], y0 = -A[3] * k, h = (A[3] - A[1]) * k;
    const part = (a, b, fx) => { ctx.save(); fx && fx(); ctx.beginPath(); ctx.rect(a * k, y0, (b - a) * k, h); ctx.clip(); SP.draw(ctx, key, k, { night }); ctx.restore(); };
    part(Math.max(A[0], bx[0]), bx[1]);
    const s2 = Math.max(0.03, u); part(bx[1], A[2], () => { ctx.translate(bx[1] * k, 0); ctx.scale(s2, 1); ctx.translate(-bx[1] * k, 0); });
    if (bx[0] > -90) part(A[0], bx[0], () => { ctx.translate(bx[0] * k, 0); ctx.scale(s2, 1); ctx.translate(-bx[0] * k, 0); });
    return true;
  }
  return run('s:' + id, ctx, t, night, 1, () => drawSat2(ctx, id, k, t, Math.max(0, Math.min(1, f))));
}

// ---------------------------------------------------------------- the Ark
export function ark(ctx, k, st) {
  const t = st.t || 0;
  return run('ark', ctx, t, 0, 1, () => drawArk3(ctx, k, { order: st.order, built: st.built || 0, cur: st.cur ?? -1, prog: st.prog ?? 0, t, ghosts: st.mode === 'blueprint', engine: st.engine, rad: st.rad, stock: st.stock, haul: st.haul }));
}

// ---------------------------------------------------------------- colonies: modules, and each world's own sky and weather
export function colonyModule(ctx, m, w, k, t, world, i, night) {
  let ok = false;
  const done = run('c:' + m, ctx, t, night, 1, () => { ok = colonyModule10(ctx, m, w, k, t, world, i); });
  return done && ok;
}
// a colony building that has grown to a level (one per kind of module: each one sent upgrades it, 1..5)
const WORLD_TINT = { rubra: ['176,96,56', 0.16], ignis: ['120,60,34', 0.14], selene: ['0,0,0', 0] };
export function colonyLevel(ctx, m, lvl, k, t, world, night) {
  if (SP.has('c_' + m + lvl)) { const w = WORLD_TINT[world] || WORLD_TINT.selene; SP.draw(ctx, 'c_' + m + lvl, k, { night, tint: w[0], ta: w[1] });
    if (m === 'mine' && lvl >= 4) run('v', ctx, t, night, 1, () => { const S = (lvl === 4 ? 21.5 : 25) - 4.6; for (let i = 0; i < lvl - 3; i++) K.vapor(ctx, S - 1.9 + i * 3.2, -(14.9 - i * 2), k, 1.1, i + 2, 1, 6); });
    return true; }
  let ok = false;
  const done = run('cl:' + m, ctx, t, night, 1, () => { ok = drawLevel(ctx, m, lvl, k, t, world) > 0; });
  return done && ok;
}
const H = (n) => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
// sky things behind the colony (drawn after the sky gradient, before the horizon): Terra low over Selene, the far
// vent and its umbrella plume on Ignis, dust devils (and storms) on Rubra. Units: metres, ground at y = 0, k px/m.
export function colonyBack(ctx, L, k, t, world, night) {
  return run('cb:' + world, ctx, t, night, 1, () => {
    const x0 = L.left - 120, x1 = L.right + 160;
    if (world === 'selene') {
      // (Terra in the sky is drawn by the renderer now, from the planet's own textures: see skyGlobe)
    } else if (world === 'ignis') {
      // a far volcano past the colony: a broad dark cone, its crater glowing, lava threads down its flank, and an ash
      // column rising and spreading downwind into a flat-topped cloud. Soft puffs, each faded at its edge (the old
      // plume was a hoop of hard-edged ellipses and read as a glitch in the sky)
      const vx = L.left - 50, sh = 16, cw = 5;
      { const g = ctx.createLinearGradient(0, -sh * k, 0, 0); g.addColorStop(0, 'rgba(46,40,38,0.92)'); g.addColorStop(1, 'rgba(30,26,25,0.92)');
        ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo((vx - 58) * k, 0);
        ctx.quadraticCurveTo((vx - 18) * k, -3 * k, (vx - cw) * k, -sh * k); ctx.lineTo((vx + cw) * k, -sh * k);
        ctx.quadraticCurveTo((vx + 20) * k, -3 * k, (vx + 62) * k, 0); ctx.closePath(); ctx.fill(); }
      // the crater's glow, flickering slowly, and lava threads down the flank
      { const fl = 0.8 + 0.2 * Math.sin(t * 1.3) * Math.sin(t * 0.37 + 1), gr = 7 * k;
        const gl = ctx.createRadialGradient(vx * k, -sh * k, 0, vx * k, -sh * k, gr); gl.addColorStop(0, `rgba(255,150,70,${0.6 * fl})`); gl.addColorStop(0.35, `rgba(255,110,40,${0.28 * fl})`); gl.addColorStop(1, 'rgba(255,90,30,0)');
        ctx.fillStyle = gl; ctx.beginPath(); ctx.arc(vx * k, -sh * k, gr, 0, Math.PI * 2); ctx.fill();
        ctx.strokeStyle = `rgba(255,120,50,${0.55 * fl})`; ctx.lineWidth = Math.max(0.6, 0.12 * k); ctx.beginPath();
        for (const [d0, d1, len] of [[-2, -9, 10], [1.5, 7, 8]]) { ctx.moveTo((vx + d0) * k, -sh * k); ctx.quadraticCurveTo((vx + (d0 + d1) / 2) * k, -(sh - len * 0.5) * k, (vx + d1) * k, -(sh - len) * k); }
        ctx.stroke(); }
      // the ash column: puffs leave the crater, rise and drift downwind, then spread out flat at the top
      const N = 22, rise = 44;
      for (let i = 0; i < N; i++) {
        const f = ((t * 0.018 + i / N) % 1 + 1) % 1, up = Math.min(1, f / 0.7), spread = Math.max(0, (f - 0.6) / 0.4);
        const y = -sh - rise * (1 - Math.pow(1 - up, 1.6)), x = vx + f * 14 + spread * (H(i * 5) - 0.3) * 40, r = (2.5 + f * 9 + spread * 6) * k;
        const a = 0.22 * Math.min(1, f / 0.08) * (1 - Math.pow(f, 3)), lit = Math.max(0, 1 - f * 3.5);
        const c = [Math.round(70 + 120 * lit), Math.round(62 + 40 * lit), Math.round(58 + 10 * lit)];
        const pg = ctx.createRadialGradient(x * k, y * k, 0, x * k, y * k, r); pg.addColorStop(0, `rgba(${c},${a})`); pg.addColorStop(0.6, `rgba(${c},${a * 0.55})`); pg.addColorStop(1, `rgba(${c},0)`);
        ctx.fillStyle = pg; ctx.beginPath(); ctx.arc(x * k, y * k, r, 0, Math.PI * 2); ctx.fill();
      }
    } else if (world === 'rubra') {
      for (let i = 0; i < 2; i++) { const span = x1 - x0, dx = x0 + (((t * (1.2 + i * 0.5) + i * 90) % span) + span) % span, hgt = 18 + i * 8;
        for (let j = 0; j < 12; j++) { const f = j / 12, w2 = 0.8 + f * 2.8, wob = Math.sin(t * 3 + f * 6 + i) * 0.8 * f;
          ctx.fillStyle = `rgba(200,140,100,${0.1 * (1 - f * 0.6)})`; ctx.beginPath(); ctx.ellipse((dx + wob) * k, -f * hgt * k, w2 * k, 1 * k, 0, 0, Math.PI * 2); ctx.fill(); } }
    }
  });
}
// weather in front of the colony: Rubra's dust storms (the sun dims, dust streams past), ash falling on Ignis, and on
// Selene at night the blue light of Terra on everything. Storms come and go on a slow cycle of their own.
export function rubraStorm(t) { const P = 420, kk = Math.floor(t / P), ph = (t % P) / P; if (H(kk * 3 + 1) > 0.4) return 0; return Math.max(0, Math.sin(ph * Math.PI) * 1.4 - 0.2); }
export function colonyFront(ctx, L, k, t, world, night) {
  return run('cf:' + world, ctx, t, night, 1, () => {
    const x0 = L.left - 120, x1 = L.right + 160;
    if (world === 'rubra') {
      const st = Math.min(1, rubraStorm(t)); if (st <= 0.01) return;
      // the dust in the air: across the whole view and thinning upward (it was a box with ends and a hard top, which
      // showed as a pale rectangle over the colony when zoomed out)
      { const dg = ctx.createLinearGradient(0, 2 * k, 0, -160 * k);
        dg.addColorStop(0, `rgba(150,92,60,${0.35 * st})`); dg.addColorStop(0.6, `rgba(150,92,60,${0.3 * st})`); dg.addColorStop(1, 'rgba(150,92,60,0)');
        ctx.fillStyle = dg; { const a = Math.min(x0 * k, -6000), b = Math.max(x1 * k, 6000); ctx.fillRect(a, -160 * k, b - a, 162 * k); } }
      ctx.strokeStyle = `rgba(210,150,105,${0.35 * st})`; ctx.lineWidth = Math.max(1, 0.12 * k);
      ctx.beginPath(); for (let i = 0; i < 70; i++) { const y = -H(i) * 40, sp = 30 + H(i + 9) * 30, x = x0 + (((t * sp + H(i * 3) * 999) % (x1 - x0)) + (x1 - x0)) % (x1 - x0); ctx.moveTo(x * k, y * k); ctx.lineTo((x + 4 + H(i) * 6) * k, (y + 0.3) * k); } ctx.stroke();
    } else if (world === 'ignis') {
      ctx.fillStyle = 'rgba(60,56,54,0.8)';
      for (let i = 0; i < 90; i++) { const sp = 1.5 + H(i) * 1.5, y = -60 + ((t * sp + H(i * 7) * 60) % 62), x = x0 + H(i * 3) * (x1 - x0) + Math.sin(t * 0.7 + i) * 1.5 + (y + 60) * 0.25;
        ctx.fillRect(x * k, y * k, Math.max(1, 0.18 * k), Math.max(1, 0.18 * k)); }
      if (SP.has('w_ignis_ground')) return;
      ctx.strokeStyle = 'rgba(255,130,50,0.7)'; ctx.lineWidth = Math.max(1, 0.12 * k); ctx.beginPath();          // glowing fissures in the ground
      for (let i = 0; i < 8; i++) { let x = x0 + H(i * 13) * (x1 - x0), y = 0.8 + H(i * 3) * 3; ctx.moveTo(x * k, y * k); for (let j = 0; j < 5; j++) { x += 1 + H(i * 7 + j) * 3; y += (H(i + j * 5) - 0.5) * 0.8; ctx.lineTo(x * k, Math.max(0.4, y) * k); } }
      ctx.stroke();
    } else if (world === 'selene' && night > 0.3) {
      // earthshine: a soft blue glow low over the ground, fading up into the black sky (no hard edge)
      const eg = ctx.createLinearGradient(0, 4 * k, 0, -60 * k);
      eg.addColorStop(0, `rgba(110,150,220,${0.1 * night})`); eg.addColorStop(0.35, `rgba(110,150,220,${0.05 * night})`); eg.addColorStop(1, 'rgba(110,150,220,0)');
      ctx.fillStyle = eg; { const a = Math.min((x0 - 600) * k, -6000), b = Math.max((x1 + 600) * k, 6000); ctx.fillRect(a, -60 * k, b - a, 64 * k); }      // (past the screen's edges at any zoom)
    }
  });
}

// ---------------------------------------------------------------- the orbital colonies: Jovus refinery, Aurelia skyhook
// each returns the module tap targets in the base's own drawing frame (metres along x, y down), indexed like the
// game's module list, so selecting a module works exactly as before
// tap targets, by module index: every module of a kind points at its section (so tapping it selects the first of them)
function jovusPts(mods, pop) {
  const L = jovusLayout3(mods, pop), out = [];
  for (const p of L.mods) for (const j of p.idxs) out[j] = { x: p.x, y: p.m === 'hab' && p.lvl >= 3 ? 2 : 0, r: p.m === 'hub' ? 4 : Math.max(3.4, p.w * 0.42) };
  return out;
}
export const SKY_TIP = 60;
function skyPts(mods, pop) {
  const L = skyLayout(mods, pop), out = [];
  for (const p of L.mods) for (const j of p.idxs) out[j] = { x: p.x, y: 0, r: p.m === 'hub' ? 3.5 : Math.max(3, p.w * 0.42) };
  const sx = scoopXs(L.scoop); for (const j of L.scoopIdxs) out[j] = { x: (sx[0] + sx[sx.length - 1]) / 2, y: SKY_TIP, r: 6 + (sx[sx.length - 1] - sx[0]) / 2 };
  mods.forEach((m, j) => { if (!out[j]) out[j] = { x: 0, y: 0, r: 3 }; });
  return out;
}
export function orbitalBase(ctx, body, mods, k, t, selIdx, hits, sx, sy, ang, night, noDeck = false, pop = 0) {
  const sky = body === 'aurelia';
  const ok = run('ob:' + (sky ? 'sky' : 'jov'), ctx, t, night, 1, () => {
    if (sky) drawSkyhook3(ctx, mods, k, t, { tether: SKY_TIP, deck: !noDeck, pop }); else drawJovus3(ctx, mods, k, t, pop);
  });
  if (!ok) return false;
  const pts = sky ? skyPts(mods, pop) : jovusPts(mods, pop);
  pts.forEach((p, i) => {
    if (!p) return;
    if (i === selIdx) { ctx.strokeStyle = '#f06a2c'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(p.x * k, p.y * k, p.r * k + 3, 0, Math.PI * 2); ctx.stroke(); }
    if (hits) { const c = Math.cos(ang), sn = Math.sin(ang), lx = p.x * k, ly = p.y * k; hits.push({ type: 'module', id: hits.baseId, idx: i, sx: sx + lx * c - ly * sn, sy: sy + lx * sn + ly * c, r: Math.max(12, p.r * k) }); }
  });
  return true;
}

// ---------------------------------------------------------------- rockets: the program's markings on every stage
// (the vertical GRIM FRONTIER on the booster with the chevron below it, a small mark on upper stages), and the LOX
// boil-off venting from the booster while it stands fuelled on the pad
export function rocketSkin(ctx, s) {
  const { kind, wk, bottom, h, k } = s; if (wk < 5 || h < 12) return;
  ctx.save();
  const ink = s.livery === 'carbon' ? 'rgba(236,231,220,0.8)' : 'rgba(46,48,54,0.82)';
  if (kind === 'booster') {
    const fs = Math.min(wk * 0.36, h * 0.05); if (fs >= 4) {
      ctx.translate(-wk * 0.12, bottom - h * 0.42); ctx.rotate(-Math.PI / 2);
      ctx.font = `600 ${fs}px 'GF Display', 'Barlow Condensed', sans-serif`; if ('letterSpacing' in ctx) ctx.letterSpacing = `${fs * 0.12}px`;
      ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = ink; ctx.fillText('TERMINUS', 0, 0);
    }
    ctx.restore(); ctx.save();
    const my = bottom - h * 0.1, mw = wk * 0.22; ctx.fillStyle = '#f06a2c';
    ctx.beginPath(); ctx.moveTo(-mw, my); ctx.lineTo(0, my - mw * 0.85); ctx.lineTo(mw, my); ctx.lineTo(mw * 0.62, my); ctx.lineTo(0, my - mw * 0.48); ctx.lineTo(-mw * 0.62, my); ctx.closePath(); ctx.fill();
  } else {
    const my = bottom - h * 0.35, mw = wk * 0.15; ctx.fillStyle = '#f06a2c';
    ctx.beginPath(); ctx.moveTo(-mw, my); ctx.lineTo(0, my - mw * 0.85); ctx.lineTo(mw, my); ctx.lineTo(mw * 0.62, my); ctx.lineTo(0, my - mw * 0.48); ctx.lineTo(-mw * 0.62, my); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}
// payloads riding in the stack (shown when the fairing is off): the new stowed payloads, scaled into the game's part size
const DESIGN_H = { sat1: 3.4, sat2: 7.6, comm1: 4.6, stcore: 6.5, mlab: 6.1, mhab: 5.7, mdepot: 5.5, mbio: 5.9, mair: 3.9, mobs: 5.5, arkpod: 4.7, mdock: 6.0, freighter: 3.9, marray: 4.3, mring: 5.6 };
export function payload(ctx, id, hGame, k, t) {
  const st = { sat1: 'pl_sat', comm1: 'pl_sat', sat2: 'pl_tel', marray: 'pl_tel', arkpod: 'pl_pod', mring: 'pl_pod', msilo: 'pl_pod', mhe3t: 'pl_pod', mvault: 'pl_pod', mdock: 'pl_pod' }[id], md = { stcore: 'core', mlab: 'lab', mhab: 'hab', mdepot: 'depot', mbio: 'bio', mair: 'air', mobs: 'obs' }[id];
  if (md && SP.has('s_' + md)) { const s = hGame / (GAME_L[md] || 8); ctx.save(); ctx.translate(0, -hGame / 2 * k); ctx.rotate(-Math.PI / 2); SP.draw(ctx, 's_' + md, k * s); ctx.restore(); return true; }
  if (id !== 'freighter' && id !== 'probe') { const q = st || (/^l|outpost/.test(id) ? 'pl_land' : null); if (q && SP.has(q)) { const A = SP.rect(q); return SP.draw(ctx, q, k * hGame / A[3]); } }
  const dh = DESIGN_H[id] || 4.6, s = hGame / dh;
  return run('p:' + id, ctx, t, 0, 1, () => drawPayload2(ctx, id, k * s, t));
}

// a radiator panel in the current art (panelled, a coolant pulse along it, a root bar), going dark in a planet's shadow
export function radiator(ctx, x, y, w, h, k, o, t, night) { if (SP.has('s_rad')) { const up = (o && o.root) !== 'top'; return SP.fit(ctx, 's_rad', x * k, up ? y * k : (y + h) * k - h * k, w * k, up ? h * k : -h * k, { night }); } return run('radiator', ctx, t, night, 1, () => K.radiator(ctx, x, y, w, h, k, o)); }

// ---------------------------------------------------------------- station storage modules (big; along x, centred)
// Metal Silo, He-3 Tank and Exotics Vault: see drawStore2 in dev/designs/craft.js
export function storeModule(ctx, m, k, t, sel, seed, night, d) {
  return run('s:' + m, ctx, t, night, 1, () => {
    if (!SP.draw(ctx, 's_' + m, k, { night })) drawStore2(ctx, m, d.L, d.D, k, t, seed);
    if (sel) { ctx.strokeStyle = '#f06a2c'; ctx.lineWidth = 1.5; ctx.strokeRect(-d.L / 2 * k - 3, -d.D / 2 * k - 3, d.L * k + 6, d.D * k + 6); }
  });
}
