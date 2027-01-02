# Where exactly each object lies at each of its places: on the surface, clear of walls, furniture and doors, and in sight.
# node tests/spots.mjs, then python3 tools/lay.py : writes "lay" in world.json (place > object > x, y of the surface, z, angle). Check with tools/check_spots.py
import json, sys, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from multiprocessing import Pool
import check_spots as C
W, P = C.W, C.P; UP = np.array([0, 1., 0]); BY = {k: i for i, k in enumerate(('id', 'ax', 'c', 'a', 'y', 'za', 'zb', 'dir', 'hinge'))}
def sweeps(y):   # what moves: [kind, centre x, z, radius or box]
    out = []
    for k, q in enumerate(P['mv']):
        b = [C.h.pos(d) for d in W['stat'] if d.get('mv') == k]; b = np.concatenate(b); lo, hi = b.min(0), b.max(0)
        if q['kind'] == 'slide': r = np.deg2rad(q['rot']); v = np.array([np.sin(r), 0, np.cos(r)])*q['amt']; out.append((np.minimum(lo, lo+v), np.maximum(hi, hi+v)))
        elif q['kind'] == 'turn': w = max(hi[0]-lo[0], hi[2]-lo[2]); r = np.deg2rad(q['rot']); v = np.array([np.sin(r), 0, np.cos(r)])*w; out.append((np.minimum(lo, lo+v), np.maximum(hi, hi+v)))
    return out
SW = sweeps(0)
def seen(c, rect):   # eyes around: does one see the middle of the thing?
    n = 0
    for d in (.8, 1.2, 1.6):
        a = np.arange(16)*np.pi/8; e = np.c_[c[0]+np.sin(a)*d, np.full(16, rect[4]+1.45), c[2]+np.cos(a)*d]; ok = (e[:, 0] > rect[0]+.25) & (e[:, 0] < rect[1]-.25) & (e[:, 2] > rect[2]+.25) & (e[:, 2] < rect[3]-.25); e = e[ok]
        if not len(e): continue
        t, f = C.cast(e, np.tile([0, -1., 0], (len(e), 1))); e = e[(f >= 0) & (t > 1.35)]
        if not len(e): continue
        v = e-c; l = np.linalg.norm(v, axis=1); t, f = C.cast(np.tile(c, (len(e), 1)), v/l[:, None]); n += ((f < 0) | (t > l-.05)).sum()
    return n
def solve(s):
    sp = next(a for a in P['spots'] if a[0] == s['spot']); V, E = C.shape(s); o = np.array(s['at'])[12:15]; V = V-o; lift = -V[:, 1].min(); rect = P['rect'][str(s['z'])]; base = np.array(sp[2:5]); rng = np.random.default_rng(3); few = E if len(E) < 700 else E[rng.choice(len(E), 700, False)]
    G = [(x, z) for x in np.arange(-.8, .81, .1) for z in np.arange(-.8, .81, .1)]; cand = []
    for x, z in G:
        for a in range(8): cand.append((np.hypot(x, z)+.02*min(a, 8-a), x, z, a*np.pi/4))
    cand.sort(); low = np.where(V[:, 1] < V[:, 1].min()+.012)[0]; low = low if len(low) < 60 else rng.choice(low, 60, False); mid = (V.min(0)+V.max(0))/2; far = V[rng.choice(len(V), 60)]; low = np.r_[V[low], [mid]*3, far]   # what touches, the middle, and the whole outline
    for d, x, z, a in cand:
        R = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]]); v = V@R.T; p = base+[x, 0, z]; q = low@R.T+p; q[:, 1] = base[1]+.045
        lo, hi = v.min(0)+p, v.max(0)+p
        if lo[0] < rect[0]+.09 or hi[0] > rect[1]-.09 or lo[2] < rect[2]+.09 or hi[2] > rect[3]-.09: continue
        t, f = C.cast(q, np.tile([0, -1., 0], (len(q), 1)))
        if (f < 0).any(): t = np.where(f < 0, 9, t)
        g = q[:, 1]-t; y = np.median(g)
        if abs(y-base[1]) > .07 or g.max()-y > .004: continue
        on = y-g < .006; n = len(on)-63; c = (lo+hi)/2
        if on[:n].mean() < .9 or not on[n] or on[n+3:].mean() < .8: continue
        v = v+p; v[:, 1] += y+lift+.0004-p[1]; lo, hi = v.min(0), v.max(0)
        if C.doorway(v, lo, hi): continue
        if any((lo < b).all() and (hi > a_).all() for a_, b in SW): continue
        if C.through(v, few, lo[1]+.004) or C.through(v, E, lo[1]+.004): continue
        if max(seen(np.array([c[0], y_, c[2]]), rect) for y_ in (hi[1]+.01, (lo[1]+hi[1])/2)) < 3: continue   # its top, or its middle when it stands under a shelf
        return s['spot'], s['k'], [round(float(k), 4) for k in (p[0], y, p[2], (s['yaw']+a+np.pi) % (2*np.pi)-np.pi)], d
    return s['spot'], s['k'], None, 0
if __name__ == '__main__':
    with Pool(4) as pool: R = pool.map(solve, [s for s in C.S if 'mv' not in s], chunksize=4)
    L = {}; 
    for a, k, r, d in R:
        if r: L.setdefault(a, {})[k] = r
        else: print('no room:', k, a)
        if r and d > .35: print('moved far:', k, a, round(d, 2))
    P['lay'] = L; json.dump(W, open(C.ROOT+'game/data/world.json', 'w'), ensure_ascii=False, separators=(',', ':')); print(sum(map(len, L.values())), 'places')
