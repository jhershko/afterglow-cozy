/* Places the trees and flowers and writes map/scenery.json. Run: node tools/valley-build/build.js
   It reads map/valley.json and uses the same repeatable randomness each time, so the same map always gives the same woods.
   Every thing is listed under its picture's name as [across, down] in game pixels, at the spot where it touches the ground. */
const fs = require('fs'), path = require('path'), R = path.join(__dirname, '../..');
const read = f => JSON.parse(fs.readFileSync(path.join(R, f)));
const V = read('map/valley.json'), L = require(path.join(R, 'game/land.js')).AfterglowLand.make(V);
const {noise} = require(path.join(R, 'game-parts/ground.js')).AfterglowGround, T = 32, INFO = read('game/things.json');
const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const r = rng(7), pick = a => a[Math.floor(r() * a.length)], out = {};
const put = (name, x, y) => (out[name] ||= []).push([Math.round(x), Math.round(y)]);
function size(name) {                                                      // width and height from the PNG file itself
  const folder = Object.keys(INFO.folders).find(f => INFO.folders[f].includes(name)), file = name === 'waterfall' ? 'waterfall-01' : name;
  const b = fs.readFileSync(path.join(R, 'art', folder, file + '.png')); return [b.readUInt32BE(16), b.readUInt32BE(20)];
}

/* Big one-of-a-kind things first, so nothing else lands on them. Boxes: left, top, right, ground line. */
const boxes = [], stone = [];                                            // stone: the ground under things marked keepPlantsOff, as corner points on the map
const onStone = (x, y) => stone.some(w => { let c = false; for (let i = 0, j = w.length - 1; i < w.length; j = i++) { const [a, b] = w[i], [d, e] = w[j]; if (b > y !== e > y && x < (d - a) * (y - b) / (e - b) + a) c = !c; } return c; });
function big(name, x, y) { put(name, x, y); const [w, h] = size(name); const [cl, cr] = INFO.things[name]?.treesMayCover || [0, 0]; boxes.push([x - w / 2 + cl, y - h, x + w / 2 - cr, y, name]); }
for (const b of V.bigThings) {
  const [w, h] = size(b.picture);
  if (b.at) big(b.picture, b.at[0] * T, b.at[1] * T);
  else {
    const [[a, c], [d, e]] = INFO.things[b.picture].enter?.line || INFO.things[b.picture].line, left = b.doorwayAt[0] * T - (a + d) / 2, top = b.doorwayAt[1] * T - (c + e) / 2; big(b.picture, left + w / 2, top + h);
    if (INFO.things[b.picture].keepPlantsOff) for (const s of INFO.things[b.picture].solid) stone.push(s.area.map(([x, y]) => [x + left, y + top]));
    for (const [part, x, y] of INFO.things[b.picture].parts || []) { const [pw, ph] = size(part); big(part, left + x + pw / 2, top + y + ph); }      // pieces of wall that always stand beside it
  }
}
for (const b of V.bridges) { const [w, h] = size(b.picture), I = INFO.things[b.picture], m = b.picture === 'bridge-across' ? 65 : 94; big(b.picture, b.at[0] * T, b.at[1] * T - m + h); }
V.cottages.forEach(([x, y], i) => big(V.cottagePictures[i], x * T, y * T));
for (const [x, y] of V.lamps) big('lamp-01', x * T, y * T);

/* Would this picture stand in front of, or poke into, something big? */
function bumps(name, x, y, room) {
  const [w, h] = size(name);
  return boxes.some(([a, t, b, g, n]) => x + w * .42 > a - room && x - w * .42 < b + room && y > g - (n.startsWith('tree') ? 0 : Math.min(60, (g - t) * .4)) && y - h * .9 < g + room);
}

/* The border woods: staggered rows, close enough that no gaps show. Trees on the south side stand far enough in that
   their crowns never hang over ground you can walk on. */
const GREEN = ['tree-puff-1', 'tree-puff-2', 'tree-puff-3', 'tree-puff-4'], PINK = ['tree-puff-pink-1', 'tree-puff-pink-2', 'tree-puff-pink-3', 'tree-puff-pink-4'];
/* In the thick woods: the first tree and the wide one most often, the tall one now and then. The small round one only stands alone, since it would leave gaps. */
const WOODS = [1, 1, 3, 1, 2, 3].flatMap(n => ['tree-puff-' + n, 'tree-puff-shade-' + n, 'tree-puff-shade-' + n, 'tree-puff-deep-' + n, 'tree-puff-deep-' + n]), WOODPINK = [1, 1, 3, 2].map(n => 'tree-puff-pink-' + n);
/* Where the water plants may grow: the bank above the lotus, right up to the river and a little way into it, so the river vanishes among them. */
const lush = (x, y) => ['bank', 'front'].some(area => { const P = V.waterPlants[area], X = x / T, Y = y / T; let c = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++) { const [a, b] = P[i], [d, e] = P[j]; if (b > Y !== e > Y && X < (d - a) * (Y - b) / (e - b) + a) c = !c; } return c && L.water(x, y) > -26; });
/* Around the royal lake the wall is giant water plants instead of trees. The edge of that area is ragged, so the two mix. */
const WP = V.waterPlants, wet = (x, y) => Math.hypot((x / T - WP.center[0]) / WP.radius[0], (y / T - WP.center[1]) / WP.radius[1]) < 1 + (noise(x / 90, y / 70, 85) - .5) * .3;
{
  const q = rng(21), any = a => a[Math.floor(q() * a.length)] + '-' + (q() < .5 ? 1 : 2); let n = 0;
  for (let y = 60 * T; y < L.height + 150; y += 30, n++) for (let x = WP.center[0] * T - 620 + (n % 2) * 41; x < L.width + 60; x += 82) {
    const X = x + (q() - .5) * 30, Y = y + (q() - .5) * 16, tall = any(['lake-leaves', 'lake-leaves', 'lake-leaves', 'lake-leaves', 'lake-reeds']), low = any(['lake-pads']);
    if (!wet(X, Y) || !lush(X, Y)) continue;
    const name = lush(X, Y - 70) ? tall : low;      // low pads along the edges, tall plants behind them
    if (name && !bumps(name, X, Y, 0)) put(name, X, Y);
  }
}
/* Trees placed by hand, where a gap needed filling. */
for (const [name, x, y] of V.standingTrees) put(name, x * T, y * T);
/* Near the misty forest the ordinary trees give way to misty ones: first a few half-misty ones, then only misty ones. */
const mistyName = (name, x, y) => { const m = L.mist(x, y) + (noise(x / 37, y / 29, 87) - .5) * .5; return m > .62 ? (noise(x / 31, y / 23, 88) > .5 ? 'tree-misty-' : 'tree-misty-deep-') + name.slice(-1) : m > .24 ? 'tree-misty-half-' + name.slice(-1) : name; };
for (const [n, x, y] of V.mistyForest.mushrooms) put('misty-mushroom-' + n, x * T, y * T);
let row = 0;
for (let y = 24; y < L.height + 175; y += 46, row++) for (let x = -50 + (row % 2) * 41; x < L.width + 60; x += 82) {
  const X = x + (r() - .5) * 34, Y = y + (r() - .5) * 42, ordinary = r() < .16 ? pick(WOODPINK) : pick(WOODS), name = mistyName(ordinary, X, Y);
  if ((wet(X, Y) && lush(X, Y)) || !L.woods(X, Math.min(Y, L.height)) || !L.woods(X, Math.max(0, Y - 125)) || bumps(name, X, Y, 0)) continue;
  put(name, X, Y);
}

/* Lone trees in the open. None on village land, so there is room for houses. */
const [vx0, vy0, vx1, vy1] = V.villageLand.map(v => v * T), inVillage = (x, y, m = 0) => x > vx0 - m && x < vx1 + m && y > vy0 - m && y < vy1 + m;
const open = (x, y, p, w) => x > 40 && y > 60 && x < L.width - 40 && y < L.height - 40 && !onStone(x, y) && !L.woods(x, y) && L.path(x, y) > p && L.water(x, y) > w;
const M = V.places.meadow, inMeadow = (x, y) => Math.hypot((x / T - M[0] - 1) / 15, (y / T - M[1] - 1) / 11);
const lone = [];
for (let n = 0; n < 436; n++) {                                            // always the same number of tries, so changing the woods in one place doesn't move the flowers everywhere else
  const x = r() * L.width, y = r() * L.height, q = r(), name = q < .22 ? pick(['tree-young-1', 'tree-young-2']) : q < .36 ? 'tree-blossom-young-1' : q < .62 ? pick(PINK) : pick(GREEN);
  if (lone.length >= 52 || wet(x, y) || !open(x, y, 52, 60) || inVillage(x, y, 20) || inMeadow(x, y) < .95 || bumps(name, x, y, 30)) continue;
  const G = boxes.find(b => b[4] === 'blossom-tree-great'); if (x > G[0] - 60 && x < G[2] + 60 && y > G[1] && y < G[3] + 180) continue;      // the great tree stands alone
  if (L.path(x, y - 90) < 20 || lone.some(([a, b]) => Math.hypot(a - x, (b - y) * 1.2) < 210)) continue;      // keep crowns off the paths
  lone.push([x, y]); put(name.startsWith('tree-puff') ? mistyName(name, x, y) : name, x, y);
}

/* Flowers. Each patch is mostly one kind, like a real garden. */
const spots = new Map(), key = (x, y) => Math.floor(x / 32) + ',' + Math.floor(y / 32);
function flower(name, x, y, gap) {
  for (let j = -1; j <= 1; j++) for (let i = -1; i <= 1; i++) for (const [a, b] of spots.get(key(x + i * 32, y + j * 32)) || []) if (Math.hypot(a - x, (b - y) * 1.5) < gap) return;
  if (L.mist(x, y) > .45 || !open(x, y, 15, 24) || L.steps.some(s => Math.hypot((s.x - x) / (s.rx + 13), (s.y + 4 - y) / (s.ry + 13)) < 1) || boxes.some(([a, t, b, g]) => x > a - 4 && x < b + 4 && y > g - Math.min(60, (g - t) * .4) && y < g + 9) || lone.some(([a, b]) => Math.abs(a - x) < 34 && Math.abs(b - 6 - y) < 16)) return;
  const k = key(x, y); if (!spots.has(k)) spots.set(k, []); spots.get(k).push([x, y]); put(name, x, y);
}
const patch = (kinds, cx, cy, n, rx, ry) => { const main = pick(kinds), other = pick(kinds); for (let i = 0; i < n; i++) { const a = r() * 6.283, d = Math.sqrt(r()); flower(r() < .75 ? main : other, cx + Math.cos(a) * rx * d, cy + Math.sin(a) * ry * d, 26); } };
const WILD = ['meadow-coral', 'meadow-gold', 'meadow-pink', 'meadow-white', 'bell-butter', 'bell-pink', 'spire-gold', 'spire-pink', 'spire-mint'], GARDEN = ['tulip-pink', 'tulip-white', 'tulip-yellow', 'daisy-pink', 'daisy-white', 'peony-blush', 'peony-coral', 'bell-butter', 'bell-pink'];
const MEADOW = [...WILD, 'tulip-pink', 'tulip-white', 'daisy-pink', 'daisy-white', 'tulip-yellow'];
for (let n = 0; n < 210; n++) { const a = r() * 6.283, d = Math.sqrt(r()); patch(MEADOW, (M[0] + 1 + Math.cos(a) * 14.5 * d) * T, (M[1] + 1 + Math.sin(a) * 10.5 * d) * T, 8, 52, 36); }
V.cottages.forEach(([x, y]) => { for (const s of [-1, 1]) { patch(GARDEN, x * T + s * 74, y * T + 12, 9, 34, 15); patch(GARDEN, x * T + s * 50, y * T + 22, 6, 20, 10); } });
for (const [x, y] of V.lamps) patch(GARDEN, x * T, y * T + 2, 6, 34, 16);
for (let n = 0; n < 26; n++) { const a = n / 26 * 6.283; patch(GARDEN, (V.green.center[0] + Math.cos(a) * (V.green.radius[0] + 1.6)) * T, (V.green.center[1] + Math.sin(a) * (V.green.radius[1] + 1.5)) * T, 5, 40, 22); }
const tree = V.bigThings.find(b => b.picture === 'blossom-tree-great').at; for (let n = 0; n < 22; n++) { const a = n / 22 * 6.283; patch(GARDEN, (tree[0] + Math.cos(a) * 6.6) * T, (tree[1] - .6 + Math.sin(a) * 3) * T, 6, 46, 24); }
for (let n = 0; n < 7; n++) patch(MEADOW, (120 + r() * 12) * T, (91 + r() * 5) * T, 9, 60, 30);
for (let n = 0; n < 250; n++) patch(WILD, r() * L.width, r() * L.height, 2 + Math.floor(r() * 6), 44, 26);

const names = Object.keys(out).sort(), total = names.reduce((s, n) => s + out[n].length, 0);
for (const n of names) out[n].sort((a, b) => a[1] - b[1]);
fs.writeFileSync(path.join(R, 'map/scenery.json'), '{\n "about": "Made by tools/valley-build/build.js. Each picture, and every spot it stands on: [across, down] in game pixels.",\n "things": {\n' + names.map(n => `  "${n}": ${JSON.stringify(out[n])}`).join(',\n') + '\n }\n}\n');
console.log(total, 'things.', names.map(n => n + ' ' + out[n].length).join(', '));
