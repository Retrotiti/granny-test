# The things thrown by tests/lost.mjs, where they came to rest, against the real shapes of the house: do they go through something, hang in the air, sink?
# node tests/lost.mjs 3000 7, then: python3 tools/check_lain.py 7
import json, sys, numpy as np, collections; sys.path.insert(0, __file__.rsplit('/', 1)[0]); import check_spots as C
S = json.load(open(C.ROOT+f'work/lain{sys.argv[1]}.json')); n = collections.Counter(); show = []
for s in S:
    V, E = C.shape(s); lo = V[:, 1].min(); bad = []; g = C.through(V, E, lo+.02)
    if g: bad.append(g)
    low = V[V[:, 1] < lo+.02]; t, f = C.cast(low+[0, .05, 0], np.tile([0, -1., 0], (len(low), 1))); gap = np.where(f >= 0, t-.05-(low[:, 1]-lo), 9)
    if gap.min() > .02: bad.append(f'hangs {gap.min()*100:.1f} cm above')
    if gap.min() < -.02: bad.append(f'sunk {-gap.min()*100:.1f} cm')
    n['bad' if bad else 'fine'] += 1
    if bad: show.append((s['k'], s['spot'], s['name'], [round(float(a), 2) for a in V.mean(0)], ' | '.join(bad)))
for a in show[:int(sys.argv[2]) if len(sys.argv) > 2 else 15]: print(*a)
print(dict(n))
