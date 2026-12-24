import sys, pickle; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, patches as P, run as RN
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s, A = RN.stack('terrain', 'near'); fig, ax = plt.subplots(3, 2, figsize=(17, 14)); ext = (G.X0, G.X0 + 10 * G.NX, G.Y0, G.Y0 + 10 * G.NY)
for k, y in enumerate((1979, 1980, 1981)):
    st = {o: s[o] for o in s if s[o]['year'] == y}; U, sh, cl = P.usual(st, {o: st[o]['D'] for o in st}); v = np.array(list(sh.values())); c = np.array(list(cl.values())); print(y, 'passes', len(st), 'shift range', v.min().round(1), v.max().round(1), 'sd', v.std().round(1), 'first/last third', v[:15].mean().round(1), v[-15:].mean().round(1), 'median clear cell below usual', np.nanmedian(c).round(1), np.nanmin(c).round(1), np.nanmax(c).round(1), 'cells without U in core', int(np.isnan(U[G.CORE]).sum()))
    dd = np.concatenate([(st[o]['T'] - U - sh[o])[(st[o]['D'] < 5)] for o in st]); print('   T minus usual where D < 5 K: percentiles 2, 16, 50, 84, 98:', np.nanpercentile(dd, [2, 16, 50, 84, 98]).round(1)); print('   share of observed core cells clear by the scene rule (> usual - 12):', np.mean(np.concatenate([(st[o]['T'] - U - sh[o] >= -12)[np.isfinite(st[o]['T']) & G.CORE] for o in st])).round(3))
    im = ax[k, 0].imshow(U + 0, origin='lower', extent=ext, cmap='inferno', vmin=255, vmax=310); ax[k, 0].contour(G.XC, G.YC, G.LAKE, [.5], colors='cyan', linewidths=.6); ax[k, 0].set_title('usual clear %d' % y); plt.colorbar(im, ax=ax[k, 0], shrink=.7); im = ax[k, 1].imshow(U + 6.5 * G.H, origin='lower', extent=ext, cmap='inferno', vmin=280, vmax=320); ax[k, 1].set_title('usual clear + 6.5 h'); plt.colorbar(im, ax=ax[k, 1], shrink=.7)
plt.tight_layout(); plt.savefig('log/usual.png', dpi=60)
# sign of the height shift
for a in A:
    if a['trial'] and a['orbit'] == 4726 and a['site'] in ('S01', 'S18'):
        z = np.load(tape.WORK + 'cache/terrain/g_04726.npz'); x, y = G.fwd(*[float(q) for q in {'S01': (38.6, 78.6), 'S18': (43.6, 108.6)}[a['site']]]); i, j = int((y - G.Y0) // 10), int((x - G.X0) // 10); print(a['site'], 'away vector', z['ex'][i, j], z['ey'][i, j], 'zen', z['zen'][i, j], 'site x,y', round(x), round(y), 'area centre x,y', (a['area'].mean(0)[::-1] * 10 + [G.X0, G.Y0]).round(), 'end lat/lon mean -> x', np.mean(G.fwd(a['end'][0], a['end'][1])[0]).round())
