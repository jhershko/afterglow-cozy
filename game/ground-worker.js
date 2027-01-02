/* A helper that paints pieces of ground in the background, so walking never has to wait for it.
   The game sends it a piece of the map; it sends back the picture, and later the moving water for that piece. */
importScripts('../game-parts/ground.js' + self.location.search, 'land.js' + self.location.search);      // same version number as the helper itself
let land, painter, colors, settings;
onmessage = ({data: m}) => {
  if (m.type === 'start') {
    settings = m.settings; land = AfterglowLand.make(m.valley); painter = AfterglowGround.painter(m.ground);
    colors = new Map(m.ground.water.map((h, i) => [parseInt(h.slice(1), 16), i])); return;
  }
  const S = settings.piece, x = m.i * S, y = m.j * S;
  if (m.type === 'paint') {
    const g = painter.paint(x, y, S, S, {path: land.path, water: land.water, square: land.square, steps: land.steps, mist: land.mist}), spots = [];
    for (let k = 0; k < g.wet.length; k++) if (g.wet[k]) spots.push(k);
    const wet = Uint32Array.from(spots);
    postMessage({type: 'paint', i: m.i, j: m.j, picture: g.data.buffer, wet}, [g.data.buffer, wet.buffer]);
  } else {
    /* The moving water. Only the wet spots are kept, and only which of the six water colors each one is. */
    const mask = new Uint8Array(S * S), n = m.wet.length, N = settings.waterPictures, moves = new Uint8Array(n * N), out = new Uint8ClampedArray(S * S * 4);
    for (const k of m.wet) mask[k] = 1;
    for (let f = 0; f < N; f++) {
      painter.ripple(x, y, S, S, mask, land.water, f / N, out);
      for (let q = 0; q < n; q++) { const k = m.wet[q] * 4; moves[f * n + q] = colors.get(out[k] << 16 | out[k + 1] << 8 | out[k + 2]) ?? 2; }
    }
    postMessage({type: 'water', i: m.i, j: m.j, moves}, [moves.buffer]);
  }
};
