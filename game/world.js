/* Everything standing in the valley, and where feet can go.
   Pictures and their shapes come from things.json; where they stand comes from map/scenery.json. */
(function () {
'use strict';
const CELL = 4;                                                     // walking is checked on a 4 pixel grid
const BIN = 256;                                                    // things are sorted into boxes this big, so only nearby ones are looked at
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

function inArea(points, x, y) {
  let inside = false;
  for (let i = 0, j = points.length - 1; i < points.length; j = i++) {
    const [a, b] = points[i], [c, d] = points[j];
    if ((b > y) !== (d > y) && x < (c - a) * (y - b) / (d - b) + a) inside = !inside;
  }
  return inside;
}

class World {
  constructor({land, info, scenery, pictures, feet, edges = []}) {
    this.land = land; this.info = info; this.pictures = pictures; this.feet = feet;
    this.bins = new Map(); this.large = []; this.lamps = []; this.entrances = []; this.named = {};
    this.gw = Math.ceil(land.width / CELL); this.gh = Math.ceil(land.height / CELL); this.grid = new Uint8Array(this.gw * this.gh);
    for (let j = 0; j < this.gh; j++) for (let i = 0; i < this.gw; i++) {
      const x = (i + .5) * CELL, y = (j + .5) * CELL;
      if (land.water(x, y) < 3 || land.woods(x, y)) this.grid[j * this.gw + i] = 1;
    }
    const list = [];
    for (const name in scenery.things) for (const [x, y] of scenery.things[name]) list.push(this.make(name, x, y));
    // Where a path walks off the map. It works like an entrance, just without a picture.
    for (const e of edges) { const t = {name: e.name, info: {enter: {walkIn: e.walkIn, beginAt: 1, walkOut: e.walkOut}}, door: e.line.map(([a, b]) => [a * 32, b * 32])}; this.entrances.push(t); this.named[e.name] = t; }
    for (const t of list) for (const a of t.info.walk ? [t.info.walk] : []) this.stamp(t, {area: a}, 0);
    for (const t of list) for (const s of t.info.solid || []) this.stamp(t, s, 1);
  }

  make(name, x, y) {
    const info = this.info.things[name] || {}, pic = this.pictures[info.frames ? name + '-01' : name], w = pic.width, h = pic.height;
    const t = {name, info, pic, w, h, x, y, left: Math.round(x - w / 2), top: y - h, sort: y};
    if (info.line) { t.line = info.line.map(([a, b]) => [a + t.left, b + t.top]); t.sort = (t.line[0][1] + t.line[1][1]) / 2; }
    if (info.backLine !== undefined) t.sort = t.top + info.backLine;
    if (info.front) {
      const F = info.frontLine, slant = Array.isArray(F) ? F.map(([a, b]) => [a + t.left, b + t.top]) : null;
      this.add({name: info.front, info: {}, pic: this.pictures[info.front], w, h, x, y, left: t.left, top: t.top, line: slant, sort: slant ? (slant[0][1] + slant[1][1]) / 2 : t.top + F});
    }
    if (info.frames) t.pics = Array.from({length: info.frames}, (_, i) => this.pictures[name + '-' + String(i + 1).padStart(2, '0')]);
    if (info.opens) { t.pics = Array.from({length: info.opens}, (_, i) => this.pictures[name.slice(0, -2) + String(i + 1).padStart(2, '0')]); t.open = 0; this.lamps.push(t); }
    if (info.enter) { t.door = info.enter.line ? info.enter.line.map(([a, b]) => [a + t.left, b + t.top]) : t.line; this.entrances.push(t); }
    if (info.seeThrough) this.prepareSeeThrough(t);
    this.named[name] ||= t; this.add(t); return t;
  }
  add(t) {
    if (t.w > 170 || t.h > 180) { this.large.push(t); return; }
    const k = Math.floor(t.x / BIN) + ',' + Math.floor(t.y / BIN); if (!this.bins.has(k)) this.bins.set(k, []); this.bins.get(k).push(t);
  }
  stamp(t, shape, value) {
    const P = shape.area && shape.area.map(([a, b]) => [a + t.left, b + t.top]), O = shape.oval && [shape.oval[0] + t.left, shape.oval[1] + t.top, shape.oval[2], shape.oval[3]];
    const box = P ? [Math.min(...P.map(p => p[0])), Math.min(...P.map(p => p[1])), Math.max(...P.map(p => p[0])), Math.max(...P.map(p => p[1]))] : [O[0] - O[2], O[1] - O[3], O[0] + O[2], O[1] + O[3]];
    for (let j = Math.max(0, Math.floor(box[1] / CELL)); j <= Math.min(this.gh - 1, box[3] / CELL); j++) for (let i = Math.max(0, Math.floor(box[0] / CELL)); i <= Math.min(this.gw - 1, box[2] / CELL); i++) {
      const x = (i + .5) * CELL, y = (j + .5) * CELL;
      if (P ? inArea(P, x, y) : ((x - O[0]) / O[2]) ** 2 + ((y - O[1]) / O[3]) ** 2 <= 1) this.grid[j * this.gw + i] = value;
    }
  }

  /* ---------- Walking ---------- */
  solid(x, y) { const i = Math.floor(x / CELL), j = Math.floor(y / CELL); return i < 0 || j < 0 || i >= this.gw || j >= this.gh || this.grid[j * this.gw + i] === 1; }
  blocked(x, y) { const a = this.feet.halfWidth, b = this.feet.halfDepth; return this.solid(x - a, y) || this.solid(x + a, y) || this.solid(x, y - b) || this.solid(x, y + b) || this.solid(x, y); }

  /* Moves someone who is at p by (dx,dy). When something is in the way they slide along it instead of stopping dead.
     Returns how much of the step was really walked, from 0 to 1. */
  walk(p, dx, dy) {
    const go = (a, b) => { if (this.blocked(p.x + a, p.y + b)) return false; p.x += a; p.y += b; return true; };
    if (go(dx, dy)) return 1;
    if (dx && dy) { if (go(dx, 0) || go(0, dy)) return .7; return 0; }
    const s = Math.hypot(dx, dy) * .7;                              // walking straight at a slanted edge: try going around either way
    if (dx) { if (go(Math.sign(dx) * s, -s) || go(Math.sign(dx) * s, s)) return .9; } else if (go(-s, Math.sign(dy) * s) || go(s, Math.sign(dy) * s)) return .9;
    for (let o = 4; o <= 16; o += 4) for (const side of [-1, 1]) {   // just missed an opening, like a bridge: ease over toward it
      if (dx ? !this.blocked(p.x + Math.sign(dx) * 4, p.y + side * o) && go(0, side * s) : !this.blocked(p.x + side * o, p.y + Math.sign(dy) * 4) && go(side * s, 0)) return .7;
    }
    return 0;
  }

  /* Has someone just walked through a doorway? 'past' is how far beyond the doorway line they are. */
  doorway(x, y, vx, vy) {
    for (const t of this.entrances) {
      const [[ax, ay], [bx, by]] = t.door, E = t.info.enter, len = Math.hypot(bx - ax, by - ay), ux = (bx - ax) / len, uy = (by - ay) / len;
      let nx = -uy, ny = ux; if (nx * E.walkIn[0] + ny * E.walkIn[1] < 0) { nx = -nx; ny = -ny; }
      const along = (x - ax) * ux + (y - ay) * uy, past = (x - ax) * nx + (y - ay) * ny;
      if (along > 2 && along < len - 2 && past > E.beginAt && past < E.beginAt + 26 && vx * nx + vy * ny > 20) return t;
    }
    return null;
  }

  /* ---------- Drawing order ---------- */
  /* Everything on the screen, farthest first. */
  onScreen(x, y, w, h) {
    const out = [];
    for (let j = Math.floor(y / BIN); j <= Math.floor((y + h + 185) / BIN); j++) for (let i = Math.floor((x - 90) / BIN); i <= Math.floor((x + w + 90) / BIN); i++) { const b = this.bins.get(i + ',' + j); if (b) for (const t of b) if (t.left < x + w && t.left + t.w > x && t.top < y + h && t.y > y) out.push(t); }
    for (const t of this.large) if (t.left < x + w && t.left + t.w > x && t.top < y + h && t.y > y) out.push(t);
    return out.sort((a, b) => a.sort - b.sort);
  }
  /* Where in that list does a faerie belong? Slanted things are compared with their slanted line. */
  place(list, x, y) {
    let at = list.findIndex(t => t.sort > y); if (at < 0) at = list.length;
    for (let i = 0; i < list.length; i++) {
      const t = list[i]; if (!t.line || x < t.left - 40 || x > t.left + t.w + 40) continue;
      const [[ax, ay], [bx, by]] = t.line, ground = ay + (by - ay) * clamp((x - ax) / (bx - ax), 0, 1);
      if (y >= ground && i >= at) at = i + 1; else if (y < ground && i < at) at = i;
    }
    return at;
  }

  /* ---------- Seeing yourself behind the great tree ---------- */
  prepareSeeThrough(t) {
    const c = document.createElement('canvas'); c.width = t.w; c.height = t.h; t.fadePen = c.getContext('2d', {willReadFrequently: false}); t.faded = c; t.strength = 1; t.drawnStrength = 1;
    const r = document.createElement('canvas'); r.width = t.w; r.height = t.h; const g = r.getContext('2d'); g.drawImage(t.pic, 0, 0); t.alpha = g.getImageData(0, 0, t.w, t.h).data;
  }
  hides(t, x, y) {
    if (y >= t.sort) return false;
    const limit = t.info.seeThrough.leavesDownTo;
    for (const [a, b] of [[0, -50], [0, -28], [0, -6], [-18, -34], [18, -34]]) { const px = Math.round(x + a - t.left), py = Math.round(y + b - t.top); if (px >= 0 && py >= 0 && px < t.w && py < limit && t.alpha[(py * t.w + px) * 4 + 3] > 99) return true; }
    return false;
  }
  updateSeeThrough(dt, x, y) {
    for (const t of this.large) if (t.fadePen) { const S = t.info.seeThrough, goal = this.hides(t, x, y) ? S.strength : 1, step = dt * (1 - S.strength) / S.fadeSeconds; t.strength += clamp(goal - t.strength, -step, step); }
  }
  /* The picture to draw right now: the next waterfall picture, how far open a lamp is, the half see-through tree, or just the picture. */
  pictureOf(t, time) {
    if (t.info.opens) return t.pics[Math.round(t.open * (t.pics.length - 1))];      // open goes from 0 to 1; glow.js sets it
    if (t.pics) return t.pics[Math.floor(time / t.info.seconds * t.pics.length) % t.pics.length];
    if (!t.fadePen || t.strength > .995) return t.pic;
    if (t.drawnStrength !== t.strength) {
      const g = t.fadePen, S = t.info.seeThrough, k = 1 - t.strength; g.globalCompositeOperation = 'source-over'; g.clearRect(0, 0, t.w, t.h); g.drawImage(t.pic, 0, 0);
      const e = g.createLinearGradient(0, S.leavesDownTo - S.softEdge, 0, S.leavesDownTo); e.addColorStop(0, `rgba(0,0,0,${k})`); e.addColorStop(1, 'rgba(0,0,0,0)');
      g.globalCompositeOperation = 'destination-out'; g.fillStyle = e; g.fillRect(0, 0, t.w, S.leavesDownTo); t.drawnStrength = t.strength;
    }
    return t.faded;
  }
}
window.AfterglowWorld = World;
})();
