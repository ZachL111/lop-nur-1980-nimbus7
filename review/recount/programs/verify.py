"""Independent checks of my own pieces: (1) surroundings by brute force, (2) predicted area by random draws, (3) distance in the grid against great circles"""
import sys, pickle, datetime as dt; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, patches as P
rng = np.random.default_rng(5); o = 10102; z = np.load(tape.WORK + 'cache/terrain/g_%05d.npz' % o); d = np.load(tape.WORK + 'cache/terrain/d_near_%05d.npz' % o); T = z['near'].astype(float); Tc = T + 6.5 * G.H; e = []
def gc(a, b, c, d): p = np.pi / 180; return 6371.0072 * 2 * np.arcsin(np.sqrt(np.sin((c - a) * p / 2) ** 2 + np.cos(a * p) * np.cos(c * p) * np.sin((d - b) * p / 2) ** 2))
for _ in range(60):
    i, j = rng.integers(0, G.NY), rng.integers(0, G.NX)
    if not G.CORE[i, j]: continue
    r = gc(G.CLAT[i, j], G.CLON[i, j], G.CLAT, G.CLON); m = (r <= 150) & np.isfinite(Tc); 
    if m.sum() < .3 * 709: continue
    e.append((np.percentile(Tc[m], 80) - d['S'][i, j], (r <= 150).sum()))
e = np.array(e); print('80th percentile with true distances minus mine: n %d, rms %.2f K, largest %.2f K; cells in 150 km %d to %d (disc 709)' % (len(e), np.sqrt((e[:, 0] ** 2).mean()), np.abs(e[:, 0]).max(), e[:, 1].min(), e[:, 1].max()))
# (2) predicted area with random draws and a separate trajectory code
A = [a for q in range(5) for a in pickle.load(open(tape.WORK + 'cache/terrain/areas_%d.pkl' % q, 'rb')) if a['trial'] and a['area'] is not None and all(v == 'ok' for v in a['wind'].values())]; import csv; S = {s['site']: (float(s['lat']), float(s['lon'])) for s in csv.DictReader(open(tape.INP + 'sites.csv'))}
from scipy.interpolate import RegularGridInterpolator as RGI
for a in [A[k] for k in rng.integers(0, len(A), 6)]:
    la0, lo0 = S[a['site']]; n = 40000; h = rng.uniform(5, 18, n) * 1000; dl = rng.uniform(0, 600, n); t0 = a['time'] - dt.timedelta(seconds=7425); mid = a['time'] - dt.timedelta(seconds=3712.5); h0 = mid.replace(minute=0, second=0, microsecond=0); u_, v_ = {}, {}; lat = np.arange(105) * .25 + 28; lon = np.arange(257) * .25 + 66; F = {}
    for k in (0, 1):
        s = (h0 + dt.timedelta(hours=k)).strftime('%Y%m%d%H'); F[k] = {v: np.load(tape.INP + 'era5/%s_%s.npy' % (v, s)) for v in 'uvz'}
    sla = la0 + rng.normal(0, 10, n) / 111.195; slo = lo0 + rng.normal(0, 10, n) / 111.195 / np.cos(np.radians(la0)); eu, ev = rng.normal(0, 2.5, n), rng.normal(0, 2.5, n); la, lo = sla.copy(), slo.copy(); t = dl.copy(); ns = 20; stp = (7425 - dl) / ns
    def w(la, lo, t, h):
        fr = np.clip(((t0 - h0).total_seconds() + t) / 3600, 0, 1); r = []
        for k in (0, 1):
            i = np.rint((la - 28) * 4).astype(int).clip(0, 104); j = np.rint((lo - 66) * 4).astype(int).clip(0, 256); Z = F[k]['z'][:, i, j] / 9.80665; U, V = F[k]['u'][:, i, j], F[k]['v'][:, i, j]; r.append([np.array([np.interp(h[q], Z[::-1, q], X[::-1, q]) for q in range(len(h))]) for X in (U, V)])
        return r[0][0] * (1 - fr) + r[1][0] * fr, r[0][1] * (1 - fr) + r[1][1] * fr
    n2 = 4000; la, lo, h, t, stp, eu, ev = la[:n2], lo[:n2], h[:n2], t[:n2], stp[:n2], eu[:n2], ev[:n2]
    for s in range(ns): u, v = w(la, lo, t, h); la = la + (v + ev) * stp / 111195.; lo = lo + (u + eu) * stp / 111195. / np.cos(np.radians(la)); t = t + stp
    g = np.load(tape.WORK + 'cache/terrain/g_%05d.npz' % a['orbit']); x, y = G.fwd(la, lo); i, j = ((y - G.Y0) // 10).astype(int).clip(0, G.NY - 1), ((x - G.X0) // 10).astype(int).clip(0, G.NX - 1); zz = np.nan_to_num(g['zen'][i, j], nan=70.); sh = (h / 1000 - G.H[i, j]) * np.tan(np.radians(zz)); rot = G.ROT[i, j]; de, dn = rng.normal(0, 8, n2), rng.normal(0, 5, n2); x = x + sh * g['ex'][i, j] + de * np.cos(rot) - dn * np.sin(rot); y = y + sh * g['ey'][i, j] + de * np.sin(rot) + dn * np.cos(rot)
    ar = set(map(tuple, a['area'].tolist())); ins = np.mean([(int((yy - G.Y0) // 10), int((xx - G.X0) // 10)) in ar for xx, yy in zip(x, y)]); print(a['orbit'], a['site'], 'share of random puffs inside my 90 %% area: %.3f' % ins, 'cells', len(ar), 'zen %.0f' % a['zen'], 'mean x,y random', x.mean().round(), y.mean().round(), 'mine', np.round(a['mean_end']))
