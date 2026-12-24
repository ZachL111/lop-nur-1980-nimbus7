"""where does the 6.7 um sample lie among the 11.5 um samples?  correlation of high-pass filtered images, several passes, by part of the scan"""
import sys; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np
from scipy.ndimage import uniform_filter1d
from thir import *
DS = np.arange(-4, 4.01, .5); acc = {k: np.zeros((len(DS), 5)) for k in range(6)}
def feed(a, x, y):
    ok = np.isfinite(x) & np.isfinite(y); x, y = x[ok], y[ok]; return np.array([len(x), x.sum(), y.sum(), (x * x).sum(), (y * y).sum()]), (x * y).sum()
CC = np.zeros((6, len(DS), 6))
for n in sorted(FILES)[::13] + [9992]:
    o = orbit(n); T = o['T11'].copy(); Y = o['T67'].copy(); p = np.isfinite(o['lat'][:, 46]) & (o['lat'][:, 46] > 20) & (o['lat'][:, 46] < 60) & (np.abs((o['lon'][:, 46] - 98 + 180) % 360 - 180) < 45); idx = np.where(p)[0]
    if len(idx) < 100: continue
    T, Y = T[idx], Y[idx]; bad = ~np.isfinite(Y); T = np.where(np.isfinite(T), T, 230.); Y = np.where(bad, 230., Y); T = uniform_filter1d(T, 3, axis=0, mode='nearest'); k = np.arange(368.); hp = lambda z: z - uniform_filter1d(z, 15, axis=1, mode='nearest')
    for a, d in enumerate(DS):
        x = 2 * np.arange(184) + d; ker = [(-1.7, .4), (-.85, .9), (0, 1.), (.85, .9), (1.7, .4)]; S = sum(w * np.array([np.interp(x + e, k, r) for r in T]) for e, w in ker) / 3.6
        A, B = hp(S), hp(Y)
        for b in range(6):
            s = np.s_[:, 12 + b * 27:12 + b * 27 + 27]; u, v = A[s].ravel(), B[s].ravel(); ok = ~bad[s].ravel(); u, v = u[ok], v[ok]; CC[b, a] += [len(u), u.sum(), v.sum(), (u * u).sum(), (v * v).sum(), (u * v).sum()]
for b in range(6):
    n, sx, sy, xx, yy, xy = CC[b].T; r = (xy / n - sx * sy / n ** 2) / np.sqrt((xx / n - (sx / n) ** 2) * (yy / n - (sy / n) ** 2)); i = int(np.argmax(r)); f = DS[i] + (.25 * (r[i - 1] - r[i + 1]) / (r[i - 1] - 2 * r[i] + r[i + 1]) if 0 < i < len(DS) - 1 else 0); print('6.7 samples %3d-%3d: best offset %+.2f  r %.3f' % (12 + b * 27, 38 + b * 27, f, r[i]), np.round(r[::2], 3))
