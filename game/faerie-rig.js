/* FaerieRig: a walking faerie with wings.

   How to use it
     const rig = FaerieRig.load({data, images});     // data = rig.json, images = the loaded pictures
     const her = rig.actor('her');
     her.update(secondsSinceLastFrame, speedX, speedY);   // game pixels per second, 0,0 = standing
     her.draw(colorCtx, glowCtx, x, y);                   // x,y = the spot on the ground between the feet

   The main idea: wings are never placed on their own. Each picture of the body has a measured "root" (how far the upper
   back moved in that picture), and the wings are always drawn at that root. So they cannot slide.
   Every number you may want to change is in rig.json. */
(function () {
'use strict';

const clamp = (v, low, high) => Math.max(low, Math.min(high, v));
const wrap = v => v - Math.floor(v);                                  // keeps a running count between 0 and 1
const ease = (now, goal, dt, seconds) => goal + (now - goal) * Math.exp(-dt / seconds);   // glides toward a goal
const VIEW = {down: 'front', up: 'back', left: 'side', right: 'side'};
const cap = s => s[0].toUpperCase() + s.slice(1);

function canvas(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function mirror(sheet) {
  const c = canvas(sheet.width, sheet.height), g = c.getContext('2d');
  g.translate(c.width, 0); g.scale(-1, 1); g.drawImage(sheet, 0, 0); return c;
}

/* ---------- 1. Getting the pictures ready (once, when the game starts) ---------- */

/* One sheet per view. Column 0 is standing, columns 1 to 8 are the walk. The second row is the same with eyes closed. */
function bodySheet(D, who, view, standing, walking) {
  const B = D.body, n = D.walk.frames, c = canvas(B.frameWidth * (n + 1), B.frameHeight * 2), g = c.getContext('2d');
  const left = B.centerX - Math.floor(standing.width / 2), top = B.groundRow - standing.height, E = who.eyes;
  for (let row = 0; row < 2; row++) {
    g.drawImage(standing, left, top + row * B.frameHeight);
    g.drawImage(walking, B.frameWidth, row * B.frameHeight);
  }
  for (let col = 0; col <= n; col++) {
    const move = col ? who.wingRootOffset[view][col - 1] : [0, 0];     // the head moves together with the upper back
    for (const [x, y, w] of E[view]) {
      const X = col * B.frameWidth + left + x + move[0], Y = B.frameHeight + top + y + move[1];
      g.fillStyle = E.skin; g.fillRect(X, Y, w, E.height);
      g.fillStyle = E.lash; g.fillRect(X, Y + E.lashRow, w, 1);
    }
  }
  return c;
}

/* One sheet per view. Columns are the flap. Row 0 is the approved standing flap; each row below trails back a little more. */
function wingSheet(D, wings, trail) {
  const h = D.wings.frameHeight, c = canvas(wings.width, h * (trail ? D.wings.trailLevels + 1 : 1)), g = c.getContext('2d');
  g.drawImage(wings, 0, 0); if (trail) g.drawImage(trail, 0, h);
  return c;
}

/* The few single pixels where ground would show between a wing and a moving arm. Sorted so they are quick to look up. */
function seamTable(D, list) {
  return (list || []).map(pose => {
    const t = {};
    for (const [level, flap, x, y] of pose) (t[level * D.wings.flapFrames + flap] ||= []).push([x, y]);
    return t;
  });
}

function load({data, images}) {
  const art = {};
  for (const name in data.faeries) {
    const who = data.faeries[name], im = images[name]; art[name] = {};
    for (const view of ['front', 'side', 'back']) {
      const body = bodySheet(data, who, view, im[view], im['walk' + cap(view)]);
      const wings = wingSheet(data, im['wings' + cap(view)], im['trail' + cap(view)]);
      const a = art[name][view] = {body, wings, seams: seamTable(data, (who.seams || {})[view])};
      if (view === 'side') { a.bodyLeft = mirror(body); a.wingsLeft = mirror(wings); }
      a.levels = wings.height / data.wings.frameHeight - 1;
    }
  }
  return {data, actor: name => new Actor(data, data.faeries[name], art[name])};
}

/* ---------- 2. One faerie ---------- */
class Actor {
  constructor(D, who, art) {
    this.D = D; this.who = who; this.art = art;
    this.facing = 'down'; this.sideHold = 0; this.lift = 0;
    this.state = 'stand';                       // stand, land, walk or stop
    this.step = 0;                              // where we are in the 8 walk pictures (0 to 8)
    this.nextContact = 0;                       // which foot goes first next time, so they take turns
    this.flap = who.startAt.flap;               // where we are in the flap (0 to 1). Only ever runs forward.
    this.flapRate = 1 / D.flap.standingSecondsPerFlap;
    this.trail = 0;                             // 0 = wings as when standing, 1 = trailing
    this.floatAmount = 1; this.floatWait = 0;   // 1 = full float, 0 = feet on the ground
    this.floatClock = who.startAt.float; this.blinkClock = who.startAt.blink; this.glowClock = who.startAt.glow;
    this.lift = Math.round(this.floatHeight());
  }

  floatHeight() { const F = this.D.float; return this.floatAmount * (F.middle + F.swing * Math.sin(this.floatClock)); }

  /* Any diagonal uses the side view, so the legs stride the way they travel. Straight up or down uses back or front.
     Two keys are never let go at exactly the same moment, so after a diagonal the side view holds for a blink.
     Without that, she would flash to front or back each time you stop. */
  turn(vx, vy, dt = 0) {
    const F = this.D.facing, across = Math.abs(vx), along = Math.abs(vy);
    if (across > along * F.sideViewFromSlant) {
      this.facing = vx < 0 ? 'left' : 'right'; this.sideHold = along > across * .1 ? F.holdAfterDiagonalSeconds : 0; return;
    }
    if (this.sideHold > 0) { this.sideHold -= dt; if (this.sideHold > 0) return; }
    this.facing = vy < 0 ? 'up' : 'down';
  }

  update(dt, vx, vy) {
    const D = this.D, W = D.walk, n = W.frames;
    dt = clamp(dt, 0, .1);                                              // a hidden tab must not cause one giant step
    const speed = Math.hypot(vx, vy), moving = speed > W.minimumSpeed;
    if (moving) this.turn(vx, vy, dt); else this.sideHold = 0;

    // Legs follow the distance travelled, up to a top step speed. Faster than that, each step simply covers more ground.
    const loops = Math.min(speed / W.groundPixelsPerLoop, W.maxLoopsPerSecond);

    if (moving && this.state === 'stand') this.state = 'land';
    if (moving && this.state === 'stop') this.state = 'walk';
    if (!moving && this.state === 'land') this.state = 'stand';
    if (!moving && this.state === 'walk') {
      // Finish the step: run on to the next picture where the legs are together, then stand.
      const ahead = W.restFrames.map(r => { let d = (r - this.step + n) % n; if (d > n - 1) d -= n; return [d, r]; }).sort((a, b) => a[0] - b[0])[0];
      this.left = Math.max(0, ahead[0] + W.restHoldFrames); this.stopRate = this.left / W.stopSeconds;
      this.nextContact = W.contactFrames.find(c => c > ahead[1]) ?? W.contactFrames[0];
      this.state = 'stop';
    }

    if (this.state === 'walk') this.step = (this.step + loops * n * dt) % n;
    if (this.state === 'stop') {
      const go = Math.min(this.left, this.stopRate * dt); this.step = (this.step + go) % n; this.left -= go;
      if (this.left <= 1e-6) { this.state = 'stand'; this.floatWait = D.float.waitSeconds; }
    }
    // Touch down first, take the first step one picture later, so the two small drops never add up to a visible jump.
    if (this.state === 'land' && this.lift === 0) { this.state = 'walk'; this.step = this.nextContact; }
    this.updateLift(dt);

    this.updateFlap(dt, loops);
    const T = D.trail, goal = moving ? Math.min(1, speed / T.fullAtSpeed) : 0;
    this.trail = ease(this.trail, goal, dt, goal > this.trail ? T.startEaseSeconds : T.stopEaseSeconds);
    this.blinkClock += dt; this.glowClock += dt;
  }

  /* The float: down quickly before the first step, back up slowly after stopping. Never more than 1 pixel at a time. */
  updateLift(dt) {
    const F = this.D.float;
    this.floatClock += dt * F.speed;
    if (this.state !== 'stand') this.floatAmount = Math.max(0, this.floatAmount - dt * F.landPixelsPerSecond / (F.middle + F.swing));
    else if (this.floatWait > 0) this.floatWait -= dt;
    else this.floatAmount = Math.min(1, this.floatAmount + dt / F.easeInSeconds);
    this.lift += clamp(Math.round(this.floatHeight()) - this.lift, -1, 1);
  }

  /* One running flap that only changes speed, never position. While walking it speeds up or slows down a touch until
     each step meets the same part of the flap: the wings push down as the body rises. */
  updateFlap(dt, loops) {
    const F = this.D.flap;
    let want = 1 / F.standingSecondsPerFlap;
    if (this.state === 'walk') {
      want = loops / F.walkLoopsPerFlap;
      if (want >= F.slowestFlapsPerSecond) {
        const perStep = 1 / (2 * F.walkLoopsPerFlap);                   // how much of a flap passes in one step
        let off = wrap((this.step / this.D.walk.frames / F.walkLoopsPerFlap + F.stepsAlign - this.flap) / perStep);
        if (off > .5) off -= 1;                                         // go to the nearest match
        want += off * perStep * F.catchUpPerSecond;
      }
      want = clamp(want, F.slowestFlapsPerSecond, F.fastestFlapsPerSecond);
    }
    this.flapRate = ease(this.flapRate, want, dt, F.speedEaseSeconds);
    this.flap = wrap(this.flap + this.flapRate * dt);
  }

  /* Exactly which pictures to show right now. */
  pose() {
    const D = this.D, view = VIEW[this.facing], walking = this.state === 'walk' || this.state === 'stop';
    const col = walking ? Math.floor(this.step) % D.walk.frames + 1 : 0;
    return {view, left: this.facing === 'left', col, flap: Math.floor(this.flap * D.wings.flapFrames) % D.wings.flapFrames,
      level: Math.round(this.trail * this.art[view].levels), shut: this.blinkClock % D.blink.everySeconds < D.blink.closedSeconds,
      root: col ? this.who.wingRootOffset[view][col - 1] : [0, 0], lift: this.lift, state: this.state};
  }

  draw(color, glow, x, y) {
    const D = this.D, B = D.body, W = D.wings, p = this.pose(), a = this.art[p.view];
    const X = Math.round(x), Y = Math.round(y) - p.lift;                // rounded once, then shared by body and wings
    const bodyPic = p.left ? a.bodyLeft : a.body, wingPic = p.left ? a.wingsLeft : a.wings;
    const col = p.left ? D.walk.frames - p.col : p.col, flap = p.left ? W.flapFrames - 1 - p.flap : p.flap;   // a mirrored sheet runs backward
    const wx = X - W.centerX + (p.left ? -p.root[0] : p.root[0]), wy = Y - W.groundRow + p.root[1];
    const seams = a.seams[p.col] && a.seams[p.col][p.level * W.flapFrames + p.flap];
    const body = c => c.drawImage(bodyPic, col * B.frameWidth, p.shut ? B.frameHeight : 0, B.frameWidth, B.frameHeight, X - B.centerX, Y - B.groundRow, B.frameWidth, B.frameHeight);
    const wings = c => {
      c.drawImage(wingPic, flap * W.frameWidth, p.level * W.frameHeight, W.frameWidth, W.frameHeight, wx, wy, W.frameWidth, W.frameHeight);
      if (seams) { c.fillStyle = this.who.seamColor; for (const [sx, sy] of seams) c.fillRect(wx + (p.left ? W.frameWidth - 1 - sx : sx), wy + sy, 1, 1); }
    };
    const behind = W.drawnBehindBody[p.view];
    if (behind) { wings(color); body(color); } else { body(color); wings(color); }
    if (!glow) return;
    // The glow picture: rub out whatever this faerie covers, add softly lit wings, then rub out the body if it is in front.
    const G = D.glow;
    glow.save();
    glow.globalCompositeOperation = 'destination-out'; body(glow); wings(glow);
    glow.globalCompositeOperation = 'source-over'; glow.globalAlpha = G.strength * (1 - G.pulse + G.pulse * Math.sin(this.glowClock * G.pulseSpeed)); wings(glow);
    if (behind) { glow.globalAlpha = 1; glow.globalCompositeOperation = 'destination-out'; body(glow); }
    glow.restore();
  }
}

window.FaerieRig = {load};
})();
