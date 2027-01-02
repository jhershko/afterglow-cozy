/* The shape of the land: where the paths, water and woods are.
   Everything is worked out from map/valley.json, so the ground painter, the walking rules and the tree planting tool always agree.

   AfterglowLand.make(valley) gives back questions you can ask about any spot, in game pixels:
     path(x,y)   how far to the edge of a path. Below zero means on it.
     water(x,y)  the same for the river.
     square(x,y) the same for the stones of the town square.
     steps       the stepping stones that join each cottage to the path: where each one is, half its width and depth, and its tilt.
     woods(x,y)  true inside the thick border woods.
     mist(x,y)   how much of the misty forest there is, from 0 to 1. */
(function (root) {
'use strict';
const TILE = 32, CELL = 8, FAR = 1000, BLEND = 70;            // distances are measured once on an 8 pixel grid, then blended between
const {noise} = (typeof module !== 'undefined' ? require('../game-parts/ground.js') : root).AfterglowGround;
const clamp = (v, a, b) => v < a ? a : v > b ? b : v;

/* Turns a few corner points into a smooth curve that passes through all of them. */
function curve(points, steps = 14) {
  const P = [points[0], ...points, points[points.length - 1]], out = [];
  for (let i = 1; i < P.length - 2; i++) for (let s = 0; s < steps; s++) {
    const t = s / steps, [a, b, c, d] = [P[i - 1], P[i], P[i + 1], P[i + 2]];
    out.push([0, 1].map(k => .5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3)));
  }
  out.push(P[P.length - 1]); return out;
}

function make(V) {
  const W = V.size[0] * TILE, H = V.size[1] * TILE, M = 8;                       // M: extra cells around the map
  const gw = W / CELL + 2 * M + 1, gh = H / CELL + 2 * M + 1;
  const grid = () => new Float32Array(gw * gh).fill(FAR);

  /* Lowers the grid near one curve. Only looks at cells close to each short piece, so it is quick. */
  function drawCurve(G, points, half) {
    const C = curve(points).map(p => [p[0] * TILE, p[1] * TILE]), R = half + 72;
    for (let n = 1; n < C.length; n++) {
      const [ax, ay] = C[n - 1], [bx, by] = C[n], dx = bx - ax, dy = by - ay, len = dx * dx + dy * dy || 1;
      const i0 = Math.max(0, Math.floor((Math.min(ax, bx) - R) / CELL) + M), i1 = Math.min(gw - 1, Math.ceil((Math.max(ax, bx) + R) / CELL) + M);
      const j0 = Math.max(0, Math.floor((Math.min(ay, by) - R) / CELL) + M), j1 = Math.min(gh - 1, Math.ceil((Math.max(ay, by) + R) / CELL) + M);
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++) {
        const x = (i - M) * CELL, y = (j - M) * CELL, t = clamp(((x - ax) * dx + (y - ay) * dy) / len, 0, 1);
        const d = Math.hypot(x - ax - t * dx, y - ay - t * dy) - half, k = j * gw + i; if (d < G[k]) G[k] = d;
      }
    }
  }
  function drawOval(G, {center, radius}) {
    const cx = center[0] * TILE, cy = center[1] * TILE, rx = radius[0] * TILE, ry = radius[1] * TILE;
    for (let j = 0; j < gh; j++) for (let i = 0; i < gw; i++) {
      const x = ((i - M) * CELL - cx) / rx, y = ((j - M) * CELL - cy) / ry, r = Math.hypot(x, y) || 1e-6;
      const d = r < .01 ? -Math.min(rx, ry) : (r - 1) * r / Math.hypot(x / rx, y / ry), k = j * gw + i, h = Math.max(0, 1 - Math.abs(d - G[k]) / BLEND);
      G[k] = Math.min(d, G[k]) - h * h * BLEND / 4;                                // rounds the corner where two shapes meet
    }
  }
  /* Asks the grid about one spot. The wobble makes edges look natural and is always the same in the same place. */
  const ask = (G, seed, wobble) => (x, y) => {
    const X = clamp(x / CELL + M, 0, gw - 1.001), Y = clamp(y / CELL + M, 0, gh - 1.001), i = X | 0, j = Y | 0, u = X - i, v = Y - j, k = j * gw + i;
    const d = (G[k] * (1 - u) + G[k + 1] * u) * (1 - v) + (G[k + gw] * (1 - u) + G[k + gw + 1] * u) * v;
    return d > 60 || d < -60 ? d : d + (noise(x / 58, y / 46, seed) - .5) * wobble;
  };

  const P = grid(), Q = grid(), S = grid();
  for (const name in V.paths) drawCurve(P, V.paths[name], V.pathHalfWidth * TILE);
  drawOval(P, V.green);
  drawCurve(Q, V.river, V.riverHalfWidth * TILE); drawCurve(Q, V.riverAboveFall, V.riverHalfWidth * TILE);
  drawOval(S, V.square);;
  const path = ask(P, 71, 16), water = ask(Q, 72, 12), square = ask(S, 73, 14);

  /* Stepping stones: wide flat slabs with grass between them, set a little left and right of the line like footsteps.
     A new slab goes down once there is a clear gap after the last one. No slab ever touches the dirt: near the path it slides over
     until it is fully on grass, and if it can't, the trail ends there. */
  const onGrass = (x, y, rx, ry) => [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1], [.75, .8], [-.75, .8], [.75, -.8], [-.75, -.8]].every(([a, b]) => path(x + a * rx * 1.12, y + b * (ry * 1.15 + 3)) > 5);
  const steps = [], G = V.slabs;
  V.steppingStones.forEach((line, n) => {
    const C = curve(line, 60).map(p => [p[0] * TILE, p[1] * TILE]); let last = null, side = n % 2 ? 1 : -1;
    for (let i = 0; i < C.length; i++) {
      const at = steps.length, k = s => { const v = Math.sin((at + 1) * 78.233 + n * 37.7 + s * 12.9898) * 43758.5453; return v - Math.floor(v); };
      const rx = G.width / 2 * (.86 + k(1) * .28), ry = G.depth / 2 * (.9 + k(2) * .25), want = C[i][0] + (last ? side * G.sideways * (.6 + k(3) * .6) : 0), y = C[i][1];
      let x = want;
      if (last && Math.hypot((x - last.x) / (rx + last.rx + G.gap), (y - last.y) / (ry + last.ry + G.gap)) < 1) continue;
      for (let s = 1; s <= 16 && !onGrass(x, y, rx, ry); s++) x = want + (s % 2 ? -1 : 1) * Math.ceil(s / 2) * 2;
      if (!onGrass(x, y, rx, ry)) break;
      last = {x, y, rx, ry, turn: (k(4) - .5) * .2, k: k(5)}; steps.push(last); side = -side;
    }
  });

  const F = V.woods, walls = Object.values(V.forestWalls).flat(), noTrees = Object.values(V.noTrees || {}).filter(Array.isArray);
  const within = (w, x, y) => { let c = false; for (let i = 0, j = w.length - 1; i < w.length; j = i++) { const [a, b] = w[i], [d, e] = w[j]; if (b > y !== e > y && x < (d - a) * (y - b) / (e - b) + a) c = !c; } return c; };
  function woods(x, y) {
    const tx = x / TILE, ty = y / TILE, n = (noise(tx / 9, ty / 9, 81) - .5) * F.wobble + (noise(tx / 4, ty / 4, 82) - .5) * 3;
    const edge = Math.min(tx, V.size[0] - tx, ty, V.size[1] - ty);
    const inside = edge < F.depth + n || (tx - F.northeastCorner[0]) * .62 + (F.northeastCorner[1] - ty) > 9 + n;
    const wall = walls.some(w => within(w, tx + (noise(tx / 2.2, ty / 2.2, 83) - .5) * .9, ty + (noise(tx / 2.2, ty / 2.2, 84) - .5) * .9));      // the forest drawn by hand around each entrance, so an entrance is always a gap in a wall of trees
    if (!inside && !wall) return false;
    if (noTrees.some(w => within(w, tx, ty))) return false;                      // the cliff around the valley gate
    return path(x, y) > 56 && water(x, y) > 34;
  }
  /* How much of the misty forest there is at a spot: 0 none, 1 all the way. */
  const A = V.mistyForest, mist = (x, y) => clamp((1 - Math.hypot((x / TILE - A.center[0]) / A.radius[0], (y / TILE - A.center[1]) / A.radius[1]) + (noise(x / 150, y / 110, 86) - .5) * .22) / A.mixing, 0, 1);
  return {width: W, height: H, tile: TILE, path, water, square, steps, woods, mist};
}
root.AfterglowLand = {make, curve, TILE};
})(typeof module !== 'undefined' ? module.exports : self);
