/* Everything that glows after dark. Two jobs:
   1. light(): the light that glowing things throw on the ground and on whatever stands near them. It goes into light.js's map.
   2. draw(): the glowing parts themselves, drawn on top of the dark picture, plus a soft halo around them.
   Flowers, cottages and entrances never move, so both jobs are painted once for each 512 by 512 piece of the valley and kept.
   Only the lamps, the faeries' wings and the dots around the trees are worked out again for every picture. */
(function () {
'use strict';
const SIZE = 512, HALO = 8;                                         // HALO: the blur comes from a copy this many times smaller
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16));

class Glow {
  constructor({world, pictures, settings, lamp}) {
    this.world = world; this.pictures = pictures; this.S = settings; this.lamp = lamp; this.pieces = new Map(); this.spots = new Map();
    this.sheet = canvas(1, 1); this.pen = this.sheet.getContext('2d'); this.small = [2, 4, 8].map(() => canvas(1, 1));
    this.body = canvas(160, 140); this.wings = canvas(160, 140);
    this.flowers = new Set(world.info.folders.flowers); this.dotPic = this.dotPicture();
    this.trees = [...world.bins.values()].flat().concat(world.large).filter(t => settings.treeLights.leavesDownTo[t.name]);
    this.lampSpot = this.softSpot(rgb(lamp.lightColor), settings.lamp.reach); this.wingSpot = this.softSpot(rgb(settings.wings.color), settings.wings.reach);
    // The lamps open one after another around the green, like the hands of a clock.
    const L = world.lamps, mx = L.reduce((a, t) => a + t.x, 0) / L.length, my = L.reduce((a, t) => a + t.y, 0) / L.length;
    L.sort((a, b) => Math.atan2(a.y - my, a.x - mx) - Math.atan2(b.y - my, b.x - mx)).forEach((t, i) => t.turn = i);
    const last = this.pictures['lamp-' + lamp.pictures + '-glow']; this.lampAt = this.measure(last)[0] || {x: last.width / 2, y: 20};
  }

  /* ---------- Lamps ---------- */
  /* How far open each lamp is follows only from the time of day, so both players always see the same thing. */
  openLamps(day) {
    const T = day.T, J = this.lamp, half = this.S.lamp.startWhenThisDark;
    const dusk = T.dayMinutes - T.duskMinutes * (1 - half), dawn = day.length - T.dawnMinutes * half, m = day.minute;
    for (const t of this.world.lamps) {
      const wait = t.turn * J.delayBetweenLamps;
      t.open = m < dusk ? 0 : m < dawn ? clamp(((m - dusk) * 60 - wait) / J.openSeconds, 0, 1) : 1 - clamp(((m - dawn) * 60 - wait) / J.closeSeconds, 0, 1);
    }
  }
  lampStrength(t) { const J = this.lamp, from = (J.lightStartsAtPicture - 1) / (J.pictures - 1); return Math.max(0, (t.open - from) / (1 - from)); }

  /* ---------- Finding the light in a glow picture ---------- */
  /* Splits the picture into 64 pixel squares. Each square with glowing pixels becomes one light, in their average color and place. */
  measure(pic) {
    const w = pic.width, h = pic.height, c = canvas(w, h), g = c.getContext('2d'); g.drawImage(pic, 0, 0);
    const d = g.getImageData(0, 0, w, h).data, across = Math.max(1, Math.round(w / 64)), down = Math.max(1, Math.round(h / 64)), cells = new Map();
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4, a = d[i + 3] / 255 * Math.max(d[i], d[i + 1], d[i + 2]) / 255; if (!a) continue;
      const k = Math.floor(y / h * down) * across + Math.floor(x / w * across); if (!cells.has(k)) cells.set(k, [0, 0, 0, 0, 0, 0]);
      const q = cells.get(k); [1, x, y, d[i], d[i + 1], d[i + 2]].forEach((v, n) => q[n] += v * a);
    }
    return [...cells.values()].map(([n, x, y, r, b, l]) => { const c = [r / n, b / n, l / n], top = Math.max(...c); return {size: n, x: x / n, y: y / n, color: c.map(v => v * 255 / top)}; });
  }
  softSpot(c, reach) {
    const s = canvas(reach * 2, reach * 2), g = s.getContext('2d'), q = g.createRadialGradient(reach, reach, 0, reach, reach, reach), k = c.map(Math.round).join();
    for (const [at, a] of [[0, 1], [.2, .78], [.45, .4], [.7, .13], [1, 0]]) q.addColorStop(at, `rgba(${k},${a})`);
    g.fillStyle = q; g.fillRect(0, 0, reach * 2, reach * 2); return s;
  }
  /* The lights one kind of thing gives off, ready to stamp. Worked out once per picture. */
  lightsOf(name) {
    if (!this.spots.has(name)) {
      const L = {...this.S.light, ...(this.flowers.has(name) ? {strength: this.S.flowers.light} : {}), ...this.S.lightOf[name]};
      const all = this.measure(this.pictures[name + '-glow']).map(p => {
        const reach = Math.round(clamp(L.reach * Math.sqrt(p.size / 60) ** .7, L.reach * .8, L.farthest));
        return {x: p.x, y: p.y, reach, strength: L.strength * clamp(Math.sqrt(p.size / 60), .25, 1.4), pic: this.softSpot(p.color, reach)};
      });
      for (const [x, y, reach, strength, color] of L.groundPools || []) all.push({x, y, reach, strength, pic: this.softSpot(rgb(color), reach)});      // light falling on the ground in front of it
      if (L.downOnly) this.keepDown(all, this.pictures[name + '-glow']);
      this.spots.set(name, all);
    }
    return this.spots.get(name);
  }

  /* Cuts away the part of each light that would shine up past the picture's topmost glowing edge. */
  keepDown(lights, pic) {
    const w = pic.width, h = pic.height, c = canvas(w, h), g = c.getContext('2d'); g.drawImage(pic, 0, 0); const d = g.getImageData(0, 0, w, h).data, edge = [];
    for (let x = 0; x < w; x++) for (let y = 0; y < h; y++) if (d[(y * w + x) * 4 + 3] > 200) { edge.push([x, y]); break; }
    for (const q of lights) {
      const p = q.pic.getContext('2d'), X = q.x - q.reach, Y = q.y - q.reach; p.globalCompositeOperation = 'destination-out'; p.beginPath(); p.moveTo(-9, -9);
      p.lineTo(-9, edge[0][1] - Y); for (const [x, y] of edge) p.lineTo(x - X, y - Y); p.lineTo(q.reach * 2 + 9, edge[edge.length - 1][1] - Y); p.lineTo(q.reach * 2 + 9, -9); p.fill();
    }
  }

  /* ---------- Blue dots floating around the mature trees ---------- */
  dotPicture() {
    const D = this.S.treeLights, r = D.halo, c = canvas(r * 2, r * 2), g = c.getContext('2d'); g.globalAlpha = D.haloStrength; g.drawImage(this.softSpot(rgb(D.color), r), 0, 0); g.globalAlpha = 1;
    g.fillStyle = D.color; g.fillRect(r - 1, r - 2, 2, 4); g.fillRect(r - 2, r - 1, 4, 2); g.fillStyle = D.middle; g.fillRect(r - 1, r - 1, 2, 2); return c;      // a tiny round dot, palest in the middle
  }
  /* Gives each tree its dots. Every dot rides its own slow ring around the leaves, tilted so we see it a little from above, and bobs as it goes.
     All the dots on one tree go the same way around. The numbers are random, but a tree gets the same ones every time. */
  dotsOn(t) {
    if (t.dots) return t.dots;
    const D = this.S.treeLights, low = D.leavesDownTo[t.name], way = D.rings;
    let s = (Math.round(t.x) * 7919 + Math.round(t.y) * 104729) % 2147483646 + 1; const r = () => (s = s * 16807 % 2147483647) / 2147483647, from = ([a, b]) => a + (b - a) * r(); for (let i = 0; i < 4; i++) r();
    const turn = r() < .5 ? -1 : 1;
    t.dots = Array.from({length: D.dots}, (_, i) => {
      const wide = i < D.dots * way.shareOutside, size = t.w / 2 * from(wide ? way.outside : way.inside);      // the first few ride wide rings, out past the leaves
      return {y: low * (.12 + .8 * (i * .618 % 1)), size, tilt: size * way.tilt, turn: turn * Math.PI * 2 / from(way.secondsAround), start: r() * Math.PI * 2, bob: from(way.bob), bobTurn: Math.PI * 2 / from(way.secondsPerBob), glow: r(), big: from(way.dotSize), seen: 0};
    });
    // Everything near enough to hide one of this tree's dots, and the tree itself.
    const m = way.outside[1] * t.w / 2 - t.w / 2 + 12; t.hiders = this.world.onScreen(t.left - m, t.top - 12, t.w + m * 2, t.h + 24).filter(o => o.w >= 40 && o.y > t.y - 30);
    return t.dots;
  }
  /* Where a dot is at this moment, in the valley. near goes from -1, at the back of its ring, to 1, at the front. */
  dotAt(t, d, time) {
    const a = d.start + time * d.turn, near = Math.sin(a);
    return {x: t.left + t.w / 2 + Math.cos(a) * d.size, y: t.top + d.y + near * d.tilt + Math.sin(time * d.bobTurn + d.glow * 9) * d.bob, near, ground: t.y + near * d.tilt};
  }
  dotGlow(d, time) {
    const D = this.S.treeLights, all = D.secondsBrighter + D.secondsDimmer, p = (time + d.glow * all) % all, up = p < D.secondsBrighter ? p / D.secondsBrighter : 1 - (p - D.secondsBrighter) / D.secondsDimmer;
    return D.dimmest + (D.brightest - D.dimmest) * up * up * (3 - 2 * up);
  }
  dotHidden(t, q, faeries) {
    for (const o of t.hiders) {
      if (o === t ? q.near > 0 : o.y <= q.ground) continue;            // its own tree hides it only on the far side of the ring
      const x = Math.round(q.x - o.left), y = Math.round(q.y - o.top); if (x >= 0 && y >= 0 && x < o.w && y < o.h && this.solidAt(o, x, y)) return true;
    }
    return faeries.some(f => f.y > q.ground && Math.abs(q.x - f.x) < 15 && q.y < f.y && q.y > f.y - 56);
  }
  drawDots(target, x, y, w, h, n, time, faeries) {
    const D = this.S.treeLights, step = time - this.dotTime, jump = !(step >= 0 && step < .5), ease = jump ? 1 : Math.min(1, step * 7), m = 60; this.dotTime = time; this.dotTurn = (this.dotTurn || 0) + 1;
    target.save(); target.globalCompositeOperation = 'screen'; target.imageSmoothingEnabled = true;
    for (const t of this.trees) {
      if (t.left > x + w + m || t.left + t.w < x - m || t.top - m > y + h || t.y < y) continue;
      this.dotsOn(t).forEach((d, i) => {
        const q = this.dotAt(t, d, time), r = D.halo * d.big; if (q.x < x - r || q.y < y - r || q.x > x + w + r || q.y > y + h + r) { d.goal = undefined; return; }
        // Each dot checks whether it is hidden on every third picture, then fades in or out instead of blinking.
        const fresh = d.goal === undefined; if (fresh || jump || (this.dotTurn + i) % 3 === 0) d.goal = this.dotHidden(t, q, faeries) ? 0 : 1;
        d.seen = fresh ? d.goal : d.seen + (d.goal - d.seen) * ease; if (d.seen < .02) return;
        target.globalAlpha = n * this.dotGlow(d, time) * d.seen; target.drawImage(this.dotPic, q.x - x - r, q.y - y - r, r * 2, r * 2);
      });
    }
    target.restore();
  }

  /* ---------- Pieces of the valley that never change ---------- */
  piece(i, j) {
    const k = i + ',' + j; if (this.pieces.has(k)) return this.pieces.get(k);
    const X = i * SIZE, Y = j * SIZE, R = this.S.light.farthest * 2, P = {light: null, shine: null};
    const near = this.world.onScreen(X - R, Y - R, SIZE + R * 2, SIZE + R * 2);
    for (let n = 0; n < near.length; n++) {
      const t = near[n]; if (!this.pictures[t.name + '-glow'] || t.info.opens) continue;
      const lights = this.lightsOf(t.name), seen = lights.length > 1 ? 1 : this.seen(near, n, lights[0]); if (!seen) continue;
      for (const q of lights) {
        const x = t.left + q.x - X, y = t.top + q.y - Y; if (x < -q.reach || y < -q.reach || x > SIZE + q.reach || y > SIZE + q.reach) continue;
        if (!P.light) { P.light = canvas(SIZE / 2, SIZE / 2); P.pen = P.light.getContext('2d'); P.pen.scale(.5, .5); P.pen.globalCompositeOperation = 'screen'; }      // screen: many lights together get brighter but never glaring
        P.pen.globalAlpha = Math.min(1, q.strength * seen); P.pen.drawImage(q.pic, x - q.reach, y - q.reach);
      }
    }
    delete P.pen;
    const list = this.world.onScreen(X, Y, SIZE, SIZE).filter(t => !t.info.opens); for (const t of list) if (this.S.treeLights.leavesDownTo[t.name]) this.dotsOn(t);
    if (list.some(t => this.pictures[t.name + '-glow'])) { P.shine = canvas(SIZE, SIZE); const g = P.shine.getContext('2d'); for (const t of list) this.stamp(g, t, X, Y, 0); }
    this.pieces.set(k, P); return P;
  }
  /* Adds one standing thing to a glow sheet: first rub out whatever it covers, then draw its own glowing parts. */
  stamp(g, t, X, Y, time) {
    g.globalCompositeOperation = 'destination-out'; g.drawImage(this.world.pictureOf(t, time), t.left - X, t.top - Y); g.globalCompositeOperation = 'source-over';
    const own = this.pictures[(t.info.opens ? 'lamp-' + String(Math.round(t.open * (t.pics.length - 1)) + 1).padStart(2, '0') : t.name) + '-glow']; if (own) { if (this.flowers.has(t.name)) g.globalAlpha = this.S.flowers.shine; g.drawImage(own, t.left - X, t.top - Y); g.globalAlpha = 1; }
  }
  /* How much of a flower's glow shows, 0 to 1, so one hidden behind a tree doesn't light up the tree's leaves. */
  seen(list, n, q) {
    const t = list[n]; let open = 0; const points = [[0, 0], [-6, 0], [6, 0], [0, -6], [0, 6]];
    for (const [a, b] of points) {
      const x = Math.round(t.left + q.x + a), y = Math.round(t.top + q.y + b); let hidden = false;
      for (let i = n + 1; i < list.length && !hidden; i++) { const o = list[i]; if (o.w < 40 || x < o.left || y < o.top || x >= o.left + o.w || y >= o.top + o.h) continue; hidden = this.solidAt(o, x - o.left, y - o.top); }
      if (!hidden) open++;
    }
    return open / points.length;
  }
  solidAt(o, x, y) {
    this.colors ||= new Map();
    if (!this.colors.has(o.pic)) { const c = canvas(o.w, o.h), g = c.getContext('2d'); g.drawImage(o.pic, 0, 0); this.colors.set(o.pic, g.getImageData(0, 0, o.w, o.h).data); }
    return this.colors.get(o.pic)[(y * o.w + x) * 4 + 3] > 128;
  }
  eachPiece(x, y, w, h, use) { for (let j = Math.floor(y / SIZE); j <= Math.floor((y + h - 1) / SIZE); j++) for (let i = Math.floor(x / SIZE); i <= Math.floor((x + w - 1) / SIZE); i++) use(this.piece(i, j), i * SIZE - x, j * SIZE - y); }
  /* Gets pieces ready ahead of time, one at a time, so night never starts with a hitch. */
  prepare(x, y, w, h) {
    let best = null, least = Infinity;
    for (let j = Math.floor((y - SIZE) / SIZE); j <= Math.floor((y + h + SIZE) / SIZE); j++) for (let i = Math.floor((x - SIZE) / SIZE); i <= Math.floor((x + w + SIZE) / SIZE); i++) {
      if (this.pieces.has(i + ',' + j)) continue;
      const d = Math.hypot((i + .5) * SIZE - x - w / 2, (j + .5) * SIZE - y - h / 2); if (d < least) { least = d; best = [i, j]; }
    }
    if (best) this.piece(...best);
  }

  /* ---------- Every picture ---------- */
  breathe(time, k) { const B = this.S.breathing; return 1 - B + B * Math.sin(time * 1.3 + k); }
  light(g, x, y, w, h, n, time, faeries) {
    g.globalAlpha = n * this.breathe(time, 0);
    this.eachPiece(x, y, w, h, (p, a, b) => { if (p.light) g.drawImage(p.light, a, b, SIZE, SIZE); });
    const spot = (pic, a, b, k) => { if (k <= 0) return; g.globalAlpha = Math.min(1, k); g.drawImage(pic, a - x - pic.width / 2, b - y - pic.height / 2); };
    for (const t of this.world.lamps) spot(this.lampSpot, t.left + this.lampAt.x, t.top + this.lampAt.y, n * this.S.lamp.strength * this.lampStrength(t) * this.breathe(time, t.turn * 2));
    const W = this.S.wings; faeries.forEach((f, i) => spot(this.wingSpot, f.x, f.y - W.height, n * W.strength * f.alpha * this.breathe(time, i * 2)));
  }
  draw(target, x, y, w, h, n, time, list, faeries) {
    this.prepare(x, y, w, h);
    if (n <= 0) return;
    const s = this.sheet, g = this.pen; if (s.width !== w || s.height !== h) { s.width = w; s.height = h; }
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.clearRect(0, 0, w, h);
    this.eachPiece(x, y, w, h, (p, a, b) => { if (p.shine) g.drawImage(p.shine, a, b); });
    // Lamps and faeries change all the time, so add them now, farthest first. Then put back whatever stands in front of each one.
    const live = []; list.forEach((t, i) => { if (t.info.opens) live.push({lamp: t, from: i + 1, order: i, box: [t.left, t.top, t.w, t.h]}); });
    for (const f of faeries) if (f.alpha) live.push({faerie: f, from: f.at, order: f.at - .5, box: [f.x - 80, f.y - 110, 160, 140]});
    for (const q of live.sort((a, b) => a.order - b.order)) {
      const [bx, by, bw, bh] = q.box; g.save(); g.beginPath(); g.rect(bx - x, by - y, bw, bh); g.clip();
      if (q.lamp) this.stamp(g, q.lamp, x, y, time); else this.addFaerie(g, q.faerie, x, y);
      for (let i = q.from; i < list.length; i++) { const t = list[i]; if (t.info.opens || t.left > bx + bw || t.left + t.w < bx || t.top > by + bh || t.y < by) continue; this.stamp(g, t, x, y, time); }
      g.restore();
    }
    // The halo: shrink by half three times, then stretch back. The small copies are lined up with the ground, so the halo stays put while walking.
    const ox = -(x % HALO), oy = -(y % HALO), W = Math.ceil((w + HALO) / HALO) * HALO, H = Math.ceil((h + HALO) / HALO) * HALO;
    this.small.forEach((c, i) => {
      const k = 2 << i, cw = W / k, ch = H / k; if (c.width !== cw || c.height !== ch) { c.width = cw; c.height = ch; }
      const p = c.getContext('2d'); p.imageSmoothingEnabled = true; p.clearRect(0, 0, cw, ch);
      if (i) p.drawImage(this.small[i - 1], 0, 0, cw, ch); else p.drawImage(s, -ox / 2, -oy / 2, w / 2, h / 2);
    });
    target.save(); target.globalCompositeOperation = 'screen'; target.globalAlpha = n * this.S.shine; target.drawImage(s, 0, 0);
    target.imageSmoothingEnabled = true; target.globalAlpha = n * this.S.halo; target.drawImage(this.small[2], ox, oy, W, H); target.restore();
    this.drawDots(target, x, y, w, h, n, time, faeries);
  }
  addFaerie(g, f, x, y) {
    const b = this.body.getContext('2d'), v = this.wings.getContext('2d'), a = f.x - x - 80, c = f.y - y - 110; b.clearRect(0, 0, 160, 140); v.clearRect(0, 0, 160, 140);
    f.actor.draw(b, v, 80, 110);
    g.globalAlpha = f.alpha; g.globalCompositeOperation = 'destination-out'; g.drawImage(this.body, a, c); g.globalCompositeOperation = 'source-over'; g.drawImage(this.wings, a, c); g.globalAlpha = 1;
  }
}
window.AfterglowGlow = Glow;
})();
