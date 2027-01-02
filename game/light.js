/* The light. Each picture is first drawn in plain daylight. Then this file paints a second, smaller picture that says what
   color the light is at each spot (the light map), and the two are multiplied: white light changes nothing, plum light
   turns everything plum. By full day there is nothing to do, so daytime costs nothing. */
(function () {
'use strict';
const SHRINK = 2;                                                   // light is soft, so a half size map looks the same and is quicker
const rgb = h => [1, 3, 5].map(i => parseInt(h.slice(i, i + 2), 16)), mix = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t), css = c => `rgb(${c.map(v => Math.round(Math.min(255, v)))})`;
class Light {
  constructor(L) {
    this.L = L; this.night = rgb(L.night); this.deepNight = rgb(L.deepNight); this.moon = rgb(L.moonlight); this.warm = rgb(L.glowOfDusk);
    this.map = document.createElement('canvas'); this.pen = this.map.getContext('2d', {alpha: false});
  }
  /* The color of the light away from the moonlight. n is how dark it is and deep is how far into deep night, both 0 to 1. */
  color(n, deep) { return mix(mix([255, 255, 255], mix(this.night, this.deepNight, deep), n), this.warm, (1 - Math.abs(n * 2 - 1)) * this.L.glowOfDuskStrength); }
  /* x, y is the corner of the camera. addLights(pen, x, y, w, h) paints glows into the map. */
  draw(target, x, y, w, h, n, deep, addLights) {
    if (n <= 0) return;
    const m = this.map, g = this.pen, ox = x % SHRINK, oy = y % SHRINK, mw = Math.ceil(w / SHRINK) + 1, mh = Math.ceil(h / SHRINK) + 1,      // the map is lined up with the ground, not the screen, so lights don't shimmer while walking
      base = this.color(n, deep), k = n * this.L.moonlightStrength;
    if (m.width !== mw || m.height !== mh) { m.width = mw; m.height = mh; }
    const s = g.createRadialGradient(mw / 2, mh / 2, 0, mw / 2, mh / 2, mw * this.L.moonlightReach);
    s.addColorStop(0, css(base.map((v, i) => v + this.moon[i] * k))); s.addColorStop(1, css(base));
    g.globalCompositeOperation = 'source-over'; g.globalAlpha = 1; g.fillStyle = s; g.fillRect(0, 0, mw, mh);
    if (addLights) { g.globalCompositeOperation = 'lighter'; g.save(); g.scale(1 / SHRINK, 1 / SHRINK); addLights(g, x - ox, y - oy, mw * SHRINK, mh * SHRINK); g.restore(); }
    target.save(); target.globalCompositeOperation = 'multiply'; target.imageSmoothingEnabled = true; target.drawImage(m, -ox, -oy, mw * SHRINK, mh * SHRINK); target.restore();
  }
}
window.AfterglowLight = Light;
})();
