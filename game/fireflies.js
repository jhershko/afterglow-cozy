/* Fireflies. Each one has a home spot and drifts around it, blinking. Where it is depends only on the time, so nothing has to be remembered.
   update() works out which ones are on the screen and whether something hides them, light() adds their light to the ground, draw() draws them. */
(function () {
'use strict';
const clamp = (v, a, b) => v < a ? a : v > b ? b : v, rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), css = (c, a) => `rgba(${c.map(Math.round)},${a})`, T = 32;
const canvas = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
class Fireflies {
  constructor({world, land, valley, glow, settings}) {
    this.S = settings; this.glow = glow; this.all = []; this.now = []; this.turn = 0; this.color = rgb(settings.color);
    let s = 5; const r = () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, from = ([a, b]) => a + (b - a) * r();
    const fly = (x, y, more) => this.all.push({x, y, high: from(settings.height), ph: r() * 6.28, sp: from(settings.speed), r: from(settings.roam), when: r(), seen: 0, ...more});
    const open = (x, y) => x > 20 && y > 40 && x < land.width - 20 && y < land.height - 20 && !land.woods(x, y);
    const scatter = (count, spot) => { for (let n = 0, tries = 0; n < count && tries < count * 20; tries++) { const [x, y] = spot(); if (open(x, y)) { fly(x, y); n++; } } };
    scatter(Math.round(settings.everywhere * land.width * land.height / (980 * 551) * .7), () => [r() * land.width, r() * land.height]);
    for (const c of settings.crowds) scatter(c.count, () => { const a = r() * 6.28, d = Math.sqrt(r()); return [(c.center[0] + Math.cos(a) * c.radius[0] * d) * T, (c.center[1] + Math.sin(a) * c.radius[1] * d) * T]; });
    const R = AfterglowLand.curve(valley.river); scatter(settings.river.count, () => { const p = R[Math.floor(r() * R.length)], k = settings.river.spread; return [(p[0] + (r() - .5) * 2 * k) * T, (p[1] + (r() - .5) * 2 * k) * T]; });
    for (const v of settings.visitors) { const t = world.named[v.over]; if (t) for (let n = 0; n < v.count; n++) fly(t.left + v.inside[0], t.top + v.inside[1], {visit: v, t, dx: r() - .5, dy: r() - .5}); }
    // The glow around one firefly, made once: three soft circles on top of each other.
    const k = 12, c = this.pic = canvas(k * 2, k * 2), g = c.getContext('2d'); g.globalCompositeOperation = 'lighter';
    for (const [size, a] of [[11, .16], [7, .3], [4, .5]]) { const q = g.createRadialGradient(k, k, 0, k, k, size); q.addColorStop(0, css(this.color, a)); q.addColorStop(1, css(this.color, 0)); g.fillStyle = q; g.fillRect(0, 0, k * 2, k * 2); }
    const L = settings.reach, m = this.spot = canvas(L * 2, L * 2), h = m.getContext('2d'), q = h.createRadialGradient(L, L, 0, L, L, L); q.addColorStop(0, css(this.color, 1)); q.addColorStop(.5, css(this.color, .36)); q.addColorStop(1, css(this.color, 0)); h.fillStyle = q; h.fillRect(0, 0, L * 2, L * 2);
  }
  /* Where one firefly is: its picture spot, and the spot on the ground below it. */
  at(f, t) {
    const x = Math.sin(t * .4 * f.sp + f.ph) * f.r + Math.sin(t * 1.1 * f.sp + f.ph * 3) * 5, y = Math.cos(t * .33 * f.sp + f.ph * 2) * f.r * .6;
    if (!f.visit) return {x: f.x + x, y: f.y - f.high + y, ground: f.y + y * .5};
    const v = f.visit, u = .5 - .5 * Math.cos(t * .17 * f.sp + f.ph), e = u * u * (3 - 2 * u), wide = .35 + .65 * e;      // e: 0 deep inside, 1 outside
    return {x: f.t.left + v.inside[0] + (v.outside[0] - v.inside[0]) * e + f.dx * v.spread[0] * 2 * wide + x * .35 * wide, y: f.t.top + v.inside[1] + (v.outside[1] - v.inside[1]) * e + f.dy * v.spread[1] * 2 * wide + y * .5 * wide, ground: f.t.top + v.insideGround + (v.outsideGround - v.insideGround) * e};
  }
  hidden(q, list, faeries) {
    for (let i = list.length - 1; i >= 0; i--) {
      const o = list[i]; if (o.sort <= q.ground) break;              // the list runs from far to near, so nothing before this can be in front
      if (o.w < 26) continue;
      const x = Math.round(q.x - o.left), y = Math.round(q.y - o.top); if (x >= 0 && y >= 0 && x < o.w && y < o.h && this.glow.solidAt(o, x, y)) return true;
    }
    return faeries.some(f => f.y > q.ground && Math.abs(q.x - f.x) < 15 && q.y < f.y && q.y > f.y - 56);
  }
  update(x, y, w, h, n, time, list, faeries) {
    const step = time - this.last, jump = !(step >= 0 && step < .5), ease = jump ? 1 : Math.min(1, step * 8); this.last = time; this.turn++; this.now.length = 0;
    if (n <= 0) return;
    this.all.forEach((f, i) => {
      if (Math.abs(f.x - x - w / 2) > w / 2 + 140 || Math.abs(f.y - y - h / 2) > h / 2 + 140) { f.goal = undefined; return; }
      const out = clamp(n * 2.2 - f.when * 1.2, 0, 1); if (!out) return;      // each one wakes at its own moment during dusk
      const q = this.at(f, time), fresh = f.goal === undefined; if (fresh || jump || (this.turn + i) % 3 === 0) f.goal = this.hidden(q, list, faeries) ? 0 : 1;
      f.seen = fresh ? f.goal : f.seen + (f.goal - f.seen) * ease; if (f.seen < .03) return;
      this.now.push({x: Math.round(q.x), y: Math.round(q.y), on: clamp(.55 + .75 * Math.sin(time * 1.5 * f.sp + f.ph * 5), 0, 1), a: out * f.seen});
    });
  }
  light(g, x, y) { const L = this.S.reach; for (const f of this.now) { const k = f.on * f.a * this.S.light; if (k < .02) continue; g.globalAlpha = k; g.drawImage(this.spot, f.x - x - L, f.y - y - L); } }
  draw(pen, x, y, time) {
    pen.save(); const flap = Math.floor(time * 20) & 1, body = rgb('#5b4a2a'), lit = this.color.map(v => v + (255 - v) * .5);
    for (const f of this.now) {
      const a = f.x - x, b = f.y - y; pen.globalCompositeOperation = 'screen'; pen.globalAlpha = Math.min(1, f.on * f.a * this.S.glow); if (pen.globalAlpha > .01) pen.drawImage(this.pic, a - 11, b - 11);
      pen.globalCompositeOperation = 'source-over'; pen.globalAlpha = f.a; pen.fillStyle = 'rgba(40,18,48,.9)'; pen.fillRect(a, b - 3, 2, 3);
      pen.fillStyle = 'rgba(255,255,255,.35)'; pen.fillRect(a - 2, b - 3 + flap, 2, 1); pen.fillRect(a + 2, b - 3 + flap, 2, 1);
      pen.fillStyle = css(body.map((v, i) => v + (lit[i] - v) * f.on), 1); pen.fillRect(a, b, 2, 3);
      pen.fillStyle = css(this.color, f.on * .5); pen.fillRect(a - 1, b, 1, 2); pen.fillRect(a + 2, b, 1, 2); pen.fillRect(a, b + 3, 2, 1);
    }
    pen.restore();
  }
}
window.AfterglowFireflies = Fireflies;
})();
