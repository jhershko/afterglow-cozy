/* Afterglow: walk the whole valley alone, by day and night.
   This file loads everything, then repeats one short loop about 60 times a second: read the keys, move, let time pass, draw. */
(async function () {
'use strict';
const $ = s => document.querySelector(s), clamp = (v, a, b) => v < a ? a : v > b ? b : v;
const json = async f => { const r = await fetch(`${f}?v=${AfterglowVersion.code}`); if (!r.ok) throw Error(f); return r.json(); };
const picture = async f => { const i = new Image(); i.src = `${f}?v=${AfterglowVersion.art}`; await i.decode(); return i; };
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

/* ---------- 1. Loading ---------- */
const [settings, info, valley, scenery, ground, rigData, timeData, glowData, lampData, flyData] = await Promise.all(['game/settings.json', 'game/things.json', 'map/valley.json', 'map/scenery.json', 'game-parts/ground.json', 'game/faerie-rig.json', 'game/time.json', 'game/glow.json', 'art/village/lamp/lamp.json', 'game/fireflies.json'].map(json));
const land = AfterglowLand.make(valley), T = land.tile, pictures = {};
const view = new GroundView({valley, ground, settings: settings.ground, width: land.width, height: land.height});
const me = {x: valley.start[0] * T, y: valley.start[1] * T, alpha: 1}; view.start(me.x, me.y);
const jobs = [], get = (name, file) => jobs.push(picture(file).then(i => pictures[name] = i));
for (const folder in info.folders) for (const name of info.folders[folder]) {
  const t = info.things[name] || {};
  if (t.frames) for (let i = 1; i <= t.frames; i++) { const n = `${name}-${String(i).padStart(2, '0')}`; get(n, `art/${folder}/${n}.png`); }
  else get(name, `art/${folder}/${name}.png`);
  if (t.front) { get(t.front, `art/${folder}/${t.front}.png`); if (glowData.glowing.includes(t.front)) get(t.front + '-glow', `art/${folder}/${t.front}-glow.png`); }
  if (glowData.glowing.includes(name)) get(name + '-glow', `art/${folder}/${name}-glow.png`);
  if (t.opens) for (let i = 1; i <= t.opens; i++) { const n = name.slice(0, -2) + String(i).padStart(2, '0'); if (i > 1) get(n, `art/${folder}/${n}.png`); get(n + '-glow', `art/${folder}/${n}-glow.png`); }
}
const looks = {her: {}, him: {}};
for (const [who, n] of [['her', 1], ['him', 2]]) for (const v of ['front', 'side', 'back']) {
  const V = v[0].toUpperCase() + v.slice(1), d = `art/faerie-${n}/`;
  for (const [key, f] of [[v, v], ['walk' + V, 'walk/' + v], ['wings' + V, 'wings/' + v], ['trail' + V, 'wings/trail-' + v]]) jobs.push(picture(d + f + '.png').then(i => looks[who][key] = i));
}
await Promise.all(jobs);
const world = new AfterglowWorld({land, info, scenery, pictures, feet: settings.feet});
const rig = FaerieRig.load({data: rigData, images: looks}), actors = {her: rig.actor('her'), him: rig.actor('him')};
const day = new AfterglowClock(timeData), light = new AfterglowLight(timeData.light), glow = new AfterglowGlow({world, pictures, settings: glowData, lamp: lampData}), flies = new AfterglowFireflies({world, land, valley, glow, settings: flyData});      // day is the time of day; clock, further down, only runs the animations
let who = settings.startAs;

/* ---------- 2. Keys ---------- */
const KEYS = {ArrowUp: 'up', KeyW: 'up', ArrowDown: 'down', KeyS: 'down', ArrowLeft: 'left', KeyA: 'left', ArrowRight: 'right', KeyD: 'right'}, held = new Map();
addEventListener('keydown', e => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  const k = KEYS[e.code]; if (e.target.type === 'range' && e.code.startsWith('Arrow')) return;
  if (k) { e.preventDefault(); if (!e.repeat) held.set(e.code, k); }
  else if (e.code === 'Space' && e.target.tagName !== 'BUTTON') { e.preventDefault(); if (!e.repeat) swap(); }
});
addEventListener('keyup', e => held.delete(e.code)); addEventListener('blur', () => held.clear());
function swap() { const f = actors[who].facing; who = who === 'her' ? 'him' : 'her'; actors[who].facing = f; }

/* ---------- 3. Moving ---------- */
let trip = null;                                                    // set while passing through an entrance
function move(dt) {
  const a = actors[who];
  if (trip) return travel(dt, a);
  const on = new Set(held.values()), dx = on.has('right') - on.has('left'), dy = on.has('down') - on.has('up'), k = (dx && dy ? Math.SQRT1_2 : 1) * settings.walkingSpeed;
  let vx = dx * k, vy = dy * k;
  if (vx || vy) {
    // Short steps, so a high speed can't jump over a thin wall.
    const n = Math.ceil(Math.hypot(vx, vy) * dt / 3) || 1; let walked = 0;
    for (let i = 0; i < n; i++) walked += world.walk(me, vx * dt / n, vy * dt / n);
    const door = world.doorway(me.x, me.y, vx, vy);
    if (door) { trip = {door, time: 0, stage: 'in'}; return; }
    if (walked < n * .2) { a.turn(vx, vy, dt); vx = vy = 0; } else { vx *= walked / n; vy *= walked / n; }
  }
  a.update(dt, vx, vy);
}
/* Walk in and fade away, wait a moment, then come back out facing the valley. The places inside don't exist yet. */
function travel(dt, a) {
  const E = info.entering, [ix, iy] = trip.door.info.enter.walkIn, s = Math.min(settings.walkingSpeed, 110) * .6; trip.time += dt;
  if (trip.stage === 'in') {
    me.x += ix * s * dt; me.y += iy * s * dt; a.update(dt, ix * s, iy * s); me.alpha = clamp(1 - trip.time / E.fadeOutSeconds, 0, 1);
    if (!me.alpha) { trip.stage = 'away'; trip.time = 0; }
  } else if (trip.stage === 'away') {
    a.update(dt, 0, 0); if (trip.time >= E.awaySeconds) { trip.stage = 'out'; trip.time = 0; trip.left = trip.door.info.enter.walkOut || E.walkOut; }
  } else {
    const step = Math.min(trip.left, s * dt); trip.left -= step; me.x -= ix * step; me.y -= iy * step; a.update(dt, -ix * s, -iy * s); me.alpha = clamp(trip.time / E.fadeInSeconds, 0, 1);
    if (trip.left <= 0 && me.alpha === 1 && !world.blocked(me.x, me.y)) { trip = null; held.clear(); }          // a key still held from walking in must be pressed again
    else if (trip.left <= 0) trip.left = me.alpha < 1 ? 0 : 4;
  }
}

/* ---------- 4. The camera ---------- */
const screen = $('#view'), out = screen.getContext('2d', {alpha: false}), frame = canvas(960, 540), pen = frame.getContext('2d', {alpha: false}), big = canvas(1, 1), bigPen = big.getContext('2d', {alpha: false});
const cam = {x: 0, y: 0, ox: 0, oy: 0}; let last = {x: me.x, y: me.y};
function fit() {
  // Zoom says how many game pixels fit across a 16 by 9 screen. Other window shapes show a bit less one way.
  const d = devicePixelRatio || 1, w = Math.round(innerWidth * d), h = Math.round(innerHeight * d), s = Math.max(w / settings.zoom, h / (settings.zoom * 9 / 16)), vw = Math.ceil(w / s), vh = Math.ceil(h / s);
  if (screen.width !== w || screen.height !== h) { screen.width = w; screen.height = h; }
  if (frame.width !== vw || frame.height !== vh) { frame.width = vw; frame.height = vh; }
  const k = Math.ceil(s - .01); if (big.width !== vw * k || big.height !== vh * k) { big.width = vw * k; big.height = vh * k; }
  return {w, h, s, k, vw, vh};
}
function follow(dt, F) {
  // The camera trails a little behind. It moves in whole pixels together with the faerie, so neither one shivers.
  const e = Math.exp(-dt / settings.cameraEaseSeconds), jump = Math.hypot(me.x - last.x, me.y - last.y) > 200;
  cam.ox = jump ? 0 : (cam.ox + last.x - me.x) * e; cam.oy = jump ? 0 : (cam.oy + last.y - me.y) * e; last = {x: me.x, y: me.y};
  cam.x = clamp(Math.round(me.x) + Math.round(cam.ox) - (F.vw >> 1), 0, Math.max(0, land.width - F.vw));
  cam.y = clamp(Math.round(me.y) + Math.round(cam.oy) - settings.cameraLooksAbove - (F.vh >> 1), 0, Math.max(0, land.height - F.vh));
}

/* ---------- 5. Drawing ---------- */
const shadows = new Map();
function shadow(half) {
  if (!shadows.has(half)) { const h = Math.max(3, Math.round(half * .24)), c = canvas(half * 2, h * 2), g = c.getContext('2d'); g.fillStyle = info.shadowColor; for (let y = 0; y < h * 2; y++) { const w = Math.round(half * Math.sqrt(1 - ((y + .5 - h) / h) ** 2)); if (half < 140) { g.fillRect(half - w, y, w * 2, 1); continue; }
      // A huge crown: the edge is made of round leaf shapes, and spots of sunlight fall through, more of them toward the outside.
      for (let x = 0; x < half * 2; x++) { const u = (x - half) / half, v = (y + .5 - h) / h, a = Math.atan2(v, u), r = Math.hypot(u, v) + .035 * Math.sin(a * 23) + .03 * Math.sin(a * 11 + 1), i = Math.floor(x / 15), j = Math.floor(y / 8), q = n => { const k = Math.sin(i * 127.1 + j * 311.7 + n * 74.7) * 43758.5; return k - Math.floor(k); }, size = (q(1) < r * .9 - .1 ? 1 : 0) * (2.5 + q(2) * 4), sun = Math.hypot(x - i * 15 - 5 - q(3) * 5, (y - j * 8 - 3 - q(4) * 2) * 1.9) < size; if (r < .97 && !sun) g.fillRect(x, y, 1, 1); } }
    shadows.set(half, c); }
  return shadows.get(half);
}
function drawShadow(half, x, y) { const c = shadow(half); pen.globalAlpha = info.shadowStrength; pen.drawImage(c, Math.round(x - cam.x) - half, Math.round(y - cam.y) - 3 - (c.height >> 1)); pen.globalAlpha = 1; }
const veil = canvas(160, 140), veilPen = veil.getContext('2d');
function drawFaerie() {
  const a = actors[who], x = Math.round(me.x) - cam.x, y = Math.round(me.y) - cam.y; if (!me.alpha) return;
  pen.globalAlpha = me.alpha * info.shadowStrength; const s = shadow(15); pen.drawImage(s, x - 15, y - (s.height >> 1)); pen.globalAlpha = 1;
  if (me.alpha === 1) return a.draw(pen, null, x, y);
  veilPen.clearRect(0, 0, 160, 140); a.draw(veilPen, null, 80, 110); pen.globalAlpha = me.alpha; pen.drawImage(veil, x - 80, y - 110); pen.globalAlpha = 1;
}
function drawMist(time) {
  for (const m of info.mist) {
    const t = world.named[m.over], im = pictures['mist-wisp']; if (!t) continue;
    // Fog banks: rows of big puffs side by side, drifting slowly. Each row goes its own way, and they thin out toward both ends.
    for (const [r, b] of (m.banks || []).entries()) {
      const gone = time * b.speed / b.space, first = Math.floor(gone), half = b.width / 2;
      for (let i = -Math.ceil(half / b.space) - 1; i <= half / b.space + 1; i++) {
        const k = i - first, x = i * b.space + (gone - first) * b.space, pic = pictures['fog-' + (1 + (((k * 7 + r * 3) % 4) + 4) % 4)], a = b.strength * Math.min(1, Math.max(0, (half - Math.abs(x)) / 160)); if (a <= 0) continue;
        pen.globalAlpha = a; pen.drawImage(pic, Math.round(t.left + m.center[0] + x - pic.width / 2) - cam.x, Math.round(t.top + b.y + Math.sin(k * 2.1 + r) * 7 + Math.sin(time * .35 + k) * 2 - pic.height / 2) - cam.y);
      }
    }
    for (let i = 0; i < m.wisps; i++) {
      const p = (time / m.secondsAcross + i / m.wisps) % 1, x = t.left + m.center[0] + (p - .5) * m.spread[0] * 1.5, y = t.top + m.center[1] + Math.sin(i * 2.4) * m.spread[1] / 2 + Math.sin(time * .5 + i) * 3;
      pen.globalAlpha = m.strength * Math.sin(Math.PI * p); pen.drawImage(im, Math.round(x - im.width / 2) - cam.x, Math.round(y - im.height / 2) - cam.y);
    }
  }
  pen.globalAlpha = 1;
}
function draw(F, time) {
  view.draw(pen, cam.x, cam.y, F.vw, F.vh, time);
  const n = day.night; glow.openLamps(day);
  const list = world.onScreen(cam.x, cam.y, F.vw, F.vh), at = world.place(list, me.x, me.y);
  for (const t of list) if (t.info.shadow) drawShadow(t.info.shadow, t.x, t.y);
  for (let i = 0; i <= list.length; i++) { if (i === at) drawFaerie(); if (i < list.length) { const t = list[i]; pen.drawImage(world.pictureOf(t, time), t.left - cam.x, t.top - cam.y); } }
  drawMist(time);
  const faerie = {actor: actors[who], x: Math.round(me.x), y: Math.round(me.y), alpha: me.alpha, at};
  flies.update(cam.x, cam.y, F.vw, F.vh, n, time, list, [faerie]);
  light.draw(pen, cam.x, cam.y, F.vw, F.vh, n, day.deep, (g, x, y, w, h) => { glow.light(g, x, y, w, h, n, time, [faerie]); flies.light(g, x, y); });
  glow.draw(pen, cam.x, cam.y, F.vw, F.vh, n, time, list, [faerie]);
  flies.draw(pen, cam.x, cam.y, time);
  // Put it on the real screen: first grow by a whole number so pixels stay square, then shrink softly to fit exactly.
  bigPen.imageSmoothingEnabled = false; bigPen.drawImage(frame, 0, 0, big.width, big.height);
  out.imageSmoothingEnabled = big.width !== F.w; out.imageSmoothingQuality = 'high'; out.drawImage(big, 0, 0, F.vw * F.s, F.vh * F.s);
}

/* ---------- 6. The loop ---------- */
const times = []; let before = performance.now(), clock = 0;
function tick(now) {
  const gap = now - before, dt = clamp(gap / 1000, 0, .05); before = now; clock += dt; times.push(gap); if (times.length > 120) times.shift();
  const F = fit(); day.run(dt); move(dt); world.updateSeeThrough(dt, me.x, me.y); follow(dt, F); view.look(me.x, me.y); draw(F, clock);
  requestAnimationFrame(tick);
}
const report = () => `${Math.round(1000 / (times.reduce((a, b) => a + b, 0) / times.length || 16))} pictures a second`;
/* Jumps straight to a spot, for the debug menu. If something solid is there, it picks the nearest open ground. */
function teleport(tx, ty) {
  let x = tx * T, y = ty * T;
  search: for (let r = 0; r < 200; r += 6) for (let a = 0; a < 16; a++) { const X = tx * T + Math.cos(a * Math.PI / 8) * r, Y = ty * T + Math.sin(a * Math.PI / 8) * r; if (!world.blocked(X, Y)) { x = X; y = Y; break search; } }
  trip = null; held.clear(); Object.assign(me, {x, y, alpha: 1});
}
AfterglowDebug({settings, day, places: valley.teleports, teleport, report, where: () => `tile ${Math.floor(me.x / T)}, ${Math.floor(me.y / T)}`});
window.afterglow = {me, cam, world, land, view, settings, valley, actors, day, light, glow, flies, swap, step(dt) { const F = fit(); clock += dt; day.run(dt); move(dt); world.updateSeeThrough(dt, me.x, me.y); follow(dt, F); }, draw() { draw(fit(), clock); }, get trip() { return trip; }, get who() { return who; }};   // used by my own checks
while (!view.ready(me.x - settings.zoom / 2, me.y - settings.zoom * .32, settings.zoom, settings.zoom * .6)) await new Promise(r => setTimeout(r, 60));
$('#loading').remove(); screen.focus(); before = performance.now(); requestAnimationFrame(tick);
})().catch(e => { console.error(e); document.querySelector('#loading p').textContent = 'The valley could not load. Try refreshing the page.'; });
