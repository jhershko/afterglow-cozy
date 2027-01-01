"""Rebuilds the two bridges and the valley gate (all true size RGBA, alpha 0/255) plus the preview pictures and sheet.png.
Run: python3 make_bridges.py   (needs numpy, Pillow, scipy; writes next to this file)."""
import os, sys
import numpy as np, math

# ======== helpers (outline, wood, leaves, blossoms, stones) ========
"""Shared pixel-art helpers for the bridge and gate pieces (outline, wood, leaves, blossoms, stones)."""
from PIL import Image
from scipy import ndimage as N
hx = lambda s: np.array([int(s[i:i+2], 16) for i in (1, 3, 5)])
ramp = lambda s: [hx(c) for c in s.split()]
lum = lambda c: c @ np.array([.3, .59, .11])
WOOD = ramp('#54303a #6e4142 #8a5846 #a8714f #c28c60 #dcab77'); WL = hx('#3f2230')
GR = ramp('#3a6a55 #4f8a55 #74ad57 #9cc964 #c1e082'); GL = hx('#274a48')
PK = ramp('#984974 #c76a92 #f78bb0 #faafb8 #fccfbf'); PL = hx('#6f2d5a'); PINKC = hx('#ffd864')
GOLD = ramp('#c9782f #eda53c #ffcb56 #ffe48a #fff6c9'); GOL = hx('#7a3a2c')
ST = ramp('#7d6070 #a08592 #bea2a8 #d9c3bc #efe0d2'); SL = hx('#5d4256')
IRON = ramp('#2a2430 #3b3443 #5a5266'); IL = hx('#1d1722')

class Cv:
    def __init__(s, W, H):
        s.W, s.H = W, H; s.d = np.zeros((H, W, 4), np.uint8); s.yy, s.xx = np.mgrid[:H, :W]
def solid(cv, m, rp, line, lev):
    o = N.binary_dilation(m) & ~m; cv.d[o] = [*line, 255]
    i = np.clip((np.asarray(lev) * len(rp)).astype(int), 0, len(rp) - 1) if np.ndim(lev) else np.full(cv.d.shape[:2], int(np.clip(lev * len(rp), 0, len(rp) - 1)))
    cv.d[m] = np.c_[np.array(rp)[i][m], np.full(m.sum(), 255)]
def dense(pts, step=.6):
    pts = np.array(pts, float); out = [pts[0]]
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.hypot(*(b - a)) / step))
        for k in range(1, n + 1): out.append(a + (b - a) * k / n)
    return np.array(out)
def bez(P, n=40):
    a, b, c, e = map(np.array, P); return [tuple((1-t)**3*a + 3*(1-t)**2*t*b + 3*(1-t)*t*t*c + t**3*e) for t in np.linspace(0, 1, n)]
def stroke(cv, pts, r0, r1=None, rp=WOOD, line=WL, twist=True, retmask=False, cracks=0, seed=0, dl=0.0):
    """A twig: round brush along a path, lit from the upper left, with twisted bark stripes."""
    r1 = r0 if r1 is None else r1; P = dense(pts); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    rad = np.interp(L, np.linspace(0, L[-1] + 1e-9, len(r0)), r0) if isinstance(r0, (list, tuple)) else np.interp(L, [0, L[-1] + 1e-9], [r0, r1]); rmax = max(r0) if isinstance(r0, (list, tuple)) else max(r0, r1); T = np.gradient(P, axis=0); T /= np.maximum(np.hypot(*T.T), 1e-6)[:, None]
    H, W = cv.H, cv.W; best = np.full((H, W), 9.); nx = np.zeros((H, W)); ny = np.zeros((H, W)); pp = np.zeros((H, W)); ss = np.zeros((H, W)); rr = np.ones((H, W)); tgx = np.zeros((H, W)); tgy = np.ones((H, W))
    for (x, y), r, l, (tx, ty) in zip(P, rad, L, T):
        r = max(r, .55); x0, x1, y0, y1 = int(max(0, x - r - 2)), int(min(W, x + r + 3)), int(max(0, y - r - 2)), int(min(H, y + r + 3))
        if x0 >= x1 or y0 >= y1: continue
        dx = cv.xx[y0:y1, x0:x1] - x; dy = cv.yy[y0:y1, x0:x1] - y; q = np.hypot(dx, dy) / r; c = q < best[y0:y1, x0:x1]
        best[y0:y1, x0:x1][c] = q[c]; nx[y0:y1, x0:x1][c] = (dx / r)[c]; ny[y0:y1, x0:x1][c] = (dy / r)[c]; pp[y0:y1, x0:x1][c] = ((-dx * ty + dy * tx) / r)[c]; ss[y0:y1, x0:x1][c] = l; rr[y0:y1, x0:x1][c] = r; tgx[y0:y1, x0:x1][c] = tx; tgy[y0:y1, x0:x1][c] = ty
    m = best <= 1; lev = .60 + dl + .36 * (nx * -.62 + ny * -.78)
    if twist and rmax >= 1.8: lev = lev - .19 * (((ss / 5.5 + pp * rr * .22) % 1) < .22)
    if cracks:
        R = np.random.default_rng(seed); ys, xs = np.where(m & (best < .8))
        for k in R.choice(len(ys), size=min(cracks, len(ys)), replace=False):
            y, x = ys[k], xs[k]; ln = int(R.integers(3, 7))
            for j in range(ln):
                yy, xx_ = int(round(y + tgy[y, x] * j)), int(round(x + tgx[y, x] * j))
                if 0 <= yy < H and 0 <= xx_ < W and m[yy, xx_] and best[yy, xx_] < .85: lev[yy, xx_] -= .2
    i = np.clip((lev * len(rp)).astype(int), 1, len(rp) - 1); o = N.binary_dilation(m) & ~m
    cv.d[o] = [*line, 255]; cv.d[m] = np.c_[np.array(rp)[i][m], np.full(m.sum(), 255)]
    return m if retmask else None
def leaf(cv, x, y, a, L, w, rp=GR, line=GL):
    dx = cv.xx - x; dy = cv.yy - y; c, s = math.cos(a), math.sin(a); t = (dx * c + dy * s) / L; n = -dx * s + dy * c
    wd = w * np.sin(np.pi * np.clip(t * .9 + .06, 0, 1)) ** .8; m = (t >= 0) & (t <= 1) & (np.abs(n) <= wd)
    face = .62 * s - .78 * c                      # which side of the leaf looks toward the light (upper left)
    lit = np.sign(n) * np.sign(face) > 0
    solid(cv, m, rp, line, np.where(lit, .74, .44) + .08 * (t > .5))
    r = m & (np.abs(n) < .55) & (t > .14) & (t < .84); cv.d[r] = [*rp[1], 255]
def blossom(cv, x, y, s=1.0, rot=0., glowmask=None):
    """A tiny five petal blossom with a gold heart."""
    m = np.zeros((cv.H, cv.W), bool)
    for k in range(5):
        a = rot + k * 2 * math.pi / 5 - math.pi / 2; m |= np.hypot(cv.xx - (x + 1.75 * s * math.cos(a)), cv.yy - (y + 1.75 * s * math.sin(a))) <= 1.45 * s
    m |= np.hypot(cv.xx - x, cv.yy - y) <= 1.2 * s
    lev = .66 - .14 * (cv.xx - x) / (3 * s) - .14 * (cv.yy - y) / (3 * s)
    solid(cv, m, PK, PL, lev); c = np.hypot(cv.xx - x, cv.yy - y) <= .75 * s; cv.d[c] = [*PINKC, 255]
    if glowmask is not None: glowmask |= m
def stone(cv, cx, cy, rx, ry, moss=False, rp=ST, line=SL):
    u = (cv.xx - cx) / rx; v = (cv.yy - cy) / ry; m = u * u + v * v <= 1; solid(cv, m, rp, line, .56 - .3 * u - .42 * v)
    if moss:
        k = m & (v < -.15 + .25 * np.sin(cv.xx * 1.7)); i = np.clip(((.6 - .25 * u - .3 * v) * 4).astype(int), 0, 3); cv.d[k] = np.c_[np.array(GR)[i][k], np.full(k.sum(), 255)]
def fix_edges(d, tint_w=WL):
    """Safety net: any bright opaque pixel touching empty space (or the image edge) is darkened to an outline tint of itself."""
    a = d[..., 3] > 0; e = a & ~N.binary_erosion(a, border_value=0, structure=N.generate_binary_structure(2, 1))
    bad = e & (lum(d[..., :3].astype(float)) > 105); n = bad.sum()
    if n: d[bad, :3] = (d[bad, :3] * .42).astype(np.uint8)
    return n
def check(d, name):
    a = d[..., 3] > 0; e = a & ~N.binary_erosion(a, border_value=0, structure=N.generate_binary_structure(2, 1))
    l = lum(d[..., :3].astype(float)); bad = int((e & (l > 105)).sum()); odd = int(((d[..., 3] != 0) & (d[..., 3] != 255)).sum())
    print(f'{name:26s} {d.shape[1]}x{d.shape[0]}  edge pixels {int(e.sum())}  too light {bad}  partial alpha {odd}'); return bad == 0 and odd == 0

# ======== living branch railings ========

def make_plan(seed, post_t, length, nblos, nleaf, alt=False, amp=2.0):
    R = np.random.default_rng(seed)
    decor = []
    for _ in range(nleaf):
        decor.append(dict(t=R.uniform(.02, .98), kind='leaf', on=R.choice(['A', 'A', 'C']), up=R.choice([-1, 1]), ang=R.uniform(.35, 1.15), L=R.uniform(5.5, 8), w=R.uniform(2.0, 2.6)))
    for _ in range(nblos):
        decor.append(dict(t=R.uniform(.03, .97), kind='blos', on='A', s=R.choice([.85, 1.0, 1.0, 1.15]), rot=R.uniform(0, 1.2)))
    return dict(post_t=list(post_t), length=length, decor=decor, alt=alt, amp=amp, seed=seed)

def offset_profile(plan, t):
    """Sag and twist offsets at fraction t, both zero at every post so rails can be cut at a post."""
    pts = plan['post_t']; i = max(0, min(len(pts) - 2, np.searchsorted(pts, t) - 1)); a, b = pts[i], pts[i + 1]; u = (t - a) / (b - a)
    sign = (-1 if i % 2 else 1) if plan['alt'] else 1
    sag = plan['amp'] * math.sin(math.pi * u) * sign
    k = max(1, round((b - a) * plan['length'] / 12)); wind = 2.7 * math.sin(math.pi * k * u) * (1 if i % 2 == 0 else -1) * (0.55 + .45 * math.sin(math.pi * u))
    return sag, wind

def draw_railing(cv, plan, base, axis, tmin, tmax, post_ids, h=19, ropeA=-13, ropeC=-5, with_decor=True, outward=1):
    """base(t)->(x,y) on the ground line; axis 'x' rails run left-right (wobble in y), 'y' run up-down (wobble in x)."""
    def P(t, off, wob):
        x, y = base(t); return (x + wob, y + off) if axis == 'y' else (x, y + off + wob)
    ts = np.linspace(tmin, tmax, max(4, int((tmax - tmin) * plan['length'] / 2.5)))
    prof = [offset_profile(plan, t) for t in ts]
    pA = [P(t, ropeA, s) for t, (s, w) in zip(ts, prof)]
    pB = [P(t, ropeA, s + w) for t, (s, w) in zip(ts, prof)]
    pC = [P(t, ropeC, s * .6) for t, (s, w) in zip(ts, prof)]
    stroke(cv, pC, 1.35, 1.35, twist=False)
    stroke(cv, pB, 1.35, 1.35, twist=False)
    stroke(cv, pA, 2.1, 2.1)
    # the twining strand passes in front of the thick one where its offset is on the visible side
    seg = []
    for p, (s, w) in zip(pB, prof):
        if w > .35: seg.append(p)
        else:
            if len(seg) > 2: stroke(cv, seg, 1.35, 1.35, twist=False)
            seg = []
    if len(seg) > 2: stroke(cv, seg, 1.35, 1.35, twist=False)
    # posts: thick living stems with a little curl
    for pi in post_ids:
        t = plan['post_t'][pi]; bx, by = base(t); wb = 1.4 * (1 if pi % 2 else -1)
        stroke(cv, [(bx, by + 2), (bx + wb * .4, by - h * .3), (bx + wb, by - h * .62), (bx - wb * .3, by - h)], 3.1, 2.2)
        leaf(cv, bx - wb * .3 - .5, by - h + .5, -2.35, 6.5, 2.2); leaf(cv, bx - wb * .3 + .5, by - h + .5, -.8, 6.5, 2.2)
    if with_decor:
        for dcr in plan['decor']:
            t = dcr['t']
            if not (tmin + .015 <= t <= tmax - .015): continue
            s, w = offset_profile(plan, t)
            off = ropeC if dcr['on'] == 'C' else ropeA; x, y = P(t, off, s * (.6 if dcr['on'] == 'C' else 1) + (w if dcr['on'] == 'A' and dcr['kind'] == 'leaf' else 0))
            if dcr['kind'] == 'leaf':
                ang = -math.pi / 2 + dcr['up'] * dcr['ang'] if axis == 'x' else math.atan2(-.5, outward) + dcr['up'] * (dcr['ang'] - .15)
                leaf(cv, x, y, ang, dcr['L'], dcr['w'])
            else: blossom(cv, x, y - 1, dcr['s'], dcr['rot'])

# ======== bridges ========

def planks_layer(cv, x0, x1, ytop, ybot, seed, face=3, widths=(8, 9, 10), arch_lev=True):
    """Boards running up and down. Returns the list of (xa, xb, top, bot)."""
    R = np.random.default_rng(seed); x = x0; pl = []
    while x < x1:
        w = int(R.choice(widths));
        if x + w > x1 - 6: w = x1 - x
        pl.append([x, x + w]); x += w
    n = len(pl); m = np.zeros((cv.H, cv.W), bool); info = []
    for i, (a, b) in enumerate(pl):
        xc = (a + b) / 2; t = round(ytop(xc)) + int(R.choice([0, 0, 0, 1, -1])); bt = round(ybot(xc)) + int(R.choice([0, 0, 0, 1, -1]))
        e = 2 if i in (0, n - 1) else 1 if i in (1, n - 2) else 0
        t += e; bt -= e; info.append((a, b, t, bt, float(R.uniform(.44, .70))))
    for i, (a, b, t, bt, lv) in enumerate(info):   # the gap column joins the lower of the two neighbours so the outline is clean
        m[t:bt + face, a:b] = True
        if i + 1 < n:
            t2, b2 = info[i + 1][2], info[i + 1][3]; m[max(t, t2):min(bt, b2) + face, b - 1] = True
    solid(cv, m, WOOD, WL, .5)
    for i, (a, b, t, bt, lv) in enumerate(info):
        gap = b - 1 if i + 1 < n else None
        for x in range(a, b):
            for y in range(t, bt + face):
                if y < 0 or y >= cv.H: continue
                l = lv
                if x == a: l += .17
                if y == t: l += .10
                if y >= bt: l = lv - .22 - .04 * (y - bt) + (.08 if x == a else 0)
                elif y == bt - 1: l -= .08
                if x == b - 2 and b - a > 4: l -= .10
                if x == gap and i + 1 < n and y < bt: l = 0.0
                cv.d[y, x] = [*WOOD[int(np.clip(l * 6, 0, 5))], 255]
        # grain: faint darker lines along the board with breaks
        for gx in R.choice(range(a + 1, b - 2), size=min(2, max(0, b - a - 3)), replace=False) if b - a > 4 else []:
            y = t + 1 + int(R.integers(0, 4))
            while y < bt - 2:
                run = int(R.integers(4, 12))
                for yy in range(y, min(bt - 1, y + run)): cv.d[yy, gx] = [*WOOD[max(1, int(np.clip((lv - .13) * 6, 0, 5)))], 255]
                y += run + int(R.integers(3, 8))
    return info

def beam(cv, xa, xb, ytop_of_x, thick, seed):
    R = np.random.default_rng(seed); m = np.zeros((cv.H, cv.W), bool)
    for x in range(xa, xb + 1):
        e = max(0, 3 - min(x - xa, xb - x)); e = [0, 1, 1, 2][min(3, e)] if e else 0
        t = ytop_of_x(x); m[t + e:t + thick - e, x] = True
    lev = np.zeros((cv.H, cv.W))
    for x in range(xa, xb + 1):
        t = ytop_of_x(x)
        for k in range(thick):
            lev[t + k, x] = .82 - .62 * k / (thick - 1) + (.06 if k == 0 else 0)
    solid(cv, m, WOOD, WL, lev)
    for r in (2, 4):   # a couple of long grain lines
        x = xa + 2
        while x < xb - 3:
            run = int(R.integers(8, 24))
            for xx in range(x, min(xb - 2, x + run)):
                y = ytop_of_x(xx) + r
                if m[y, xx]: cv.d[y, xx] = [*WOOD[max(1, int(lev[y, xx] * 6) - 1)], 255]
            x += run + int(R.integers(5, 14))
    return m

def post(cv, cx, ytop_, ybot_, w=6, seed=0):
    R = np.random.default_rng(seed); m = np.zeros((cv.H, cv.W), bool)
    for x in range(cx - w // 2, cx + w // 2 + 1):
        edge = abs(x - cx) == w // 2; m[ytop_:ybot_ - (1 if edge else 0), x] = True
    lev = np.zeros((cv.H, cv.W))
    for x in range(cx - w // 2, cx + w // 2 + 1):
        for y in range(ytop_, ybot_):
            l = .66 - .6 * (x - (cx - w // 2)) / w + .08; lev[y, x] = l - (.16 if y > ybot_ - 4 else 0)
    solid(cv, m, WOOD, WL, lev)
    gx = cx - 1 + int(R.integers(0, 2)); cv.d[ytop_ + 4:ybot_ - 5, gx] = [*WOOD[2], 255]

def build_across():
    W, H = 184, 128; back = Cv(W, H); front = Cv(W, H)
    arch = lambda x: 5.4 * (1 - ((x - 91.5) / 91) ** 2)
    ytop = lambda x: 31 - arch(x); ybot = lambda x: ytop(x) + 72
    bx = lambda t: (int(round(22 + 140 * t)), int(round(ytop(22 + 140 * t))) + 1)     # far base line
    fx = lambda t: (int(round(22 + 140 * t)), int(round(ybot(22 + 140 * t))) - 1)     # near base line
    post_t = [0, .22, .47, .73, 1.0]
    pf = make_plan(11, post_t, 140, 6, 10, alt=True, amp=1.8); pn = make_plan(27, post_t, 140, 6, 10, alt=True, amp=1.8)
    draw_railing(back, pf, bx, 'x', 0, 1, range(5), h=19)
    for x in (34, 62, 92, 122, 150): post(back, x, int(ybot(x)) + 8, int(ybot(x)) + 22 + (x * 7) % 3, 6, x)
    planks_layer(back, 3, 181, lambda x: int(round(ytop(x))), lambda x: int(round(ybot(x))), 5)
    beam(back, 2, 181, lambda x: int(round(ybot(x))) + 3, 9, 9)
    draw_railing(front, pn, fx, 'x', 0, 1, range(5), h=19)
    return back, front

def curb(cv, xa, xb, ya, yb):
    """A log lying along one side of the updown bridge, round at both ends, lit from the left."""
    m = np.zeros((cv.H, cv.W), bool); lev = np.zeros((cv.H, cv.W)); wd = xb - xa
    for y in range(ya, yb + 1):
        e = max(0, 3 - min(y - ya, yb - y)); e = [0, 1, 1, 2][min(3, e)] if e else 0
        m[y, xa + e:xb + 1 - e] = True
        for x in range(xa, xb + 1): lev[y, x] = .84 - .66 * (x - xa) / wd + (.06 if x == xa else 0)
    solid(cv, m, WOOD, WL, lev)
    for gx in (xa + 2, xb - 2):
        y = ya + 4
        while y < yb - 5:
            run = 8 + (y * 3) % 9
            for yy in range(y, min(yb - 3, y + run)): cv.d[yy, gx] = [*WOOD[max(1, int(lev[yy, gx] * 6) - 1)], 255]
            y += run + 6 + (y * 5) % 7

def hplanks(cv, xa, xb, ya, yb, seed, face=5):
    R = np.random.default_rng(seed); y = ya; rows = []
    while y < yb:
        h = int(R.choice((8, 9, 10)))
        if y + h > yb - 6: h = yb - y
        rows.append((y, y + h)); y += h
    n = len(rows); info = []; m = np.zeros((cv.H, cv.W), bool)
    for i, (a, b) in enumerate(rows):
        l = xa + int(R.choice([0, 0, 1, -1])); r = xb + int(R.choice([0, 0, 1, -1])); info.append((a, b, l, r, float(R.uniform(.46, .70))))
    for i, (a, b, l, r, lv) in enumerate(info):
        m[a:b, l:r + 1] = True
        if i + 1 < n: m[b - 1, max(l, info[i + 1][2]):min(r, info[i + 1][3]) + 1] = True
    # the near end shows the board ends
    a, b, l, r, lv = info[-1]; m[b:b + face, l:r + 1] = True
    solid(cv, m, WOOD, WL, .5)
    for i, (a, b, l, r, lv) in enumerate(info):
        hump = .05 if (a + b) / 2 < (ya + yb) / 2 else -.04
        for y in range(a, b):
            for x in range(l, r + 1):
                q = lv + hump
                if y == a: q += .11
                if x == l: q += .07
                if y == b - 2: q -= .09
                if y == b - 1 and i + 1 < n: q = 0.0
                if x == r: q -= .08
                cv.d[y, x] = [*WOOD[int(np.clip(q * 6, 0, 5))], 255]
        for gy in R.choice(range(a + 2, b - 2), size=2, replace=False):
            x = l + 2 + int(R.integers(0, 8))
            while x < r - 2:
                run = int(R.integers(6, 16))
                for xx in range(x, min(r - 1, x + run)): cv.d[gy, xx] = [*WOOD[max(1, int(np.clip((lv + hump - .13) * 6, 0, 5)))], 255]
                x += run + int(R.integers(4, 10))
    a, b, l, r, lv = info[-1]
    for y in range(b, b + face):
        for x in range(l, r + 1):
            q = .34 - .05 * (y - b) + (.06 if x % 9 == 0 else 0); cv.d[y, x] = [*WOOD[int(np.clip(q * 6, 0, 5))], 255]
        for x in range(l + 8, r, 9): cv.d[y, x] = [*WOOD[0], 255]
    return info

def build_updown():
    W, H = 104, 176; back = Cv(W, H); front = Cv(W, H)
    y0, y1 = 22, 166
    lx, rx = 11, 93
    plan_l = make_plan(31, [0, .2, .4, .6, .8, 1.0], 132, 6, 11, alt=True, amp=2.0); plan_r = make_plan(47, [0, .2, .4, .6, .8, 1.0], 132, 6, 11, alt=True, amp=2.0)
    bl = lambda t: (lx, int(round(30 + 132 * t))); br = lambda t: (rx, int(round(30 + 132 * t)))
    hplanks(back, 14, 90, y0, y1, 8)
    curb(back, lx - 3, lx + 4, y0 - 1, y1 + 3); curb(back, rx - 3, rx + 4, y0 - 1, y1 + 3)
    for pl, bs, o, lay, ids, t0, t1 in ((plan_l, bl, -1, back, range(5), 0, .8), (plan_r, br, 1, back, range(5), 0, .8),
                                        (plan_l, bl, -1, front, range(4, 6), .8, 1), (plan_r, br, 1, front, range(4, 6), .8, 1)):
        draw_railing(lay, pl, bs, 'y', t0, t1, ids, h=19, outward=o)
    return back, front

# ======== gate ========

GW, GH = 190, 150; CX = 94.5
def mirror(pts): return [(2 * CX - x, y) for x, y in pts]
CTR = [(37, 150), (35, 126), (35, 98), (39, 70), (49, 48), (67, 34), (85, 29), (96, 28)]
def strands():
    """Each post is two living trunks winding round each other; returns paths for the left post (strand a, strand b, radii) and for each a 'front' flag."""
    D = dense(CTR, 1.0); L = np.r_[0, np.cumsum(np.hypot(*np.diff(D, axis=0).T))]; T = np.gradient(D, axis=0); T /= np.hypot(*T.T)[:, None]
    s = L / L[-1]; amp = 6.2 * np.clip(s / .12, 0, 1) ** 1 * np.clip((1 - s) / .16, 0, 1) ** .8 * (1 - .25 * s)
    ph = L / 46.0 * 2 * math.pi + .5; off = amp * np.sin(ph)
    nrm = np.c_[-T[:, 1], T[:, 0]]; A = D + nrm * off[:, None]; B = D - nrm * off[:, None]
    rad = np.interp(s, [0, .25, .55, .8, 1], [9.2, 8.2, 7.6, 7.0, 6.6])
    return A, B, rad, np.cos(ph), s
def draw_post(cv, side, cracks=True, seed=0):
    A, B, rad, cs, s = strands()
    if side < 0:
        A = np.c_[2 * CX - A[:, 0], A[:, 1]]; B = np.c_[2 * CX - B[:, 0], B[:, 1]]
    step = 2
    def st(P, idx): 
        pts = P[idx]; r = rad[idx]; stroke(cv, [tuple(p) for p in pts], [float(q) for q in r[::max(1, len(r) // 12)]] if len(r) > 12 else [float(q) for q in r], dl=-.11, cracks=0)
    idx = np.arange(0, len(A), step); idx = np.r_[idx, len(A) - 1]
    st(B, idx); st(A, idx)
    # strand B comes to the front where its phase is positive
    seg = []
    for i in idx:
        if cs[i] < -.08 and .05 < s[i] < .9: seg.append(i)
        else:
            if len(seg) > 4: st(B, np.array(seg))
            seg = []
    if len(seg) > 4: st(B, np.array(seg))

def trunk_mask():
    sc = Cv(GW, GH)
    for sd in (1, -1): draw_post(sc, sd)
    return sc.d[..., 3] > 0

def build_gate():
    cv = Cv(GW, GH); R = np.random.default_rng(5); glow = []
    tm = trunk_mask(); tm_d = N.binary_dilation(tm, iterations=2)
    free = ~tm_d; free[142:, :] = False; lab, _ = N.label(free); op = lab == lab[100, 95]
    door = N.binary_dilation(op, iterations=3) & (cv.yy <= 141) & (cv.xx > 25) & (cv.xx < 165) & (cv.yy > 18)
    solid(cv, door, WOOD, WL, .5)
    xs = np.where(door.any(0))[0]; x0, x1 = xs.min(), xs.max(); seam = 94; bw = 9; tones = {}
    idxf = lambda x: (x - x0) // bw if x < seam else (x - seam - 2) // bw + 100
    for x in range(x0, x1 + 1): tones.setdefault(idxf(x), float(R.uniform(.44, .66)))
    for x in range(x0, x1 + 1):
        ys = np.where(door[:, x])[0]; ec = (x - x0) % bw if x < seam else (x - seam - 2) % bw
        for y in ys:
            q = tones[idxf(x)] + .14 * (1 - (y - ys.min()) / max(1, ys.max() - ys.min())) - .06
            if ec == 0: q += .13
            if ec == bw - 1 and x != seam - 1: q = 0.0
            if ec == bw - 2: q -= .08
            if x == seam: q = 0.0
            if x == seam + 1: q = .22
            cv.d[y, x] = [*WOOD[int(np.clip(q * 6, 0, 5))], 255]
    for x in range(x0 + 1, x1):
        if R.random() < .5 and x not in (seam, seam + 1):
            ys = np.where(door[:, x])[0]; y = ys.min() + 6 + int(R.integers(0, 12))
            while y < ys.max() - 8:
                run = int(R.integers(5, 14))
                for yy in range(y, min(ys.max() - 7, y + run)):
                    c = cv.d[yy, x, :3]
                    if lum(c.astype(float)) > 70: cv.d[yy, x, :3] = WOOD[max(1, int(np.argmin([np.abs(c - w).sum() for w in WOOD])) - 1)]
                y += run + int(R.integers(6, 18))
    # carved heart shaped leaf split by the seam
    s = 24.0; cx, cy = 95.5, 84
    u = (cv.xx - cx) / s; v = -(cv.yy - cy) / s; hm = ((u * u + v * v - 1) ** 3 - u * u * v ** 3 <= 0) & door
    ring = N.binary_dilation(hm) & ~hm & door; cv.d[ring] = [*WOOD[1], 255]
    ul = hm & ~np.roll(np.roll(hm, 1, 0), 1, 1); lr = hm & ~np.roll(np.roll(hm, -1, 0), -1, 1)
    lev = .76 - .10 * ((cv.xx - cx) / (1.2 * s)) - .08 * ((cv.yy - cy) / s)
    cv.d[hm] = np.c_[np.array(WOOD)[np.clip((lev * 6).astype(int), 0, 5)][hm], np.full(hm.sum(), 255)]
    cv.d[ul & hm] = [*WOOD[2], 255]; cv.d[lr & hm] = [*WOOD[5], 255]
    def line(p, q, col):
        n = int(max(abs(q[0] - p[0]), abs(q[1] - p[1]))) * 2 + 1
        for k in range(n + 1):
            x = int(round(p[0] + (q[0] - p[0]) * k / n)); y = int(round(p[1] + (q[1] - p[1]) * k / n))
            if hm[y, x] and not ul[y, x]: cv.d[y, x] = [*col, 255]
    for k, yv in enumerate((104, 95, 86, 77, 69)):
        for sg in (-1, 1):
            line((95.5 + sg * .4, yv), (95.5 + sg * (9 + 3.2 * k * (1 if k < 4 else .6)), yv - 6 - 3 * (k > 2)), WOOD[2])
    for y in np.where(door[:, seam])[0]:
        cv.d[y, seam] = [*WOOD[0], 255]; cv.d[y, seam + 1] = [*WOOD[2 if hm[y, seam + 1] else 1], 255]
    # hinges: small black iron plates with two rivets, placed on the visible door edge next to each post
    vis = door & ~tm
    for hyy in (72, 118):
        xl = max(int(np.where(vis[y])[0].min()) for y in range(hyy - 2, hyy + 3)) + 1; xr = min(int(np.where(vis[y])[0].max()) for y in range(hyy - 2, hyy + 3)) - 1
        for hxx, sg in ((xl, 1), (xr, -1)):
            pm = ((cv.xx >= hxx) & (cv.xx <= hxx + 7)) if sg == 1 else ((cv.xx >= hxx - 7) & (cv.xx <= hxx))
            pm = pm & (cv.yy >= hyy - 2) & (cv.yy <= hyy + 2); lv = .8 - .5 * (cv.yy - (hyy - 2)) / 4.0
            solid(cv, pm, IRON, IL, lv); cv.d[hyy, hxx + sg * 1] = [*IRON[2], 255]; cv.d[hyy, hxx + sg * 5] = [*IRON[2], 255]
    # ---- the living posts ----
    for sd in (1, -1): draw_post(cv, sd)
    A, B, rad, cs, sfrac = strands(); D = dense(CTR, 1.0)
    def on_post(sv, side, out=1.0):
        i = int(np.clip(sv * (len(D) - 1), 0, len(D) - 1)); p = D[i]; c = np.array([94.5, 112.0]); n = p - c; n /= np.hypot(*n)
        q = p + n * (rad[i] + 4.2) * out
        if side < 0: q = np.array([2 * CX - q[0], q[1]]); n = np.array([-n[0], n[1]])
        return q, n
    # moss creeping up the feet of the posts, only on pixels well inside the silhouette
    al = cv.d[..., 3] > 0; inside = N.binary_erosion(al, iterations=2)
    nz = N.gaussian_filter(R.normal(size=(GH, GW)), 1.6); nz = (nz - nz.mean()) / nz.std()
    mm = inside & ~door & (np.abs(cv.xx - 94.5) > 34) & (cv.yy > 112 + 5 * nz) & (nz > .45 - (cv.yy - 112) * .006)
    gi = np.clip(((.62 - .30 * (cv.xx % 1) + .28 * nz.clip(-1, 1) * .5 - .18 * (cv.yy - 100) / 50) * 5).astype(int), 0, 4)
    cv.d[mm] = np.c_[np.array(GR)[gi][mm], np.full(mm.sum(), 255)]
    # roots at the feet
    for pts in ([(24, 141), (14, 145), (6, 148)], [(47, 142), (58, 146), (66, 148)]):
        stroke(cv, pts, 4.2, 2.0, dl=-.1); stroke(cv, mirror(pts), 4.2, 2.0, dl=-.1)
    # leaves and blossoms along the arch, and a few low down
    glowm = np.zeros((GH, GW), bool); items = []
    Rc = np.random.default_rng(9)
    for side in (1, -1):
        for sv, nb, gl in ((.30, 1, 0), (.40, 2, 0), (.50, 2, 1), (.60, 2, 0), (.68, 3, 1), (.77, 2, 0), (.85, 3, 1), (.92, 2, 0), (.985, 3, 1)):
            q, n = on_post(sv, side, .92 if sv < .9 else .72); base = math.atan2(n[1], n[0])
            for j in range(nb + 1):
                a = base + (j - nb / 2) * .75 + Rc.uniform(-.2, .2)
                leaf(cv, q[0] - n[0] * 3, q[1] - n[1] * 3, a, Rc.uniform(8, 11.5), Rc.uniform(3.0, 3.8))
            if sv in (.50, .68, .85, .985) or (sv == .4 and side == 1):
                items.append((q + n * 2.0 + np.array([-n[1], n[0]]) * Rc.choice([-3, 3]), gl))
    for q, gl in items:
        m0 = np.zeros((GH, GW), bool); blossom(cv, q[0], q[1], Rc.choice([1.1, 1.3]), Rc.uniform(0, 1), glowmask=m0)
        items_fill = m0 & (cv.d[..., 0] > 150); 
        if gl: glowm |= items_fill
    # two small lantern buds on twigs, one on each post
    buds = np.zeros((GH, GW), bool)
    for side, (tx, ty) in ((1, (22, 90)), (-1, (167, 90))):
        sg = -1 if side == 1 else 1
        stroke(cv, [(tx - sg * 3, ty), (tx + sg * 6, ty - 2), (tx + sg * 9, ty + 1)], 1.5, 1.1, twist=False)
        bx, by = tx + sg * 9, ty + 7
        u = (cv.xx - bx) / 3.6; v = (cv.yy - by) / 5.0; bm = (u * u + (v * (1 + .22 * np.clip(v, -1, 0))) ** 2 <= 1) & (cv.yy >= by - 3.5)
        q = np.hypot((cv.xx - bx + 1) / 3.6, (cv.yy - by + 1) / 5.0); solid(cv, bm, GOLD, GOL, 1.0 - .55 * q); buds |= bm
        for dx in (-1, 1): leaf(cv, bx + dx * .5, by - 4.0, -math.pi / 2 + dx * .85, 4.5, 1.7)
        hl = bm & (np.abs(cv.xx - (bx - 1)) < .6) & (cv.yy > by - 3) & (cv.yy < by + 1); cv.d[hl] = [*GOLD[4], 255]
    # mossy stones at the feet and a threshold slab
    slab = (((cv.xx - 94.5) / 33) ** 2 + ((cv.yy - 144.5) / 4.6) ** 2 <= 1); solid(cv, slab, ST, SL, .62 - .35 * (cv.yy - 140) / 9.0)
    stones = [(14, 143, 8.5, 5.5, 1), (28, 145, 9, 5, 0), (44, 142, 8, 5, 1), (56, 146, 7, 4, 0), (7, 147, 5, 3, 0), (40, 147, 6, 3, 0),
              (175, 143, 8.5, 5.5, 0), (161, 145, 9, 5, 1), (146, 142.5, 8, 5, 0), (133, 146, 7, 4, 1), (183, 147, 5, 3, 0), (149, 147, 6, 3, 0),
              (78, 146.5, 5.5, 3, 0), (96, 147, 7, 3, 1), (112, 146.5, 5, 3, 0)]
    for cxs, cys, rx, ry, ms in sorted(stones, key=lambda t: t[1]): stone(cv, cxs, cys, rx, ry, bool(ms))
    row = cv.d[GH - 1, :, 3] > 0; cv.d[GH - 1, row, :3] = (cv.d[GH - 2, row, :3] * .45).astype(np.uint8)   # the bottom edge of the picture gets its own outline row
    glow = cv.d.copy(); glow[...] = 0; gm = glowm | buds; glow[gm & (cv.d[..., 3] > 0) & (lum(cv.d[..., :3].astype(float)) > 105)] = cv.d[gm & (cv.d[..., 3] > 0) & (lum(cv.d[..., :3].astype(float)) > 105)]
    return cv, glow

# ======== main ========
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE + '/'
def over(bg, *layers, at=(0, 0)):
    for l in layers: bg.alpha_composite(Image.fromarray(l) if isinstance(l, np.ndarray) else l, at)
    return bg
def main():
    a_back, a_front = build_across(); u_back, u_front = build_updown(); gate, gate_glow = build_gate()
    files = {'bridge-across': a_back.d, 'bridge-across-front': a_front.d, 'bridge-updown': u_back.d, 'bridge-updown-front': u_front.d, 'valley-gate': gate.d}
    ok = True
    for n, d in files.items():
        fixed = fix_edges(d)
        if fixed: print('   safety net darkened', fixed, 'edge pixels in', n)
        Image.fromarray(d).save(OUT + n + '.png'); ok &= check(d, n)
    Image.fromarray(gate_glow).save(OUT + 'valley-gate-glow.png'); print('valley-gate-glow            ', gate_glow.shape[1], 'x', gate_glow.shape[0], '(glow layer, no outline rule)')
    print('ALL OUTLINE CHECKS PASS' if ok else 'OUTLINE CHECK FAILED')
    fae = Image.open('/home/claude/afterglow-cozy/art/faerie-1/front.png').convert('RGBA')
    # preview 1: across, flat water strip 135 wide between grass banks
    p = Image.new('RGBA', (184 + 40, 128 + 20), '#8fb851'); ox, oy = 20, 10
    for x in range(ox + 24, ox + 24 + 135):
        for y in range(p.height): p.putpixel((x, y), (0x45, 0xad, 0xbf, 255))
    over(p, a_back.d, at=(ox, oy)); p.alpha_composite(fae, (ox + 70, oy + 92 - 54)); p.alpha_composite(fae, (ox + 125, oy + 75 - 54)); over(p, a_front.d, at=(ox, oy)); p.resize((p.width * 4, p.height * 4), 0).save(OUT + 'preview-across.png')
    # preview 2: updown pasted on the real river picture
    r = Image.open(OUT + 'river.png').convert('RGBA'); bx, by = 230 - 52, 250 - 88
    over(r, u_back.d, at=(bx, by)); r.alpha_composite(fae, (bx + 31, by + 110 - 54)); r.alpha_composite(fae, (bx + 40, by + 146 - 54)); over(r, u_front.d, at=(bx, by))
    r.crop((bx - 40, by - 10, bx + 144, by + 186)).resize((184 * 4, 196 * 4), 0).save(OUT + 'preview-updown.png')
    # the 5x views on the grass colour
    for n, d in list(files.items()) + [('valley-gate-glow', gate_glow)]:
        im = Image.fromarray(d); bgc = '#8fb56a' if 'glow' not in n else '#2a1236'; b = Image.new('RGBA', im.size, bgc); b.alpha_composite(im); b.resize((im.width * 5, im.height * 5), 0).save('/tmp/view-' + n + '.png')
    # sheet at 3x: each piece next to its front or glow partner
    cells = [('bridge-across', 'bridge-across-front'), ('bridge-updown', 'bridge-updown-front'), ('valley-gate', 'valley-gate-glow')]
    sw = 3 * (184 + 12 + 184 + 20 + 104 + 12 + 104 + 20 + 190 + 12 + 190 + 10); sh = 3 * 190
    sheet = Image.new('RGBA', (sw, sh), '#8fb56a'); x = 3 * 5
    for a, b in cells:
        for n in (a, b):
            im = Image.open(OUT + n + '.png').convert('RGBA'); bgim = Image.new('RGBA', im.size, '#8fb56a' if 'glow' not in n else '#2a1236'); bgim.alpha_composite(im)
            bgim = bgim.resize((im.width * 3, im.height * 3), 0); sheet.paste(bgim, (x, 3 * 5)); x += bgim.width + 3 * 12
        x += 3 * 8
    sheet.crop((0, 0, x, 3 * 5 + 3 * 182)).convert('RGB').save(OUT + 'sheet.png')
if __name__ == '__main__': main()
