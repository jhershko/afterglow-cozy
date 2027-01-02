/* Keeps the painted ground. Asks the helpers for the nearest missing piece first, then draws whatever is on the screen. */
(function () {
'use strict';
class GroundView {
  constructor({valley, ground, settings, width, height}) {
    this.S = settings.piece; this.N = settings.waterPictures; this.seconds = settings.waterSeconds;
    this.across = Math.ceil(width / this.S); this.down = Math.ceil(height / this.S); this.pieces = new Map();
    this.grass = ground.grass[2]; this.x = this.y = 0;
    this.colors = Uint32Array.from(ground.water.map(h => { const n = parseInt(h.slice(1), 16); return (255 << 24 | (n & 255) << 16 | (n >> 8 & 255) << 8 | n >> 16) >>> 0; }));
    for (let j = 0; j < this.down; j++) for (let i = 0; i < this.across; i++) this.pieces.set(i + ',' + j, {i, j, state: 'empty'});
    this.helpers = Array.from({length: settings.painters}, () => {
      const w = new Worker(`game/ground-worker.js?v=${AfterglowVersion.code}`); w.postMessage({type: 'start', valley, ground, settings});
      w.onmessage = e => { this.receive(e.data); this.next(w); }; return w;
    });
  }
  /* Begin painting, starting around this spot. */
  start(x, y) { this.look(x, y); for (const w of this.helpers) this.next(w); }
  look(x, y) { this.x = x; this.y = y; }
  next(w) {
    if (this.finished) return;
    let best = null, least = Infinity;
    for (const p of this.pieces.values()) {
      if (p.state !== 'empty' && (p.state !== 'still' || this.waterBusy)) continue;                     // only one helper works on water, so the other can always paint ground
      const d = Math.hypot((p.i + .5) * this.S - this.x, (p.j + .5) * this.S - this.y) + (p.state === 'still' ? 900 : 0);   // still ground matters more than moving water
      if (d < least) { least = d; best = p; }
    }
    if (!best) { setTimeout(() => this.next(w), 500); return; }
    if (best.state === 'empty') { best.state = 'painting'; w.postMessage({type: 'paint', i: best.i, j: best.j}); }
    else { best.state = 'moving soon'; this.waterBusy = true; w.postMessage({type: 'water', i: best.i, j: best.j, wet: best.wet}); }
  }
  receive(m) {
    const p = this.pieces.get(m.i + ',' + m.j), S = this.S;
    if (m.type === 'paint') {
      p.canvas = document.createElement('canvas'); p.canvas.width = p.canvas.height = S; p.pen = p.canvas.getContext('2d');
      const im = new ImageData(new Uint8ClampedArray(m.picture), S, S); p.pen.putImageData(im, 0, 0);
      if (m.wet.length) { p.wet = m.wet; p.image = im; p.dots = new Uint32Array(im.data.buffer); p.state = 'still'; } else p.state = 'done';
    } else { this.waterBusy = false; p.moves = m.moves; p.shown = -1; p.state = 'done'; }
    this.finished = [...this.pieces.values()].every(q => q.state === 'done');
  }
  /* True when everything in this box is painted. */
  ready(x, y, w, h) { return this.inBox(x, y, w, h).every(p => p.canvas); }
  inBox(x, y, w, h) {
    const S = this.S, out = [];
    for (let j = Math.max(0, Math.floor(y / S)); j <= Math.min(this.down - 1, Math.floor((y + h) / S)); j++)
      for (let i = Math.max(0, Math.floor(x / S)); i <= Math.min(this.across - 1, Math.floor((x + w) / S)); i++) out.push(this.pieces.get(i + ',' + j));
    return out;
  }
  draw(pen, x, y, w, h, time) {
    const f = Math.floor(time / this.seconds * this.N) % this.N;
    for (const p of this.inBox(x, y, w, h)) {
      if (!p.canvas) { pen.fillStyle = this.grass; pen.fillRect(p.i * this.S - x, p.j * this.S - y, this.S, this.S); continue; }
      if (p.moves && p.shown !== f) {
        const n = p.wet.length, from = f * n; for (let q = 0; q < n; q++) p.dots[p.wet[q]] = this.colors[p.moves[from + q]];
        p.pen.putImageData(p.image, 0, 0); p.shown = f;
      }
      pen.drawImage(p.canvas, p.i * this.S - x, p.j * this.S - y);
    }
  }
}
window.GroundView = GroundView;
})();
