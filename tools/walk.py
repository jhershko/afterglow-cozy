#!/usr/bin/env python3
"""Afterglow walk cycles, third version: calm body, clear feet and arms.

Usage:  python3 walk.py <repo path> <output folder> [version 2 folder]

Head and torso are the finished art, moved as one solid piece (1 px dip after
each landing).  Side legs and shoes are version 2's.  Front and back legs slide
the finished shoes straight up under their own hip.  Arms are the finished arms
with rows added or taken out.  Only colours of the same sprite are used.
Frame 0 = the near (or screen left) foot lands; frame 4 = the other foot lands.
"""
import sys, os, json, math
from collections import Counter
import numpy as np
from PIL import Image

# ------------------------------------------------------------------ tunables
FRAMES, FW, FH, GROUND = 8, 64, 80, 75
SECONDS_PER_LOOP = 0.72
GROUND_PER_LOOP = 28                  # 4 * side view foot reach
DIP = [0, 1, 1, 0] * 2                # side: head + torso together (+ = down)
DIP_FB = [1, 1, 0, 0] * 2             # front/back: low as the foot lands, up as the legs pass
SOFT_ENDS = True                      # hair ends and hems follow the dip one frame late
LIFT = [0, 0, 0, 0, 1, 2, 3, 2]       # front/back: foot height by leg phase
SWING = [2, 1, 0, -1, -2, -1, 0, 1]   # arm pose by frame, + = hand forward
ARM_DOWN = {2: 2, 1: 1, 0: 0, -1: -1, -2: -1}   # front/back: pixels the hand drops (+) or rises (-)
ARM_IN   = {2: 1, 1: 1, 0: 0, -1: 0, -2: 0}     # front/back: pixels the hand moves toward the body
# side legs, approved in version 2: leave alone.  LEG_BOB only shapes the hidden hip.
LEG_BOB = [0, 1, 0, -1] * 2
# side view foot path by leg phase: (x from hip, lift, shoe pose, knee forward)
STEP = [(7, 0, 'strike', 0), (4, 0, 'flat', 1), (0, 0, 'flat', 0), (-3, 0, 'flat', 0),
        (-7, 0, 'toeoff', 0), (-7, 2, 'toeoff', 1), (-6, 3, 'toeoff', 3), (5, 2, 'strike', 2)]

S = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
def rnd(v): return int(math.floor(abs(v) + 0.5)) * (1 if v >= 0 else -1)
def wave(i, delay=0, per=8): return math.sin(2 * math.pi * (i - delay) / per)

# ------------------------------------------------------------------ sprites
class Sprite:
    """cells: {(x, y): letter}; letters run from the most used colour down."""
    def __init__(s, repo, f, v):
        im = Image.open(os.path.join(repo, 'art', f, v + '.png')).convert('RGBA')
        s.w, s.h = im.size
        px = im.load()
        cn = Counter(px[i, j] for i in range(s.w) for j in range(s.h) if px[i, j][3])
        s.key = {k: S[n] for n, (k, _) in enumerate(cn.most_common())}
        s.rgb = {c: k for k, c in s.key.items()}
        s.cells = {(i, j): s.key[px[i, j]] for i in range(s.w) for j in range(s.h) if px[i, j][3]}
        s.x0, s.y0 = 32 - s.w // 2, GROUND - s.h + 1
    def pick(s, test): return {p: c for p, c in s.cells.items() if test(p[0], p[1], c)}
    def image(s, cells):
        a = np.zeros((FH, FW, 4), np.uint8)
        for (x, y), c in cells.items():
            X, Y = x + s.x0, y + s.y0
            if 0 <= X < FW and 0 <= Y < FH: a[Y, X] = s.rgb[c]
        return a

def put(dst, src, dx=0, dy=0):
    for (x, y), c in src.items(): dst[(x + dx, y + dy)] = c

def patch(d, y, x, text):
    """Write a row of letters; '.' skips, '-' erases."""
    for k, c in enumerate(text):
        if c == '-': d.pop((x + k, y), None)
        elif c != '.': d[(x + k, y)] = c

def lag(layer, row, top, tip):
    """Rows above `row` move by top, the rest by tip (soft ends arrive one frame late)."""
    out = {}
    for (x, y), c in sorted(layer.items(), key=lambda q: q[0][1]):
        if y < row: out[(x, y + top)] = c
    for y0 in range(row + top, row + tip):                    # one repeated row when stretched
        for (x, y), c in layer.items():
            if y == row: out[(x, y0)] = c
    low = {(x, y + tip): c for (x, y), c in layer.items() if y >= row}
    gone = {y for _, y in low}
    out = {p: c for p, c in out.items() if p[1] not in gone}
    out.update(low)
    return out

def recolor(layer, m): return {p: m.get(c, c) for p, c in layer.items()}

def stack(rows, centers, y):
    """rows: (letters, index of the middle); each row is placed on its centre."""
    out = {}
    for k, ((t, m), cx) in enumerate(zip(rows, centers)):
        for j, c in enumerate(t):
            if c != '.': out[(cx - m + j, y + k)] = c
    return out

# ------------------------------------------------------------------ side legs
# o dark back, p main, h light, f outline; '*' marks nothing. ankle = column 3
SHOES = {
 'flat':   ['.fopof....', '.fopppff..', 'foopphhpf.', 'foooppppof', '.ffffffff.'],
 'strike': ['.fopof....', '.fopppfff.', 'fooppphhpf', 'foooppppf.', '.ffffff...'],
 'toeoff': ['.ffff.....', 'foopff....', 'foopppff..', '.foopphpf.', '..foooppf.', '...fffff..'],
}
def polyline(pts):
    out = []
    for (ax, ay), (bx, by) in zip(pts, pts[1:]):
        n = max(1, int(max(abs(bx - ax), abs(by - ay)) * 2))
        out += [(ax + (bx - ax) * k / n, ay + (by - ay) * k / n) for k in range(n + 1)]
    return out

def limb(pts, half, line, paint):
    """Thick line of (2*half+1) px with a one pixel outline."""
    sk = set()
    for x, y in polyline(pts):
        X, Y = rnd(x), rnd(y)
        for ax in range(-half, half + 1):
            for ay in range(-half, half + 1): sk.add((X + ax, Y + ay))
    out = {}
    for x, y in sk:
        for n in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + n[0], y + n[1])
            if p not in sk: out[p] = line
    for x, y in sk: out[(x, y)] = paint(x, y, sk)
    return out

def side_leg(cfg, phase, hip_x, bob):
    fx, lift, pose, kn = STEP[phase]
    sole = cfg['sole'] - lift
    shoe = SHOES[pose]
    top = sole - len(shoe) + 1
    ax = hip_x + fx
    hip = (hip_x, cfg['hip'] + bob)
    ankle = (ax - (1 if pose == 'toeoff' else 0), top - 1)
    knee = ((hip[0] + ankle[0]) / 2 + kn, (hip[1] + ankle[1]) / 2 + (1 if kn > 1 else 0))
    hem = cfg['hem'] + bob
    leg = limb([hip, knee, ankle], 1, cfg['line'],
               lambda x, y, s: cfg['shade'] if (y <= hem + 1 and 'shorts' not in cfg) or (x + 1, y) not in s else cfg['skin'])
    if 'shorts' in cfg:
        c0, c1, ln = cfg['shorts']
        k = (hip[0] + (ankle[0] - hip[0]) * .42 + kn * .6, hem - 3 - (1 if lift > 2 else 0))
        put(leg, limb([(hip[0], hip[1] - 1), k], 2, ln,
                      lambda x, y, s: c1 if (x - 2, y) not in s or (x + 1, y) not in s or (x, y + 1) not in s else c0))
    for j, r in enumerate(shoe):
        for k, c in enumerate(r):
            if c != '.': leg[(ax - 3 + k, top + j)] = cfg['shoe'][c]
    return leg

# ------------------------------------------------------------------ side views
# Arm rows from shoulder to hand as (letters, middle); centres by pose (+ = hand forward)
def her_arm(pose, far=False):
    rows = [('ghhhg', 2), ('ghbbg', 2)] + [('gbbbg', 2)] * 5 + [('elelele', 3), ('emelmle', 3)] \
         + [('gbbbg', 2), ('gbbhg', 2), ('.ggg.', 2)]
    near = { 2: [11, 11, 11, 11, 12, 12, 12, 13, 13, 13, 13, 13],
             1: [11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12, 12],
             0: [11, 11, 11, 10, 10, 10, 10, 10, 10, 10, 10, 10],
            -1: [11, 11, 10, 10, 10, 9, 9, 9, 8, 8, 8, 8],
            -2: [11, 11, 10, 10, 9, 9, 8, 8, 7, 7, 7, 7]}
    fars = { 2: [20, 21, 21, 22, 23, 24, 25, 25, 26, 26, 26],
             1: [20, 21, 21, 22, 22, 23, 24, 24, 25, 25, 25]}
    if far and pose < 1: return {}
    if far: rows.pop(2)                                       # the forward hand rises a little
    return stack(rows, (fars if far else near)[pose], 29)

def his_arm(pose, far=False):
    rows = [('qsssa', 2), ('qsjjja', 2), ('qjjjjsa', 3), ('qsjjjjsa', 4), ('qjjjjsa', 4), ('qjjjjjq', 4),
            ('qsjjjjq', 4), ('.qssaq.', 4), ('aeeea', 2), ('aefea', 2), ('abbia', 2), ('kibik', 2), ('.kkk.', 2)]
    near = { 2: [5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 8, 8],
             1: [5, 5, 5, 5, 5, 5, 6, 6, 6, 6, 7, 7, 7],
             0: [5, 5, 5, 5, 5, 5, 5, 5, 4, 4, 5, 5, 5],
            -1: [5, 5, 5, 5, 5, 5, 5, 4, 3, 3, 3, 3, 3],
            -2: [5, 5, 5, 5, 4, 4, 4, 4, 3, 3, 3, 2, 2]}
    fars = { 2: [18, 18, 18, 19, 19, 20, 20, 20, 20, 21, 22, 23, 23],
             1: [18, 18, 18, 19, 19, 20, 20, 20, 20, 21, 22, 22, 22],
             0: [18, 18, 18, 19, 19, 20, 20, 20, 20, 20, 21, 21, 21],
            -1: [18, 18, 18, 18, 18, 19, 19, 19, 19, 19, 19, 19, 19]}
    fars[-2] = fars[-1]
    return stack(rows, (fars if far else near)[pose], 26)

HER_LEG = dict(sole=53, hip=42, hem=45, line='g', skin='b', shade='h', shoe=dict(f='f', o='o', p='p', h='h'))
HIS_LEG = dict(sole=52, hip=41, hem=45, line='m', skin='b', shade='i', shoe=dict(f='a', o='u', p='h', h='l'),
               shorts=('o', 'f', 'a'))
HER_FAR = dict(b='h', h='p', p='o', o='d', l='m', m='k', g='g')
HIS_FAR = dict(b='i', i='i', h='u', u='d', l='h', j='s', s='q', e='f', o='f', f='a', k='k', m='k')

def her_side(sp):
    L = {}
    L['hair'] = sp.pick(lambda x, y, c: 17 <= y <= 31 and c in 'acdr' and
                        x <= (11 if y < 19 else 12 if y < 22 else 13))
    L['head'] = sp.pick(lambda x, y, c: (y <= 22 or (y == 23 and 15 <= x <= 17) or (y == 24 and 15 <= x <= 16))
                        and (x, y) not in L['hair'])
    b = sp.pick(lambda x, y, c: y <= 45 and (x, y) not in L['hair'] and (x, y) not in L['head'])
    for y in range(19, 23): patch(b, y, 15, 'hhhhg')          # neck continues under the chin
    patch(b, 23, 14, 'ehhh'); patch(b, 24, 15, 'eh')
    for y in range(29, 40):                                   # take the near arm out
        for x in range(0, 14):
            if y < 36 or x < 13: b.pop((x, y), None)
    patch(b, 29, 11, 'eekkkk'); patch(b, 30, 11, 'ekkk'); patch(b, 31, 11, 'ekkk')
    patch(b, 32, 12, 'fff'); patch(b, 33, 12, 'foo'); patch(b, 34, 12, 'foo')
    patch(b, 35, 11, 'ekkkk'); patch(b, 36, 10, 'ekskk'); patch(b, 37, 9, 'ekssks')
    patch(b, 38, 9, 'esssks'); patch(b, 39, 8, 'esssss')
    patch(b, 45, 13, 'iiiiiiiii')
    L['torso'] = {p: c for p, c in b.items() if p[1] < 35}
    L['skirt'] = {p: c for p, c in b.items() if p[1] >= 35}
    L.update(skirt_rows=(35, 45), leg=HER_LEG, far=HER_FAR, far_shoe=dict(o='o'), soft=41, arm=her_arm,
             hips=(16, 16))
    return L

def his_side(sp):
    L = {'hair': {}}
    L['head'] = sp.pick(lambda x, y, c: y <= 20)
    b = sp.pick(lambda x, y, c: 21 <= y <= 42)
    for y in (19, 20): patch(b, y, 9, 'iiiii')
    for y in range(26, 39):                                   # take the near arm out
        for x in range(0, 9):
            if b.get((x, y)) in ('r', 'h', 'u') : continue
            b.pop((x, y), None)
    for y in range(26, 32): patch(b, y, 6, 'aff')
    patch(b, 26, 6, 'aaf'); patch(b, 32, 6, 'aaa'); patch(b, 33, 6, 'ahha')
    patch(b, 34, 6, 'aaa'); patch(b, 35, 6, 'af'); patch(b, 36, 6, 'af')
    patch(b, 37, 5, 'afff'); patch(b, 38, 4, 'affff')
    for x, y in list(b):                                      # the far arm is its own layer
        if 29 <= y <= 36 and x >= (22 if y == 36 else 21): b.pop((x, y))
    for y in range(41, 43):                                   # shorts belong to the legs
        for x in range(0, 25):
            if not (x <= 13 and (y == 41 or 9 <= x)): b.pop((x, y), None)
    patch(b, 41, 14, 'a')
    L['torso'] = {p: c for p, c in b.items() if p[1] < 34}
    L['skirt'] = {p: c for p, c in b.items() if p[1] >= 34}
    L.update(skirt_rows=(34, 42), leg=HIS_LEG, far=HIS_FAR, far_shoe=dict(u='u'), soft=39, arm=his_arm,
             hips=(12, 13))
    return L

def frame_side(L, i):
    c, top, tip = {}, DIP[i], DIP[i - 1] if SOFT_ENDS else DIP[i]
    pose = SWING[i]                                           # near leg leads at 0, so near arm is back
    far_arm = recolor(L['arm'](pose, True), L['far'])
    put(c, far_arm, 0, top)
    legs = {}
    put(legs, recolor(side_leg(L['leg'], (i + 4) % 8, L['hips'][1], LEG_BOB[i]), dict(L['far'], **L['far_shoe'])))
    near = side_leg(L['leg'], i, L['hips'][0], LEG_BOB[i])
    if 'shorts' in L['leg'] and i in (5, 6):                  # his bent rear knee is in shade
        near = recolor(near, {'b': 'i'})
        if i == 6: near[(8, 44)] = 'a'                        # one knee pixel that poked through the shorts
    put(legs, near)
    put(c, legs)
    if L['hair']:
        h = dict(L['hair'])
        for y in range(17, 30):                               # hair goes on under the body
            xs = [x for x, yy in h if yy == y]
            for k in (1, 2, 3): h[(max(xs) + k, y)] = 'c'
        put(c, lag(h, 27, top, tip))
    put(c, lag(L['skirt'], L['soft'], top, tip))
    put(c, L['torso'], 0, top)
    put(c, L['arm'](-pose), 0, top)
    put(c, L['head'], 0, top)
    return c, (0, top), legs

# ------------------------------------------------------------------ front and back views
R = lambda y0, *spans: {y0 + k: s for k, s in enumerate(spans)}
FB = {
 ('faerie-1', 'front'): dict(
    armL=R(28, (12,14),(12,14),(11,14),(10,14),(8,14),(7,13),(7,12),(7,12),(6,12),(5,11),(5,10),(9,9)),
    armR=R(28, (27,28),(27,29),(27,30),(27,31),(27,33),(28,34),(29,34),(29,34),(29,35),(30,36),(31,36),(32,32)),
    cut=(31, 30), bend=32, skirt=(35, 45), soft=42,
    shoe=48, skin=46, legs=((12, 20), (21, 30)), bottom=53,),
 ('faerie-1', 'back'): dict(
    armL=R(30, (7,10),(6,10),(4,10),(3,9),(3,8),(3,8),(2,8),(1,7),(0,6),(0,6),(1,5)),
    armR=R(30, (25,28),(25,29),(25,31),(26,32),(27,32),(27,32),(27,33),(28,34),(29,35),(29,35),(30,34)),
    cut=(31, 30), bend=32, skirt=(35, 45), soft=41,
    shoe=48, skin=46, legs=((8, 17), (18, 27)), bottom=53,),
 ('faerie-2', 'front'): dict(
    armL=R(25, (7,7),(6,7),(6,8),(5,8),(4,8),(3,8),(3,8),(2,7),(2,6),(1,5),(0,5),(0,5),(4,4)),
    armR=R(25, (24,24),(24,25),(23,25),(23,26),(23,27),(23,28),(23,28),(24,29),(25,29),(26,30),(26,31),(26,31),(27,27)),
    cut=(29, 30), bend=32, skirt=(34, 42), soft=38,
    shoe=47, skin=46, legs=((8, 15), (16, 24)), bottom=52, shorts=(42, 45, 1)),
 ('faerie-2', 'back'): dict(
    armL=R(26, (3,4),(3,4),(3,5),(2,5),(1,5),(0,5),(0,5),(1,5),(1,5),(1,4),(0,4),(0,4),(2,3)),
    armR=R(26, (23,24),(23,24),(22,24),(22,25),(22,26),(22,27),(22,27),(23,26),(23,26),(23,26),(23,27),(23,27),(24,25)),
    cut=(31, 30, 29), bend=33, reach=1, gap='h', skirt=(34, 41), soft=38,
    shoe=48, skin=46, legs=((5, 13), (14, 23)), bottom=52, shorts=(42, 45, 0)),
}

def cut_fb(sp, f, v):
    g = FB[(f, v)]
    L = {'g': g, 'v': v, 'f': f, 'hair': {}}
    for s in ('armL', 'armR'):
        L[s] = sp.pick(lambda x, y, c: y in g[s] and g[s][y][0] <= x <= g[s][y][1])
    if f == 'faerie-1' and v == 'front':
        L['hair'] = sp.pick(lambda x, y, c: 16 <= y <= 29 and c in 'bceuk' and (x <= 12 or x >= 29 or
                            (y >= 23 and (x <= 14 or x >= 27))) and (x, y) not in L['armL'] and (x, y) not in L['armR'])
        L['head'] = sp.pick(lambda x, y, c: y <= 22 and (x, y) not in L['hair'])
    elif f == 'faerie-1':
        L['hair'] = sp.pick(lambda x, y, c: 18 <= y <= 30 and c in 'abcl')
        L['head'] = sp.pick(lambda x, y, c: y <= 17)
    else:
        L['head'] = sp.pick(lambda x, y, c: y <= 20)
    used = set(L['hair']) | set(L['head']) | set(L['armL']) | set(L['armR'])
    s0, s1 = g['skirt']
    legrow = {('faerie-1', 'front'): 44, ('faerie-1', 'back'): 44, ('faerie-2', 'front'): 42, ('faerie-2', 'back'): 42}[(f, v)]
    b = sp.pick(lambda x, y, c: y < legrow and (x, y) not in used)
    if f == 'faerie-1' and v == 'front':
        patch(b, 44, 12, 'kk.....kiik.....kk'); patch(b, 45, 19, 'llll')
        for y in (21, 22): patch(b, y, 18, 'lmjjml')
    elif f == 'faerie-1':
        patch(b, 44, 8, 'qq......qiiq......qq'); patch(b, 45, 16, 'qqqq')
        for y in range(24, 31): patch(b, y, 11, 'gjjjjjjjjjjjjg')
        for y in (27, 28, 29): patch(L['armL'], y, 8, 'dkk'); patch(L['armR'], y, 25, 'kkd')
    elif v == 'front':
        patch(b, 42, 8, 'aaaa........aaaa')
        for y in (19, 20): patch(b, y, 12, 'jjjjjjjj')
    else:
        patch(b, 20, 11, 'jtrrtj')
    L['torso'] = {p: c for p, c in b.items() if p[1] < s0}
    L['skirt'] = {p: c for p, c in b.items() if p[1] >= s0}
    L['legs'] = []
    for a, z in g['legs']:
        d = {}
        d['shoe'] = sp.pick(lambda x, y, c: y >= g['shoe'] and a <= x <= z)
        d['skin'] = {x: c for (x, y), c in sp.cells.items() if y == g['skin'] and a <= x <= z}
        if 'shorts' in g:
            t, u, _ = g['shorts']
            d['shorts'] = sp.pick(lambda x, y, c: t + 1 <= y <= u and a <= x <= z)
            for k in range(1, 6):
                for (x, y), c in list(d['shorts'].items()):
                    if y == t + 1: d['shorts'][(x, y - k)] = c
        L['legs'].append(d)
    return L

def swing_arm(L, side, pose):
    """pose > 0: hand nearer to the camera (lower, closer in); < 0: further away (higher)."""
    g, arm = L['g'], L[side]
    down, inward = ARM_DOWN[pose], ARM_IN[pose] * (1 if side == 'armL' else -1)
    if pose > 0: down += g.get('reach', 0)                    # this view's low hand hangs further
    rows = {}
    for (x, y), c in arm.items(): rows.setdefault(y, {})[x] = c
    order = sorted(rows); y0 = order[0]
    cut = g['cut']                                            # upper arm rows that repeat or drop out
    for k in range(down): order.insert(order.index(cut[k]), cut[k])
    for k in range(-down): order.remove(cut[k])
    out = {}
    for k, y in enumerate(order):
        for x, c in rows[y].items(): out[(x + (inward if y >= g['bend'] else 0), y0 + k)] = c
    return out

def fb_leg(L, n, phase):
    g, d, lift, out = L['g'], L['legs'][n], LIFT[phase], {}
    for y in range(g['skirt'][1] - 5, g['shoe'] - lift):
        for x, c in d['skin'].items(): out[(x, y)] = c
    if 'shorts' in d: put(out, d['shorts'], 0, -min(lift, 2))  # the cuff stays below the vest
    put(out, d['shoe'], 0, -lift)
    return out

def frame_fb(L, i):
    g, c, top, tip = L['g'], {}, DIP_FB[i], DIP_FB[i - 1] if SOFT_ENDS else DIP_FB[i]
    front = L['v'] == 'front'
    put(c, fb_leg(L, 0, i)); put(c, fb_leg(L, 1, (i + 4) % 8))
    if L['hair'] and front:
        h = dict(L['hair'])
        for y in range(16, 29):
            l = max(x for x, yy in h if yy == y and x < 20); r = min(x for x, yy in h if yy == y and x > 20)
            for k in (1, 2): h.setdefault((l + k, y), 'e'); h.setdefault((r - k, y), 'e')
        put(c, lag(h, 26, top, tip))
    put(c, lag(L['skirt'], g['soft'], top, tip))
    put(c, L['torso'], 0, top)
    s = SWING[i] * (1 if front else -1)                       # left foot leads at 0, so right hand is forward
    put(c, swing_arm(L, 'armL', -s), 0, top); put(c, swing_arm(L, 'armR', s), 0, top)
    if L['hair'] and not front: put(c, lag(L['hair'], 27, top, tip))
    put(c, L['head'], 0, top)
    return c, (0, top), {}

# ------------------------------------------------------------------ build, check, save
KEYS = [(f, v) for f in ('faerie-1', 'faerie-2') for v in ('front', 'side', 'back')]
def build(repo):
    out = {}
    for f, v in KEYS:
        sp = Sprite(repo, f, v)
        L = (her_side(sp) if f == 'faerie-1' else his_side(sp)) if v == 'side' else cut_fb(sp, f, v)
        fr = [(frame_side if v == 'side' else frame_fb)(L, i) for i in range(FRAMES)]
        for i, (c, o, _) in enumerate(fr):
            if (v, i) != ('side', 7): close_specks(sp, c, o[1], L.get('g', {}).get('gap'))   # side 7: real space between the legs
        out[(f, v)] = (sp, L, [q[0] for q in fr], [q[1] for q in fr], [q[2] for q in fr])
    return out

def own_gaps(sp, dy):
    """Small gaps in the standing art (between arm and waist, say), allowing 1 px of travel."""
    return {(x, y + dy + k) for g in regions(sp.image(sp.cells)[:, :, 3] > 0, True) if len(g) <= 6
            for x, y in g for k in (-1, 0, 1)}

def close_specks(sp, c, dy, gap=None):
    """1 to 3 px gaps that the standing art does not have take the colour most common around them.
    With `gap` set, the standing art's own slit beside the arm is filled too, in that colour."""
    own = own_gaps(sp, dy)
    for g in regions(sp.image(c)[:, :, 3] > 0, True):
        if len(g) > (6 if gap else 3): break
        if set(g) & own and not gap: continue
        for X, Y in g:
            x, y = X - sp.x0, Y - sp.y0
            nb = Counter(c[q] for q in [(x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)] if q in c)
            c[(x, y)] = gap if gap and set(g) & own else nb.most_common(1)[0][0]

def regions(mask, empty):
    """Connected groups (4-way for empty space, 8-way for paint)."""
    nb = [(1,0),(-1,0),(0,1),(0,-1)] + ([] if empty else [(1,1),(1,-1),(-1,1),(-1,-1)])
    m = ~mask if empty else mask
    seen, res = np.zeros_like(m), []
    for s in zip(*np.nonzero(m)):
        if seen[s]: continue
        seen[s] = True; st, grp = [s], []
        while st:
            y, x = st.pop(); grp.append((int(x), int(y)))
            for a, b in nb:
                q = (y + a, x + b)
                if 0 <= q[0] < m.shape[0] and 0 <= q[1] < m.shape[1] and m[q] and not seen[q]:
                    seen[q] = True; st.append(q)
        res.append(grp)
    return sorted(res, key=len)

def check(out):
    bad = []
    for k, (sp, L, frames, offs, _) in out.items():
        pal = set(sp.key)
        for i, c in enumerate(frames):
            a = sp.image(c); tag = f'{k[0]} {k[1]} frame {i + 1}: '
            if not set(np.unique(a[:, :, 3])) <= {0, 255}: bad.append(tag + 'alpha')
            if not {tuple(int(q) for q in p) for p in a.reshape(-1, 4) if p[3]} <= pal: bad.append(tag + 'palette')
            dx, dy = offs[i]
            if any(c.get((x + dx, y + dy)) != v for (x, y), v in L['head'].items()): bad.append(tag + 'head changed')
            if not a[GROUND, :, 3].any() or a[GROUND + 1:, :, 3].any(): bad.append(tag + 'ground')
            if a[:, 0, 3].any() or a[:, -1, 3].any() or a[0, :, 3].any(): bad.append(tag + 'touches frame edge')
            parts = regions(a[:, :, 3] > 0, False)
            if len(parts) > 1: bad.append(tag + f'loose part {parts[0][:4]}')
            own = own_gaps(sp, dy)
            h = [g for g in regions(a[:, :, 3] > 0, True) if len(g) <= 3 and not set(g) & own]
            if h and (k[1], i) != ('side', 7): bad.append(tag + f'new small holes {h}')
        bad += passing_holes(k, sp, frames, offs)
    return bad

def passing_holes(k, sp, frames, offs, top_y=67, limit=12):
    """Enclosed gaps above the legs must be there in every frame (1 px of travel allowed) or in none.
    Gaps that the standing art also has are listed as notes, not failures."""
    per = []
    for c, (_, dy) in zip(frames, offs):
        per.append([{(x, y - dy) for x, y in g} for g in regions(sp.image(c)[:, :, 3] > 0, True)
                    if len(g) <= limit and min(y for _, y in g) < top_y])
    near = lambda g, h: any((x + a, y + b) in h for x, y in g for a in (-1, 0, 1) for b in (-1, 0, 1))
    res = []
    for i, gs in enumerate(per):
        for g in gs:
            seen = [j + 1 for j, hs in enumerate(per) if any(near(g, h) for h in hs)]
            note = 'NOTE, also in the standing art: ' if g & own_gaps(sp, 0) else ''
            if len(seen) < FRAMES: res.append(note + f'{k[0]} {k[1]} frame {i + 1}: hole {sorted(g)} (body-relative) only in frames {seen}')
    return res

GREEN = (0x8a, 0xbb, 0x48, 255)
def on_green(a, s=4):
    im = Image.fromarray(a, 'RGBA'); bg = Image.new('RGBA', im.size, GREEN); bg.alpha_composite(im)
    return bg.resize((im.width * s, im.height * s), Image.NEAREST).convert('RGB')

def save_gif(path, images, ms):
    cols = sorted({c for im in images for _, c in im.getcolors(1 << 20)})
    assert len(cols) <= 256
    idx = {c: n for n, c in enumerate(cols)}
    pal = [v for c in cols for v in c] + [0] * (768 - 3 * len(cols))
    res = []
    for im in images:
        a = np.array(im).astype(np.int64); code = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        u, inv = np.unique(code, return_inverse=True)
        lut = np.array([idx[(int(q) >> 16, int(q) >> 8 & 255, int(q) & 255)] for q in u], np.uint8)
        p = Image.fromarray(lut[inv].reshape(code.shape), 'P'); p.putpalette(pal); res.append(p)
    res[0].save(path, save_all=True, append_images=res[1:], duration=ms, loop=0, disposal=1, optimize=False)

def main():
    repo, dst = sys.argv[1], sys.argv[2]
    old = sys.argv[3] if len(sys.argv) > 3 else ''
    out = build(repo)
    img = {k: [v[0].image(c) for c in v[2]] for k, v in out.items()}
    for (f, v), fr in img.items():
        os.makedirs(os.path.join(dst, f), exist_ok=True)
        Image.fromarray(np.concatenate(fr, axis=1), 'RGBA').save(os.path.join(dst, f, f'walk-{v}.png'))
    json.dump(dict(frames=FRAMES, frameWidth=FW, frameHeight=FH, secondsPerLoop=SECONDS_PER_LOOP,
                   groundPixelsPerLoop=GROUND_PER_LOOP), open(os.path.join(dst, 'walk.json'), 'w'), indent=2)
    on_green(np.concatenate([np.concatenate([out[k][0].image(out[k][0].cells)] + img[k], axis=1) for k in KEYS])
             ).save(os.path.join(dst, 'preview.png'))
    row = lambda m, i: np.concatenate([m[k][i] for k in KEYS], axis=1)
    edge = [int(round(SECONDS_PER_LOOP * 100 / FRAMES * i)) * 10 for i in range(FRAMES + 1)]
    save_gif(os.path.join(dst, 'preview.gif'), [on_green(row(img, i)) for i in range(FRAMES)],
             [b - a for a, b in zip(edge, edge[1:])])
    if old and os.path.exists(os.path.join(old, 'walk.json')):        # old version above, this one below
        t_old = json.load(open(os.path.join(old, 'walk.json')))['secondsPerLoop']
        o = {k: np.array(Image.open(os.path.join(old, k[0], f'walk-{k[1]}.png')).convert('RGBA')) for k in KEYS}
        o = {k: [a[:, j * FW:j * FW + FW] for j in range(FRAMES)] for k, a in o.items()}
        a, b = round(t_old * 100), round(SECONDS_PER_LOOP * 100)
        st = []
        for t in range(a * b // math.gcd(a, b)):              # until both loops end together
            q = (t * FRAMES // a % FRAMES, t * FRAMES // b % FRAMES)
            if st and st[-1][0] == q: st[-1][1] += 10
            else: st.append([q, 10])
        save_gif(os.path.join(dst, 'compare.gif'), [on_green(np.concatenate([row(o, p), row(img, q)])) for (p, q), _ in st],
                 [d for _, d in st])
    bad = check(out)
    notes = [b for b in bad if b.startswith('NOTE')]
    bad = [b for b in bad if b not in notes]
    print('CHECKS: all passed' if not bad else 'CHECKS FAILED:\n' + '\n'.join(bad))
    if notes: print('\n'.join(notes))

if __name__ == '__main__': main()
