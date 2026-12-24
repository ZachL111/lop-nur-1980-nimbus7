import sys, json, glob, datetime as dt; W = 'indep2/work/'; sys.path.insert(0, W)
import numpy as np
import era as E
from era import dist
from obsmap import simulate, prepare, cells
from rt import RT
from part1 import ratio
z = np.load(W + 'part2b.npz'); J = json.load(open(W + 'part2b.json')); b = z['b']; G = z['G']; des = lambda sec, T: np.stack([np.ones_like(sec), sec - 2., (T - 240.) / 10.], 1); out = {}
pts = json.load(open(W + 'places_true.json')); M0 = np.load(W + 'M_levels.npy'); kind = np.array([p[0] for p in pts]); K, CL = kind == 'cloud', kind == 'clear'; LA, LO = 40.214, 91.693
def load(n, d=W, lim=-5.):
    q = np.load(d + 'cells_%05d.npz' % n); c = {k: q[k] for k in q.files if k not in ('hour', 't0')}; m = (c['dmin'] >= lim) & np.isfinite(c['sim'][:, 0]) & (c['zt'] < 3500); c = {k: v[m] for k, v in c.items()}; c['d'] = c['T67'] - c['sim'][:, 0]; c['a'] = c['d'] - des(1 / np.cos(np.radians(c['zen'])), c['sim'][:, 0]) @ b; return c
# 1 both edges of the scan
E1 = []
for g in G:
    p = pts[int(g[9])]; c = load(int(g[0])); r = dist(p[6], p[7], c['lat'], c['lon']); m = (r >= 100) & (r <= 300) & (c['zen'] >= 65) & (c['zen'] <= 74); E1.append((g[0], c['a'][m].mean(), c['j'][m].mean(), c['sim'][m, 0].mean(), c['rh'][m, 0].mean(), c['zt'][m].mean(), c['rh'][m, 2].mean(), c['lat'][m].mean(), c['lon'][m].mean()))
E1 = np.array(E1)
def perpass(m): u = np.unique(E1[m, 0]); return np.array([E1[m & (E1[:, 0] == o), 1].mean() for o in u])
for lab, m in (('start of scan (east, as the point)', E1[:, 2] < 92), ('end of scan (west)', E1[:, 2] > 92)): v = perpass(m); out[lab] = dict(passes=len(v), mean=float(v.mean()), sd=float(v.std(ddof=1)), rank=float((v < J['poi_ring']['a']).mean())); print('1. %s: %d passes, mean anomaly %+.2f, sd %.2f, share below the point region %.2f' % (lab, len(v), v.mean(), v.std(ddof=1), out[lab]['rank']))
# 2 rings that look like the point region
P = J['poi_ring']; east = E1[:, 2] < 92
for lab, m in (('same edge, computed T within 3 K', east & (np.abs(E1[:, 3] - P['S']) < 3)), ('same edge, ground below 2000 m', east & (E1[:, 5] < 2000)), ('same edge, RHi 7-11 km 30-60 %', east & (E1[:, 4] > 30) & (E1[:, 4] < 60))):
    if m.sum() > 4: v = perpass(m); out[lab] = dict(passes=len(v), mean=float(v.mean()), sd=float(v.std(ddof=1)), anomaly=float(P['a'] - v.mean()), rank=float((v < P['a']).mean())); print('2. %s: %d passes, mean %+.2f sd %.2f -> anomaly %+.2f, rank %.2f' % (lab, len(v), v.mean(), v.std(ddof=1), P['a'] - v.mean(), out[lab]['rank']))
# 3 point region: ERA5 between the hours, full spectral resolution, factor from the full calculation
c = load(9992); r = dist(LA, LO, c['lat'], c['lon']); m = (r >= 100) & (r <= 300) & (c['zen'] >= 65) & (c['zen'] <= 74); s = {k: v[m] for k, v in c.items()}; rt = RT(thin=5); h6, h7 = dt.datetime(1980, 10, 16, 6), dt.datetime(1980, 10, 16, 7); f = (34.25) / 60.
base = simulate(s, h7, rt)[0]; mix = lambda x: x(h6) * (1 - f) + x(h7) * f; F = (mix(lambda h: E.load('t', h)), np.exp(mix(lambda h: np.log(np.maximum(E.load('q', h), 1e-7)))), mix(E.height)); mid = simulate(s, h7, rt, F)[0]; early = simulate(s, h6, rt)[0]
print('3. computed temperature of the region: 07 UTC %.2f, 06:34 %.2f, 06 UTC %.2f' % (base[:, 0].mean(), mid[:, 0].mean(), early[:, 0].mean())); out['time'] = dict(h07=float(base[:, 0].mean()), h0634=float(mid[:, 0].mean()), h06=float(early[:, 0].mean()))
T, q, zz = E.load('t', h7), np.maximum(E.load('q', h7), 1e-7), E.height(h7); fs = np.array([.4, .5, .6, .7, .8, .9, 1., 1.15, 1.3, 1.5, 1.75, 2., 2.5, 3.]); cur = {}
from obsmap import slant
y = np.clip(((s['lat'] - 28) / .25), 0, 103.99).astype(int); x = np.clip(((s['lon'] - 66) / .25), 0, 255.99).astype(int); hk = zz[:, y, x].T / 1e3; Ts, qs, zs = slant(T, s['lat'], s['lon'], s['zen'], s['az'], hk), np.exp(slant(np.log(q), s['lat'], s['lon'], s['zen'], s['az'], hk)), slant(zz, s['lat'], s['lon'], s['zen'], s['az'], hk)
for lab, fn in (('7-11 km', lambda f: (lambda h: np.where((h >= 7) & (h <= 11), f, 1.))), ('above 7 km', lambda f: (lambda h: np.where(h >= 7, f, 1.))), ('5-11 km', lambda f: (lambda h: np.where((h >= 5) & (h <= 11), f, 1.))), ('whole column', lambda f: (lambda h: f + 0 * h)), ('below 7 km', lambda f: (lambda h: np.where(h < 7, f, 1.)))):
    cur[lab] = np.array([np.mean([rt.profile(Ts[a], qs[a], z=zs[a], zen=s['zen'][a], psurf=850., tsurf=s['T11'][a], fac=fn(ff)) for a in range(0, len(Ts), 2)]) for ff in fs]); cur[lab] -= cur[lab][6]
a0, sg = J['anomaly'], J['sigma']; out['curve'] = {}
for lab, v in cur.items():
    g = lambda t: float(np.exp(np.interp(-t, -v, np.log(fs)))) if v.min() < t < v.max() else (float('nan')); out['curve'][lab] = dict(factor=g(a0), minus=g(a0 + sg), plus=g(a0 - sg), lo=g(a0 + 1.645 * sg), hi=g(a0 - 1.645 * sg)); print('4. factor if the difference lies in %-12s: %.2f  (1 sigma %.2f to %.2f, 5-95 %% %.2f to %.2f)' % (lab, g(a0), g(a0 + sg), g(a0 - sg), g(a0 + 1.645 * sg), g(a0 - 1.645 * sg)))
Tb, zm, w, sf = rt.profile(Ts[0], qs[0], z=zs[0], zen=s['zen'][0], psurf=850., tsurf=s['T11'][0], weights=True); tot = sum(rt.profile(Ts[a], qs[a], z=zs[a], zen=s['zen'][a], psurf=850., tsurf=s['T11'][a], weights=True)[2] for a in range(len(Ts))) / len(Ts); print('   share of the signal from below 5, 5-7, 7-11, above 11 km: %.2f %.2f %.2f %.2f' % tuple(tot[k].sum() for k in ((zm < 5), (zm >= 5) & (zm < 7), (zm >= 7) & (zm <= 11), zm > 11))); out['signal_share'] = [float(tot[k].sum()) for k in ((zm < 5), (zm >= 5) & (zm < 7), (zm >= 7) & (zm <= 11), zm > 11)]
# 5 how much of the correction has to be real before the point crosses the limit
hi0 = 68.22195527829832; A = z['A']; Fz = z['F']; out['shrink'] = []
for lam in (0, .25, .5, .75, 1.):
    row = [lam]
    for k in (0, 1):
        f_ = np.where(np.isfinite(Fz[:, k]), Fz[:, k], 1.) ** lam; mc = M0 * f_; lim = float(np.percentile(mc[K], 20)); pt = float(hi0 * np.exp(lam * P['a'] / P['Ju' if k == 0 else 'Ja'])); rr = ratio(mc[CL], mc[K], lim); row += [lim, pt, rr['dry']['ratio']]
    out['shrink'].append(row); print('5. share of the differences taken as real %.2f: 7-11 km: limit %.1f point %.1f ratio %.2f | whole column: limit %.1f point %.1f ratio %.2f' % tuple(row))
# 6 clouds in air that ERA5 calls as dry as at the point
th = 59.504361115216575; dry = K & (M0 <= th); has = np.isfinite(A); out['dry_clouds'] = dict(n=int(dry.sum()), with_factor=int((dry & has).sum()), mean_anomaly=float(A[dry & has].mean()), se=float(A[dry & has].std(ddof=1) / np.sqrt(len(np.unique([pts[i][1] for i in np.where(dry & has)[0]])))), other=float(A[K & ~dry & has].mean())); mc = M0 * np.where(np.isfinite(Fz[:, 0]), Fz[:, 0], 1.); out['dry_clouds']['still_dry_after_correction'] = int((mc[dry] <= th).sum()); print('6.', out['dry_clouds'])
json.dump(out, open(W + 'checks.json', 'w'), indent=1); np.savez(W + 'checks.npz', E1=E1, **{'cur_' + k.replace(' ', '_'): v for k, v in cur.items()}, fs=fs, w=tot, zm=zm)
