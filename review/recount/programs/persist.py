"""For every strict hit: the same ground in the passes before and after (T minus usual), the ring by brute force, and the same place in the 6.7 micron channel is not used"""
import sys, pickle; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, run as RN
res, rows, prow, X = pickle.load(open(tape.WORK + 'cache/main.pkl', 'rb')); s, A = RN.stack('terrain', 'near'); AR = {(a['orbit'], a['site']): set(map(tuple, a['area'].tolist())) for a in A if a['trial'] and a.get('area') is not None}
def gc(a, b, c, d): p = np.pi / 180; return 6371.0072 * 2 * np.arcsin(np.sqrt(np.sin((c - a) * p / 2) ** 2 + np.cos(a * p) * np.cos(c * p) * np.sin((d - b) * p / 2) ** 2))
H = sorted([(r, p) for r in rows if r['any'] and r['strict'] is not None for p in prow if p['orbit'] == r['orbit'] and p['strict'] and (p['ry'], p['rx']) in AR[r['orbit'], r['site']]], key=lambda q: q[0]['time']); O = [o for o in s if o != 9923]
for n, (r, p) in enumerate(H, 1):
    c = p['cells']; o = p['orbit']; D = s[o]['D']; dist = np.min([gc(G.CLAT[i, j], G.CLON[i, j], G.CLAT, G.CLON) for i, j in c], 0); ring = (dist >= 20) & (dist <= 60); sh = (ring & (D < 10)).sum() / ring.sum(); near10 = np.nanmean(D[(dist > 0) & (dist < 20)] < 10); k = O.index(o); u = X['U'][s[o]['year']]; t = []
    for q in O[max(0, k - 3):k + 4]:
        T = s[q]['T'][c[:, 0], c[:, 1]]; t.append('%d:%s' % (q, 'n/a' if np.isfinite(T).sum() < len(T) / 2 else '%.0f' % np.nanmedian(T - u[c[:, 0], c[:, 1]] - X['shift'][q])))
    big = (D >= 15); from_big = [];
    from scipy.ndimage import label
    L, m = label(big, np.ones((3, 3))); sz = np.bincount(L.ravel()); own = L[c[0, 0], c[0, 1]]; far = [(round(float(dist[L == z].min())), int(sz[z] * 100)) for z in np.unique(L[(dist < 150) & (L > 0)]) if z != own and sz[z] >= 30]
    print('#%d orbit %d %s ring share %.3f (mine %.3f) | median T-usual of these cells, passes before and after: %s | height %.1f km | cold areas > 3000 km2 within 150 km (distance km, km2): %s' % (n, o, r['site'], sh, p['share'], ' '.join(t), G.H[c[:, 0], c[:, 1]].mean(), sorted(far)[:4]))
st = [p for p in prow if p['strict']]; import collections; print('strict patches by year', collections.Counter(p['time'].year for p in st), 'in 9992:', sum(p['orbit'] == 9992 for p in st), 'loose in 9992', sum(p['orbit'] == 9992 for p in prow), 'depth>=60', sum(p['depth'] >= 60 for p in st), 'loose-only depth>=60', sum(p['depth'] >= 60 and not p['strict'] for p in prow)); print('strict: median area', np.median([p['area'] for p in st]), 'median depth', np.median([p['depth'] for p in st]), 'height>2 km share', np.mean([G.H[p['ry'], p['rx']] > 2 for p in st]))
