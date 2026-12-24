import sys; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G
def g(o): z = np.load(tape.WORK + 'cache/terrain/g_%05d.npz' % o); return z['near'], z['zen']
tab = tape.read([f for f in tape.files() if 'o09923' in f][0])['tab115']
cnt = lambda T: np.interp(T, tab[3:255], np.arange(3, 255))
for a, b in ((9922, 9923), (9908, 9909), (9936, 9937), (10005, 10006), (9825, 9826), (4878, 4879), (14828, 14829)):
    A, B = g(a)[0], g(b)[0]; m = np.isfinite(A) & np.isfinite(B); x, y = cnt(A[m]), cnt(B[m]); print(a, b, 'common cells', m.sum(), 'counts of the second at given counts of the first:', [(q, round(float(np.median(y[np.abs(x - q) < 4])), 0)) for q in (30, 45, 60, 80, 100, 120, 140, 155, 170) if (np.abs(x - q) < 4).sum() > 60])
for n in ('o09922', 'o09923', 'o09936', 'o09909', 'o09908'):
    o = tape.read([f for f in tape.files() if n in f][0]); hk = o['hk']; print(n, 'housekeeping median (3 housing T, motor, electronics, 2 bolometer T, 2 space, 2 housing counts)', np.median(hk, 0), 'max count', np.percentile(o['c115'][o['c115'] < 255], [50, 99, 99.9]))
# warmest level of every pass: 99th percentile of counts in the region
import os
v = []
for f in sorted(os.listdir(tape.WORK + 'cache/terrain')):
    if f.startswith('g_'): z = np.load(tape.WORK + 'cache/terrain/' + f); T = z['near'][G.CORE & (G.CLON < 88)]; v.append((int(f[2:7]), np.nanpercentile(T, 98)))
v = np.array(v); m = np.median(v[:, 1]); print('98th percentile of T west of 88 E: median %.1f, 5-95 %% %s' % (m, np.percentile(v[:, 1], [5, 95]).round(1)), 'lowest', sorted([(round(float(b), 1), int(a)) for a, b in v])[:12])
