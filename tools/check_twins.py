# Looks for two surfaces lying at the very same place (they fight for the picture and flicker when the eye moves).
# python3 tools/check_twins.py [smallest area in cm2] : prints them, biggest first
import sys, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from wd import House
from collections import defaultdict
def clip(P, Q):
    # area common to two triangles (2D)
    def ar(t): return (t[1][0]-t[0][0])*(t[2][1]-t[0][1])-(t[2][0]-t[0][0])*(t[1][1]-t[0][1])
    if ar(Q) < 0: Q = Q[::-1]
    out = [tuple(p) for p in P]
    for k in range(3):
        a, b = Q[k], Q[(k+1) % 3]; inp, out = out, []
        if not inp: return 0., None
        s = lambda p: (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
        for i in range(len(inp)):
            p, q = inp[i-1], inp[i]; sp, sq = s(p), s(q)
            if (sp >= 0) != (sq >= 0): t = sp/(sp-sq); out.append((p[0]+t*(q[0]-p[0]), p[1]+t*(q[1]-p[1])))
            if sq >= 0: out.append(q)
    if len(out) < 3: return 0., None
    o = np.array(out); x, y = o.T; return abs(np.dot(x, np.roll(y, 1))-np.dot(y, np.roll(x, 1)))/2, o.mean(0)
def twins(T, gap=.0004, small=2e-5):
    # T: triangles (n,3,3). Pairs facing the same way, closer than gap, sharing some area: [(i, j, area, centre)]
    e = np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]); l = np.linalg.norm(e, axis=1); ok = np.where(l > 2*small)[0]; n = e[ok]/l[ok, None]; d = (n*T[ok, 0]).sum(1); lo, hi = T[ok].min(1), T[ok].max(1); res = []; G = .25; cells = defaultdict(list)
    key = np.round(n*12).astype(int)
    for k in range(len(ok)):
        a, b = np.floor((lo[k]-.001)/G).astype(int), np.floor((hi[k]+.001)/G).astype(int)
        for x in range(a[0], b[0]+1):
            for y in range(a[1], b[1]+1):
                for z in range(a[2], b[2]+1): cells[(*key[k], x, y, z)].append(k)
    seen = set()
    for c in cells.values():
        if len(c) < 2: continue
        c = np.array(c)
        for q, k in enumerate(c):
            r = c[q+1:]; r = r[(n[r]@n[k] > .9998) & (abs(d[r]-d[k]) < .05) & (lo[r] < hi[k]+1e-4).all(1) & (hi[r] > lo[k]-1e-4).all(1)]
            if not len(r): continue
            r = r[abs((T[ok[r]].mean(1)-T[ok[k], 0])@n[k]) < gap]
            for j in r:
                if (k, j) in seen: continue
                seen.add((k, j)); u = np.cross(n[k], [1, 0, 0] if abs(n[k][0]) < .8 else [0, 1, 0]); u /= np.linalg.norm(u); v = np.cross(n[k], u); A = np.c_[T[ok[k]]@u, T[ok[k]]@v]; B = np.c_[T[ok[j]]@u, T[ok[j]]@v]; s, m = clip(A, B)
                if s > small: res.append((ok[k], ok[j], s, u*m[0]+v*m[1]+n[k]*d[k]))
    return res
def boxes(h, d):
    # which plank each vertex belongs to: a plank is written as its flat faces, then its worn edges
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    i = h.idx(d).reshape(-1, 3); m = d['nv']; a, b = np.r_[i[:, 0], i[:, 1]], np.r_[i[:, 1], i[:, 2]]; k, l = connected_components(coo_matrix((np.ones(len(a)), (a, b)), (m, m)), False); n = h.nor(d)
    first = np.full(k, m); np.minimum.at(first, l, np.arange(m)); order = np.argsort(first); flat = np.array([np.ptp(n[l == c], 0).max() < .02 for c in range(k)]); box = np.zeros(k, int); q = 0
    for r, c in enumerate(order):
        if r and flat[c] and not flat[order[r-1]]: q += 1
        box[c] = q
    return box[l]
def apart(h, D, by=.0011, up=True):
    # planks at the very same level: the smaller one comes forward by a millimetre. D: meshes made of planks
    T, own, V = [], [], []; nb = 0; info = []
    for k, d in enumerate(D):
        p, i, b = h.pos(d), h.idx(d).reshape(-1, 3), boxes(h, d)+nb; nb = b.max()+1; T.append(p[i]); own += list(b[i[:, 0]]); V.append((d, p.copy(), b))
    T = np.concatenate(T); own = np.array(own); ar = np.zeros(nb); np.add.at(ar, own, np.linalg.norm(np.cross(T[:, 1]-T[:, 0], T[:, 2]-T[:, 0]), axis=1)/2); lo, hi = np.full((nb, 3), 9e9), np.full((nb, 3), -9e9)
    for d, p, b in V: np.minimum.at(lo, b, p); np.maximum.at(hi, b, p)
    tall = np.argmax(hi-lo, 1) == 1; near = defaultdict(set); R = twins(T, small=5e-6)
    for i, j, s, c in R:
        if own[i] != own[j]: n = np.cross(T[i, 1]-T[i, 0], T[i, 2]-T[i, 0]); n /= np.linalg.norm(n); k = tuple(np.round(n, 2)+0.); near[(own[i], k)].add(own[j]); near[(own[j], k)].add(own[i]); info.append((n, T[i, 0]@n, k))
    plane = defaultdict(dict)
    for (i, j, s, c), in zip([r for r in R if own[r[0]] != own[r[1]]]): n = np.cross(T[i, 1]-T[i, 0], T[i, 2]-T[i, 0]); n /= np.linalg.norm(n); k = tuple(np.round(n, 2)+0.); plane[own[i]][k] = (n, T[i, 0]@n); plane[own[j]][k] = (n, T[i, 0]@n)
    lev = {}; most = 0
    for (b, k) in sorted(near, key=lambda a: (tall[a[0]] and up, -ar[a[0]], a)):
        used = {lev[(o, k)] for o in near[(b, k)] if (o, k) in lev}; v = 0
        while v in used: v += 1
        lev[(b, k)] = v; most = max(most, v)
    for d, p, b in V:
        q = p.copy()
        for x in np.unique(b):
            for k, (n, e) in plane.get(x, {}).items():
                if lev[(x, k)]: s = (b == x) & (abs(p@n-e) < .0005); q[s] += n*by*lev[(x, k)]
        if (q != p).any(): h.put(d, p=q)
    return len(info), most
if __name__ == '__main__':
    least = float(sys.argv[1]) if len(sys.argv) > 1 else 3; h = House(); W = h.W; import time; t0 = time.time(); T, own = [], []
    for k, d in enumerate(W['stat']): t = h.pos(d)[h.idx(d).reshape(-1, 3)]; T.append(t); own += [k]*len(t)
    T = np.concatenate(T); own = np.array(own); tot = defaultdict(lambda: [0, 0, []])
    for i, j, s, c in twins(T): q = tot[(W['stat'][own[i]]['z'], W['stat'][own[i]]['m'].split('|')[0], W['stat'][own[j]]['m'].split('|')[0])]; q[0] += s; q[1] += 1; q[2].append((s, c))
    for k, (s, n, L) in sorted(tot.items(), key=lambda a: -a[1][0]):
        if s*1e4 >= least: L.sort(key=lambda a: -a[0]); print('room', *k, f'{s*1e4:.0f} cm2, {n} pairs, biggest at', *[np.round(c, 2).tolist() for _, c in L[:3]])
    for name, parts in W['dyn'].items():
        for d in (parts if isinstance(parts, list) else parts.get('p', [])):
            try: r = twins(h.pos(d)[h.idx(d).reshape(-1, 3)])
            except Exception as e: print(name, e); break
            s = sum(a[2] for a in r)*1e4
            if s >= least: r.sort(key=lambda a: -a[2]); print('thing', name, d['m'].split('|')[0], f'{s:.0f} cm2, {len(r)} pairs, biggest at', *[np.round(a[3], 3).tolist() for a in r[:3]])
    print(f'{len(T)} triangles, {time.time()-t0:.0f} s')
