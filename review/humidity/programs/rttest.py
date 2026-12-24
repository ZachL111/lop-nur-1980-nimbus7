import sys, time, datetime as dt; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import *; from rt import *
R1, R5 = RT(thin=1), RT(thin=5); t = dt.datetime(1980,10,16,7)
for la, lo in ((40.2, 91.4), (35., 80.), (50., 110.), (30., 120.)):
    T = column(load('t', t), la, lo); q = column(load('q', t), la, lo); z = column(height(t), la, lo); ps = 850.
    for ze in (0, 50, 70.):
        a = time.time(); Tb, zm, w, sf = R1.profile(T, q, z, ze, ps, weights=True); b = time.time(); c = R5.profile(T, q, z, ze, ps); d = time.time(); i = np.argsort(zm); cw = np.cumsum(w[i]); up = lambda f: R5.profile(T, q, z, ze, ps, fac=f)
        print('%.1fN %.1fE zen %2.0f: %.2f K (thin %.2f, %.0f/%.0f ms) half of the signal below %.1f km, 10-90 %% %.1f-%.1f km, surface share %.3f | q x1.2: whole column %+.2f, 7-11 km %+.2f, below 7 km %+.2f, above 11 km %+.2f K' % (la, lo, ze, Tb, c, 1e3 * (b - a), 1e3 * (d - b), np.interp(.5, cw, zm[i]), np.interp(.1, cw, zm[i]), np.interp(.9, cw, zm[i]), sf, up(lambda h: 1.2) - c, up(lambda h: np.where((h >= 7) & (h <= 11), 1.2, 1.)) - c, up(lambda h: np.where(h < 7, 1.2, 1.)) - c, up(lambda h: np.where(h > 11, 1.2, 1.)) - c))
