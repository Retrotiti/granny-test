# Is what one sees what one bumps into? Every place where the player can stand (radius 23 cm, up to 1.6 m), against the real shapes of the house:
#  - something visible enters the body by more than 9 cm: one walks through it;  - a collision box with nothing visible in it: an invisible wall.
# node tests/solid.mjs (writes work/stand.json), then: python3 tools/check_solid.py
import json, sys, collections, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from wd import House; from paths import ROOT
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
h = House(); W = h.W; P = W['plan']; J = json.load(open(ROOT+'work/stand.json')); st = np.array(J['stand']); T, who = [], []
def put(d, n, M=None):
    p = h.pos(d)
    if M is not None: M = np.array(M).reshape(4, 4).T; p = p@M[:3, :3].T+M[:3, 3]
    t = p[h.idx(d).reshape(-1, 3)]; T.append(t); who.extend([n]*len(t))
for d in W['stat']:
    k = d['m'].split('|')[0]
    if k not in ('@fringe', '@rug'): put(d, k+(f" ({P['mv'][d['mv']]['name']})" if 'mv' in d else ''))
for d in W['pan']: put(d, 'mur')
for k, M in J['dyn'].items():
    for d in W['dyn'][k.split(':')[0]]: put(d, k, M)
T = np.concatenate(T).astype('f4'); who = np.array(who); sc = rs.EmbreeScene(); TriangleMesh(sc, T)
def cast(o, v): r = sc.run(o.astype('f4'), v.astype('f4'), output=1); return r['tfar'], r['primID']
# rays from the middle of the body, at six heights, in 24 directions
A = np.arange(24)*np.pi/12; seen = collections.defaultdict(list); R = .23
for y in (.35, .6, .85, 1.1, 1.35, 1.5):
    for a in A:
        o = st+[0, y, 0]; v = np.tile([np.sin(a), 0, np.cos(a)], (len(st), 1)); t, f = cast(o, v); m = (f >= 0) & (t < R-.09)
        for i in np.flatnonzero(m): seen[who[f[i]]].append((R-t[i], *st[i], y))
n = 0
for k, L in sorted(seen.items(), key=lambda a: -len(a[1])):
    L = np.array(L); g = np.unique(np.round(L[:, [1, 3]], 1), axis=0); w = L[L[:, 0].argmax()]; n += 1; print(f"{k:34} entre de {w[0]*100:.0f} cm dans le joueur, {len(g)} endroits, pire en {w[1]:.2f} {w[2]:.2f} {w[3]:.2f} à {w[4]} m ; de {L[:,1].min():.1f},{L[:,3].min():.1f} à {L[:,1].max():.1f},{L[:,3].max():.1f}")
print(n, 'choses visibles que l’on traverse,', len(st), 'endroits')
# the other way round: boxes, or parts of boxes, with nothing in them
for b in J['boxes']:
    x0, x1, y0, y1, z0, z1, name = b; gx, gz = np.meshgrid(np.arange(x0+.06, x1-.05, .1), np.arange(z0+.06, z1-.05, .1)); gx, gz = gx.ravel(), gz.ravel()
    if not len(gx): continue
    top = min(y1, y0+1.6); q = np.c_[gx, np.full(len(gx), top+.05), gz]; t, f = cast(q, np.tile([0, -1., 0], (len(q), 1))); e = (f < 0) | (t > top-y0-.25)
    if e.mean() > .45: print(f'{name:34} boîte vide à {e.mean()*100:.0f} % : {x0:.2f}..{x1:.2f} {z0:.2f}..{z1:.2f}, haut {y1-y0:.2f} m')
# and how far away one is stopped: from the places against a box, straight to it, where is the first visible thing (within a hand on each side, at any height)?
far = collections.defaultdict(list); G = collections.defaultdict(list)
for b in J['boxes']:
    x0, x1, y0, y1, z0, z1, name = b
    if y1-y0 < .3: continue
    m = (st[:, 1] > y0-.1) & (st[:, 1] < y0+.1); s = st[m]; cx, cz = np.clip(s[:, 0], x0, x1), np.clip(s[:, 2], z0, z1); d = np.hypot(s[:, 0]-cx, s[:, 2]-cz); k = (d < .26) & (d > .01); s, cx, cz, d = s[k], cx[k], cz[k], d[k]
    if not len(s): continue
    best = np.full(len(s), 9.); u = np.c_[cx-s[:, 0], np.zeros(len(s)), cz-s[:, 2]]/d[:, None]; w = np.c_[-u[:, 2], np.zeros(len(s)), u[:, 0]]
    for y in np.arange(.1, min(y1-y0, 1.6), .15):
        for e in (-.12, 0, .12): t, f = cast(s+w*e+[0, y, 0], u); best = np.minimum(best, np.where(f >= 0, t, 9)-d)
    if (best > .2).mean() > .25: print(f'{name:28} mur invisible : arrêté à plus de 20 cm de ce qu’on voit dans {(best > .2).mean()*100:.0f} % des endroits, {np.median(best[best > .2])*100:.0f} cm en général ; {x0:.2f}..{x1:.2f} {z0:.2f}..{z1:.2f}')
