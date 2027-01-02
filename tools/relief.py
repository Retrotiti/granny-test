# The real height of everything one can throw a thing at, every 5 cm on the three floors: tables, seats, chests, the car, each step of the stairs.
# python3 tools/relief.py : writes "relief" in world.json, read by World.gap() in world.js. Run it again when a piece of furniture moves.
import json, sys, base64, numpy as np; sys.path.insert(0, __file__.rsplit('/', 1)[0]); from wd import House; from paths import ROOT
from embreex import rtcore_scene as rs; from embreex.mesh_construction import TriangleMesh
C, TALL, FLOORS = .05, 1.35, (-2.9, 0., 3.)
HANG = ('Chandelier', 'lantern_chandelier', 'hanging', 'caged_hanging', 'industrial_pipe_lamp', '@ceil', '@fringe')   # what hangs from the ceiling does not count
def scene(h):
    P = h.W['plan']; T, who = [], []
    def put(d, n, off=0, rot=None): p = h.pos(d); p = p if rot is None else p@rot.T; t = (p+off)[h.idx(d).reshape(-1, 3)]; T.append(t); who.append(np.full(len(t), n))
    for d in h.W['stat']:
        k = d['m'].split('|')[0]
        if not k.startswith(HANG): put(d, 1 if 'mv' in d and P['mv'][d['mv']]['kind'] == 'tip' or k == 'barrel_stove' else 0)   # 1: nothing stays there (a lid, a fire)
    for d in h.W['pan']: put(d, 0)
    for d in h.W['dyn']['voiture']: put(d, 0, [6.75, -2.9, 8.775])
    c, n = np.cos(-1.33), np.sin(-1.33); R = np.array([[0, 0, 1], [0, 1, 0], [-1, 0, 0]])@np.array([[1, 0, 0], [0, c, -n], [0, n, c]])   # its bonnet against the wall, as buildCar() puts it
    for d in h.W['dyn']['capot']: put(d, 0, [9.36, -2.335, 7.62], R)
    T = np.concatenate(T).astype('f4'); sc = rs.EmbreeScene(); TriangleMesh(sc, T); return sc, np.concatenate(who)
def down(sc, who, x, z, y): r = sc.run(np.c_[x, np.broadcast_to(y, x.shape), z].astype('f4'), np.tile(np.array([0, -1, 0], 'f4'), (len(x), 1)), output=1); hit = r['primID'] >= 0; return np.where(hit, y-r['tfar'], -99), np.where(hit, who[np.maximum(r['primID'], 0)], 0)
def build(h):
    P = h.W['plan']; sc, who = scene(h); R = P['rect']; NX = int(np.ceil(max(r[1] for r in R.values())/C)); NZ = int(np.ceil(max(r[3] for r in R.values())/C)); S = P['SX']; out = []
    X, Z = [a.ravel() for a in np.meshgrid((np.arange(NX)+.5)*C, (np.arange(NZ)+.5)*C)]; B = [c[1:7] for c in P['cols']]+[[e[1], e[3], e[5], e[2], e[4], e[6]] for e in P['extra'] if 'w' not in e[7]]
    for y0 in FLOORS:
        inside = np.zeros(len(X), bool); boxed = np.zeros(len(X), bool)
        for r in R.values():
            if r[4] == y0: inside |= (X > r[0]) & (X < r[1]) & (Z > r[2]) & (Z < r[3])
        for x0, a, z0, x1, b, z1 in B:
            if abs(a-y0) < .2: boxed |= (X > x0-C/2) & (X < x1+C/2) & (Z > z0-C/2) & (Z < z1+C/2)
        H = np.full(len(X), 0.); N = np.zeros(len(X), int)
        for dx, dz in [(a, b) for a in (0, -.02, -.01, .01, .02) for b in (0, -.02, -.01, .01, .02)]:
            y = np.full(len(X), y0+2.4); g, n = down(sc, who, X+dx, Z+dz, y)
            for _ in range(12):   # a picture, a shelf on the wall, a beam: under it, please
                high = (g-y0 > TALL) & ~boxed
                if not high.any(): break
                y = np.where(high, g-.004, y); a, b = down(sc, who, X+dx, Z+dz, y); g = np.where(high, a, g); n = np.where(high, b, n)
            g = np.where(inside, g-y0, 0); up = g > H; H = np.where(up, g, H); N = np.maximum(N, n)
        H = np.where(H < -.5, 0, H); k = P['live'].get('rock')
        if k and abs(k[2]-y0) < .2: m = (abs(X-k[1]) < .38) & (abs(Z-k[3]) < .38); H[m] = 1; N[m] = 1
        v = np.minimum(np.round(H*500)*2, 2600).astype(int); v[H > TALL] = 2600; v[(N > 0) & (v > 20)] |= 0x8000; out.append(v)
    b = bytearray()
    v = np.concatenate(out); cut = np.r_[0, np.flatnonzero(np.diff(v))+1, len(v)]
    for i, j in zip(cut[:-1], cut[1:]):
        while i < j: n = min(255, j-i); b += bytes((v[i] & 255, v[i] >> 8, n)); i += n
    # the steps of both stairs: height of the tread every 5 cm from z = 2.4 to 6.6
    z = 2.4+(np.arange(84)+.5)*C; x = np.full(84, .55); up = np.max([down(sc, who, x, z+e, (6.6-z)/4.2*3+.6)[0] for e in (-.024, 0, .024)], 0); dn = np.max([down(sc, who, x, z+e, -(z-2.4)/4.2*2.9+.6)[0] for e in (-.024, 0, .024)], 0)
    return dict(c=C, nx=NX, nz=NZ, d=base64.b64encode(bytes(b)).decode(), up=[round(float(a), 3) for a in up], dn=[round(float(a), 3) for a in dn]), [o.reshape(NZ, NX) for o in out]
if __name__ == '__main__':
    h = House(); r, maps = build(h); h.W['plan']['relief'] = r; json.dump(h.W, open(ROOT+'game/data/world.json', 'w'), ensure_ascii=False, separators=(',', ':')); print('relief', r['nx'], 'x', r['nz'], 'x 3,', round(len(r['d'])/1024), 'KB'); print('up', r['up'][::4]); print('dn', r['dn'][::4])
    if len(sys.argv) > 1:
        from PIL import Image
        for i, m in enumerate(maps): q = m & 0x7fff; g = np.stack([np.where(m & 0x8000, 255, q/2600*255), q/1350*255 % 256, np.where(q >= 2600, 255, 0)], -1).clip(0, 255).astype('u1'); Image.fromarray(g).resize((m.shape[1]*3, m.shape[0]*3), 0).save(ROOT+f'work/relief{i}.png')
