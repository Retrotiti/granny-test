# Every object at every place where it may be: does it go through something, hang in the air, or stand in the way of a door?
# First: node tests/spots.mjs (writes the places), then: python3 tools/check_spots.py
import json, sys, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from wd import House; from paths import ROOT
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
h = House(); W = h.W; P = W['plan']; S = json.load(open(ROOT+'work/spots.json')); T = []; who = []
def put(t, n): T.append(t); who.extend([n]*len(t))
for d in W['stat']:
    k = d['m'].split('|')[0]
    if k not in ('@fringe',): put(h.pos(d)[h.idx(d).reshape(-1, 3)], k+(f' (meuble {d["mv"]})' if 'mv' in d else ''))
for d in W['pan']: put(h.pos(d)[h.idx(d).reshape(-1, 3)], 'mur '+str(d['m']))
for d in W['dyn']['voiture']: put(h.pos(d)[h.idx(d).reshape(-1, 3)]+[6.75, -2.9, 8.775], 'voiture')
T = np.concatenate(T).astype('f4'); sc = rs.EmbreeScene(); TriangleMesh(sc, T)
def cast(o, v): r = sc.run(o.astype('f4'), v.astype('f4'), output=1); return r['tfar'], r['primID']
def shape(s):
    M = np.array(s['at']).reshape(4, 4).T; V, E = [], []; c = 0
    for d in W['dyn'][s['m']]: p = h.pos(d)@M[:3, :3].T+M[:3, 3]; i = h.idx(d).reshape(-1, 3); V.append(p); E.append(np.unique(np.sort(np.r_[i[:, :2], i[:, 1:], i[:, [0, 2]]], 1), axis=0)+c); c += len(p)
    return np.concatenate(V), np.concatenate(E)
def through(V, E, above):   # what the edges of the thing go through, above a height
    a, v = V[E[:, 0]], V[E[:, 1]]-V[E[:, 0]]; l = np.linalg.norm(v, axis=1); k = l > 1e-5; a, v, l = a[k], v[k]/l[k, None], l[k]; t, f = cast(a, v); hit = (f >= 0) & (t < l) & (t >= 0); q = a+v*t[:, None]; hit &= q[:, 1] > above
    if not hit.any(): return ''
    names, cnt = np.unique(np.array(who)[f[hit]], return_counts=True); return 'goes through '+', '.join(f'{a} x{b}' for a, b in zip(names, cnt))+' over '+'x'.join(f'{x*100:.0f}' for x in np.ptp(q[hit], 0))+' cm'
def doorway(V, lo, hi):   # the doors that would sweep it
    out = []
    for D in P['doors']:
        d = dict(zip(('id', 'ax', 'c', 'a', 'y', 'za', 'zb', 'dir', 'hinge'), D)); ax, k, y, w = d['ax'], d['c'], d['y'], P['DW']
        if not (hi[1] > y+.01 and lo[1] < y+2): continue
        hz = d['a']+d['hinge']*w/2; u = (V[:, 2] if ax == 'x' else V[:, 0])-hz; f = (V[:, 0] if ax == 'x' else V[:, 2])-k; r = np.hypot(u, f); m = (r < w) & (f*d['dir'] > -.05) & (V[:, 1] > y+.01)
        if m.sum() > 2: out.append(d['id'])
    return out
if __name__ == '__main__':
    n = 0
    S = [s for s in S if s.get('ok', True)]
    for s in S:
        V, E = shape(s); lo, hi = V.min(0), V.max(0); bad = []; g = through(V, E, lo[1]+.006)
        if g: bad.append(g)
        low = V[V[:, 1] < lo[1]+.02]; t, f = cast(low+[0, .03, 0], np.tile([0, -1., 0], (len(low), 1))); gap = np.where(f >= 0, t-.03-(low[:, 1]-lo[1]), 9)
        if gap.min() > .006: bad.append(f'hangs {gap.min()*100:.1f} cm above')
        if gap.min() < -.006: bad.append(f'sunk {-gap.min()*100:.1f} cm')
        if 'mv' not in s and doorway(V, lo, hi): bad.append('in the way of door '+' '.join(doorway(V, lo, hi)))
        if bad: n += 1; print(f"{s['k']:8} {s['spot']:4} {s['name']:24}", ' | '.join(bad))
    print(n, 'of', len(S), 'places to look at')
