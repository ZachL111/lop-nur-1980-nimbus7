import sys, time, datetime as dt; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import *; from rt import *
R = {k: RT(thin=k) for k in (1, 10, 20)}; t = dt.datetime(1980,10,16,7); d = []; rng = np.random.default_rng(0); tm = {k: 0 for k in R}
for _ in range(40):
    la, lo = rng.uniform(29, 53), rng.uniform(67, 123); ze = rng.uniform(0, 74); T = column(load('t', t), la, lo); q = column(load('q', t), la, lo); z = column(height(t), la, lo); r = []
    for k in R: a = time.time(); r.append(R[k].profile(T, q, z, ze, 850.)); tm[k] += time.time() - a
    d.append(r)
d = np.array(d); print('thin 10 - full: %.3f +- %.3f ; thin 20 - full: %.3f +- %.3f' % ((d[:, 1] - d[:, 0]).mean(), (d[:, 1] - d[:, 0]).std(), (d[:, 2] - d[:, 0]).mean(), (d[:, 2] - d[:, 0]).std()), {k: '%.1f ms' % (v / 40 * 1e3) for k, v in tm.items()})
