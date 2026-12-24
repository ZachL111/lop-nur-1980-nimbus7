"""ERA5 against the 6.7 um channel: general error, region of the point of interest, clouds and clear rows."""
import sys, os, json, glob, datetime as dt; W = 'indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import dist, nearest_hour
from thir import orbit, zen_of_gamma, unit, FILES
from part1 import ratio
DIR = sys.argv[1] if len(sys.argv) > 1 else W; DLIM = float(sys.argv[2]) if len(sys.argv) > 2 else -5.; TAG = sys.argv[3] if len(sys.argv) > 3 else ''
LAT0, LON0 = 40.214, 91.693; L12 = np.log(1.2); rng = np.random.default_rng(1); out = {}
C = {}
for f in sorted(glob.glob(DIR + 'cells_*.npz')):
    z = np.load(f); c = {k: z[k] for k in z.files if k not in ('hour', 't0')}; m = (c['dmin'] >= DLIM) & np.isfinite(c['sim'][:, 0]) & (c['zt'] < 3500); c = {k: v[m] for k, v in c.items()}
    if m.sum(): c['d'] = c['T67'] - c['sim'][:, 0]; c['Ja'], c['Ju'] = (c['sim'][:, 1] - c['sim'][:, 0]) / L12, (c['sim'][:, 2] - c['sim'][:, 0]) / L12; c['sec'] = 1 / np.cos(np.radians(c['zen'])); C[int(f[-9:-4])] = c
print('passes with clear cells', len(C), 'cells', sum(len(c['d']) for c in C.values()))
pts = json.load(open(W + 'places_true.json')); M0 = np.load(W + 'M_levels.npy'); kind = np.array([p[0] for p in pts]); K, CL = kind == 'cloud', kind == 'clear'
track = {}
def zen_at(n, la, lo):
    if n not in track:
        o = orbit(n); a, b = o['lat'][:, 46], o['lon'][:, 46]; ok = np.isfinite(a) & (a > 10) & (a < 70) & (np.abs((b - 95 + 180) % 360 - 180) < 70); track[n] = unit(a[ok], b[ok])
    return float(zen_of_gamma(2 * np.arcsin(np.linalg.norm(track[n] - unit(la, lo), axis=-1).min() / 2)))
# ---- reference: one value per clear row of places.csv, cells within 75 km
R = []
for i, p in enumerate(pts):
    if p[0] != 'clear' or p[1] not in C: continue
    c = C[p[1]]; r = dist(p[6], p[7], c['lat'], c['lon']); m = (r < 75) & (c['zen'] < 74)
    if m.sum(): R.append((i, p[1], c['d'][m].mean(), c['sec'][m].mean(), c['sim'][m, 0].mean(), c['zen'][m].mean(), m.sum(), c['rh'][m, 0].mean(), c['T67'][m].mean(), c['lat'][m].mean(), c['lon'][m].mean()))
R = np.array(R); print('reference places', len(R), 'passes', len(np.unique(R[:, 1])))
def design(sec, T): return np.stack([np.ones_like(sec), sec - 2., (T - 240.) / 10.], 1)
def robust(X, y, it=30):
    w = np.ones(len(y))
    for _ in range(it): b = np.linalg.lstsq(X * w[:, None], y * w, rcond=None)[0]; r = y - X @ b; s = 1.4826 * np.median(np.abs(r - np.median(r))); w = np.sqrt(np.where(np.abs(r) < 4.685 * s, (1 - (r / 4.685 / s) ** 2) ** 2, 0))
    return b, s
b, s = robust(design(R[:, 3], R[:, 4]), R[:, 2]); u = np.unique(R[:, 1]); bb = []
for _ in range(500):
    q = np.concatenate([np.where(R[:, 1] == o)[0] for o in rng.choice(u, len(u))]); bb.append(robust(design(R[q, 3], R[q, 4]), R[q, 2], 8)[0])
be = np.std(bb, 0); print('general error: d = %.2f(%.2f) %+.2f(%.2f) (sec-2) %+.2f(%.2f) (Tcalc-240)/10, scatter of single places %.2f K' % (b[0], be[0], b[1], be[1], b[2], be[2], s))
sl = np.polyfit(R[:, 4], R[:, 8], 1); print('measured against computed at the reference places: r %.3f slope %.2f, mean d %.2f sd %.2f' % (np.corrcoef(R[:, 4], R[:, 8])[0, 1], sl[0], R[:, 2].mean(), R[:, 2].std()))
zb = [(a, z, int(m.sum()), float(np.median(R[m, 2])), float(np.std(R[m, 2]))) for a, z in ((0, 20), (20, 35), (35, 50), (50, 60), (60, 66), (66, 74)) for m in [(R[:, 5] >= a) & (R[:, 5] < z)] if m.sum() > 3]; print('  by view angle', [(a, z, n, round(x, 2), round(y, 2)) for a, z, n, x, y in zb])
for c in C.values(): c['a'] = c['d'] - design(c['sec'], c['sim'][:, 0]) @ b
out['general'] = dict(coef=b.tolist(), err=be.tolist(), scatter=float(s), places=len(R), passes=len(u), mean=float(R[:, 2].mean()), sd=float(R[:, 2].std()), r=float(np.corrcoef(R[:, 4], R[:, 8])[0, 1]), slope=float(sl[0]), by_angle=zb)
# ---- regional means: ring 100-300 km, angle window
def ring(n, la, lo, z0=None, zlo=None, zhi=None, need=5):
    if n not in C: return None
    c = C[n]; r = dist(la, lo, c['lat'], c['lon']); m = (r >= 100) & (r <= 300) & ((np.abs(c['zen'] - z0) <= 6) if z0 is not None else ((c['zen'] >= zlo) & (c['zen'] <= zhi)))
    if m.sum() < need: return None
    return dict(a=float(c['a'][m].mean()), n=int(m.sum()), Ja=float(c['Ja'][m].mean()), Ju=float(c['Ju'][m].mean()), sd=float(c['a'][m].std()), d=float(c['d'][m].mean()), T=float(c['T67'][m].mean()), S=float(c['sim'][m, 0].mean()), zen=float(c['zen'][m].mean()), rh=float(c['rh'][m, 0].mean()), rlow=float(c['rh'][m, 2].mean()))
P = ring(9992, LAT0, LON0, zlo=65, zhi=74); print('point of interest ring', {k: round(v, 2) for k, v in P.items()})
# the same ring at other places: every pass, centres = clear or cloudy places with view angle 68-73
G = []
for i, p in enumerate(pts):
    z0 = float(p[5]) if p[0] == 'cloud' else zen_at(p[1], p[6], p[7])
    if 67 <= z0 <= 73.5:
        g = ring(p[1], p[6], p[7], zlo=65, zhi=74, need=10)
        if g: G.append((p[1], g['a'], g['n'], g['Ja'], g['Ju'], g['d'], g['T'], g['S'], g['rh'], i))
G = np.array(G); print('rings at other places near 70 degrees: %d in %d passes, mean anomaly %+.2f, sd %.2f' % (len(G), len(np.unique(G[:, 0])), G[:, 1].mean(), G[:, 1].std())); pm = np.array([G[G[:, 0] == o, 1].mean() for o in np.unique(G[:, 0])]); print('   one value per pass: mean %+.2f sd %.2f  percentiles 5/25/50/75/95' % (pm.mean(), pm.std()), np.percentile(pm, (5, 25, 50, 75, 95)).round(2))
sig = float(pm.std(ddof=1)); a0 = P['a'] - pm.mean(); out['poi_ring'] = P; out['rings_70'] = dict(n=len(G), passes=len(pm), mean=float(pm.mean()), sd=sig, all_sd=float(G[:, 1].std()), percentile_of_point=float((pm < P['a']).mean()))
print('anomaly of the region against rings at the same angle: %+.2f +- %.2f K (rank %.2f)' % (a0, sig, (pm < P['a']).mean()))
fac = {}
for lab, J in (('7-11 km only', P['Ju']), ('whole column', P['Ja'])): x = np.exp((a0 + sig * np.array([0, 1, -1, 1.645, -1.645])) / J); fac[lab] = dict(J=J, factor=float(x[0]), one_sigma=sorted([float(x[1]), float(x[2])]), five_95=sorted([float(x[3]), float(x[4])])); print('   factor on ERA5 humidity, %s (%.1f K per e-fold): %.2f (1 sigma %.2f-%.2f, 5-95 %% %.2f-%.2f)' % (lab, J, x[0], *fac[lab]['one_sigma'], *fac[lab]['five_95']))
out['anomaly'] = a0; out['sigma'] = sig; out['factor'] = fac
# same pass, other regions
c = C[9992]; r = dist(LAT0, LON0, c['lat'], c['lon']); sm = [(lab, int(m.sum()), float(c['a'][m].mean()), float(c['a'][m].std())) for lab, m in (('100-300 km, 65-74', (r >= 100) & (r <= 300) & (c['zen'] >= 65) & (c['zen'] <= 74)), ('0-150 km', (r < 150)), ('300-600 km, 65-74', (r > 300) & (r <= 600) & (c['zen'] >= 65) & (c['zen'] <= 74)), ('beyond 600 km, 65-74', (r > 600) & (c['zen'] >= 65) & (c['zen'] <= 74)), ('beyond 600 km, 50-65', (r > 600) & (c['zen'] >= 50) & (c['zen'] < 65)), ('all below 50', c['zen'] < 50)) if m.sum()]; out['same_pass'] = sm; print('same pass:', [(x[0], x[1], round(x[2], 2), round(x[3], 2)) for x in sm])
# ---- pass offset against regional differences
po = np.array([np.median(c['a']) for c in C.values() if len(c['a']) > 100]); print('median anomaly of whole passes: sd %.2f, this pass %+.2f' % (po.std(), np.median(C[9992]['a']))); out['pass_medians'] = dict(sd=float(po.std()), this_pass=float(np.median(C[9992]['a'])))
# ---- same comparison at clouds and clear rows
F = np.full((len(pts), 2), np.nan); A = np.full(len(pts), np.nan); Zp = np.full(len(pts), np.nan)
for i, p in enumerate(pts):
    z0 = float(p[5]) if p[0] == 'cloud' else zen_at(p[1], p[6], p[7]); Zp[i] = z0; g = ring(p[1], p[6], p[7], z0=z0)
    if g: A[i] = g['a']; F[i] = np.exp(g['a'] / g['Ju']), np.exp(g['a'] / g['Ja'])
has = np.isfinite(A); print('factor available: clouds %d of %d, clear rows %d of %d' % ((has & K).sum(), K.sum(), (has & CL).sum(), CL.sum())); print('mean anomaly: clouds %+.2f (sd %.2f), clear rows %+.2f (sd %.2f); driest fifth of the clouds %+.2f, clouds near the limit %+.2f' % (A[has & K].mean(), A[has & K].std(), A[has & CL].mean(), A[has & CL].std(), np.nanmean(A[K & (M0 < np.percentile(M0[K], 20))]), np.nanmean(A[K & (M0 > 60) & (M0 < 90)])))
five = np.array([59.504361115216575, 68.22195527829832, 65.65543119071563, 61.221996333523705, 60.207527526384226]); hi0 = five.max(); res = {}
for k, lab in ((0, '7-11 km only'), (1, 'whole column')):
    f = np.where(np.isfinite(F[:, k]), F[:, k], 1.); mc = M0 * f; J = P['Ju' if k == 0 else 'Ja']; fp = np.exp(P['a'] / J); fpg = np.exp(a0 / J)
    for sub, sel in (('all, 1 where missing', np.ones(len(pts), bool)), ('only places with a factor', has)):
        lim = float(np.percentile(mc[K & sel], 20)); l0 = float(np.percentile(M0[K & sel], 20)); rr = ratio(mc[CL & sel], mc[K & sel], lim); lo, hi = sorted(np.exp((P['a'] + np.array([1.645, -1.645]) * sig) / J)); need = lim / hi0; x = np.log(need) * J; pr = float(0.5 * (1 + __import__('math').erf((P['a'] - x) / sig / np.sqrt(2)))) ; res[lab + ' | ' + sub] = dict(limit=lim, limit_uncorrected=l0, point=float(hi0 * fp), factor_point=float(fp), range_5_95=[float(hi0 * lo), float(hi0 * hi)], dry=bool(hi0 * fp < lim), prob_at_or_above=1 - pr, dry_ratio=rr['dry']['ratio'], humid_ratio=rr['humid']['ratio'])
        print('%-13s %-26s limit %.1f (uncorrected %.1f)  point %.1f (5-95 %% %.1f-%.1f)  %s  chance at or above the limit %.2f  ratio dry %.2f humid %.2f' % (lab, sub, lim, l0, hi0 * fp, hi0 * lo, hi0 * hi, 'dry' if hi0 * fp < lim else 'not dry', 1 - pr, rr['dry']['ratio'], rr['humid']['ratio']))
out['corrected'] = res; out['anomaly_clouds'] = dict(n=int((has & K).sum()), mean=float(A[has & K].mean()), sd=float(A[has & K].std())); out['anomaly_clear'] = dict(n=int((has & CL).sum()), mean=float(A[has & CL].mean()), sd=float(A[has & CL].std()))
np.savez(W + 'part2b%s.npz' % TAG, R=R, G=G, pm=pm, A=A, F=F, Zp=Zp, b=b); json.dump(out, open(W + 'part2b%s.json' % TAG, 'w'), indent=1)
