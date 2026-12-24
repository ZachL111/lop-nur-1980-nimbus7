import sys; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, patches as P, run as RN
from scipy.ndimage import gaussian_filter1d
s, A = RN.stack('terrain', 'near')
for y in (1979, 1980, 1981):
    st = {o: s[o] for o in s if s[o]['year'] == y}; U, sh, cl = P.usual(st, {o: st[o]['D'] for o in st}); out = []
    for o in st:
        d = (st[o]['T'] - U); D = st[o]['D']; m = np.isfinite(d); c = np.isfinite(d) & (D < 10); h, e = np.histogram(d[m], np.arange(-60, 25.5, .5)); hs = gaussian_filter1d(h.astype(float), 3); x = (e[1:] + e[:-1]) / 2; w = x > -20; mode = x[w][hs[w].argmax()]; out.append((o, st[o]['doy'], round(sh[o], 1), round(float(np.median(d[c]) + 4), 1), round(float(mode), 1), round(float(np.percentile(d[m], 75)), 1), round(float((d[m] > sh[o] - 12).mean()), 2), round(float((d[m] > mode - 12).mean()), 2)))
    print(y, 'orbit, day, shift now, median+4, mode of T-U, 75th pct, clear share now, clear share with mode'); 
    for r in out: print('  ', *r)
