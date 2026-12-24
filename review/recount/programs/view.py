import sys; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, time
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
orb = [int(a) for a in sys.argv[2:]]; fig, ax = plt.subplots(len(orb), 1, figsize=(15, 7.6 * len(orb)), squeeze=False)
for a, o in zip(ax[:, 0], orb):
    t0 = time.time(); g = G.resample(o); print(o, 'time %.1f' % (time.time() - t0), 'observed core', np.isfinite(g['near'])[G.CORE].mean(), 'near-mean rms', np.nanstd(g['near'] - g['mean']), 'rows', g['row'].min(), g['row'].max())
    ext = (G.X0, G.X0 + 10 * G.NX, G.Y0, G.Y0 + 10 * G.NY); im = a.imshow(g['near'], origin='lower', extent=ext, cmap='gray_r', vmin=225, vmax=305, interpolation='nearest'); a.contour(G.XC, G.YC, G.LAKE, [.5], colors='cyan', linewidths=.8); a.contour(G.XC, G.YC, G.H, [2.5], colors='orange', linewidths=.5); a.contour(G.XC, G.YC, G.CORE, [.5], colors='r', linewidths=.6); a.set_title('%d' % o); plt.colorbar(im, ax=a, shrink=.7)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=75)
