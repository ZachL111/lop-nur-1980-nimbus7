"""As part2b.py, but the general error is a function of the signed view angle (the two edges of the scan differ) and the computed temperature."""
import sys, os, json, glob, math, datetime as dt; W = 'indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import dist
from part1 import ratio
DIR = sys.argv[1] if len(sys.argv) > 1 else W; DLIM = float(sys.argv[2]) if len(sys.argv) > 2 else -5.; TAG = sys.argv[3] if len(sys.argv) > 3 else ''; L12 = np.log(1.2); LA, LO = 40.214, 91.693; out = {}; rng = np.random.default_rng(2)
C = {}
for f in sorted(glob.glob(DIR + 'cells_*.npz')):
    z = np.load(f); c = {k: z[k] for k in z.files if k not in ('hour', 't0')}; m = (c['dmin'] >= DLIM) & np.isfinite(c['sim'][:, 0]) & (c['zt'] < 3500); c = {k: v[m] for k, v in c.items()}
    if m.sum(): c['d'] = c['T67'] - c['sim'][:, 0]; c['Ja'], c['Ju'] = (c['sim'][:, 1] - c['sim'][:, 0]) / L12, (c['sim'][:, 2] - c['sim'][:, 0]) / L12; c['s'] = np.where(c['j'] < 93, -1, 1) * c['zen']; C[int(f[-9:-4])] = c
ND = np.array([-74., -68, -60, -50, -35, -18, 0, 18, 35, 50, 60, 68, 74])
def design(s, T):
    s = np.clip(s, ND[0], ND[-1]); i = np.clip(np.searchsorted(ND, s) - 1, 0, len(ND) - 2); f = (s - ND[i]) / (ND[i + 1] - ND[i]); X = np.zeros((len(s), len(ND) + 1)); r = np.arange(len(s)); X[r, i] = 1 - f; X[r, i + 1] += f; X[:, -1] = (T - 240) / 10.; return X
oth = [n for n in C if n not in (9992, 9991)]; X = {n: design(C[n]['s'], C[n]['sim'][:, 0]) for n in oth}
def fit(ns, it=8):
    XX = np.vstack([X[n] for n in ns]); y = np.concatenate([C[n]['d'] for n in ns]); w0 = np.concatenate([np.full(len(C[n]['d']), 1 / len(C[n]['d'])) for n in ns]); w = np.ones(len(y))
    for _ in range(it):
        W_ = w * w0; b = np.linalg.solve(XX.T @ (XX * W_[:, None]) + 1e-9 * np.eye(XX.shape[1]), XX.T @ (W_ * y)); r = y - XX @ b; sc = 1.4826 * np.median(np.abs(r - np.median(r))); w = np.where(np.abs(r) < 4.685 * sc, (1 - (r / 4.685 / sc) ** 2) ** 2, 0)
    return b, sc
b, sc = fit(oth); bb = np.array([fit(list(rng.choice(oth, len(oth))), 3)[0] for _ in range(60)]); be = bb.std(0)
print('general error (measured - computed, K) at signed view angle: ' + ' '.join('%+.0f:%.2f(%.2f)' % x for x in zip(ND, b[:-1], be[:-1])) + ' ; %+.2f(%.2f) per 10 K ; scatter of single cells %.2f' % (b[-1], be[-1], sc))
for n, c in C.items(): c['a'] = c['d'] - design(c['s'], c['sim'][:, 0]) @ b
out['general'] = dict(nodes=ND.tolist(), value=b[:-1].tolist(), err=be.tolist(), per10K=float(b[-1]), cells=int(sum(len(C[n]['d']) for n in oth)), passes=len(oth), scatter_cells=float(sc)); allT = np.concatenate([np.stack([C[n]['sim'][:, 0], C[n]['T67']]) for n in oth], 1); out['general'].update(r=float(np.corrcoef(allT)[0, 1]), mean=float((allT[1] - allT[0]).mean()))
pts = json.load(open(W + 'places_true.json')); M0 = np.load(W + 'M_levels.npy'); kind = np.array([p[0] for p in pts]); K, CL = kind == 'cloud', kind == 'clear'; Zp = np.load(W + 'part2b.npz')['Zp']
def sel(n, la, lo, zlo, zhi, side=None, need=5):
    if n not in C: return None
    c = C[n]; r = dist(la, lo, c['lat'], c['lon']); m = (r >= 100) & (r <= 300) & (c['zen'] >= zlo) & (c['zen'] <= zhi)
    if side is not None: m &= (c['s'] * side > 0)
    if m.sum() < need: return None
    q = lambda k: float(c[k][m].mean()); return dict(a=q('a'), n=int(m.sum()), Ja=q('Ja'), Ju=q('Ju'), sd=float(c['a'][m].std()), d=q('d'), T=q('T67'), S=float(c['sim'][m, 0].mean()), zen=q('zen'), rh=float(c['rh'][m, 0].mean()), j=q('j'))
P = sel(9992, LA, LO, 65, 74, -1); out['poi_ring'] = P; print('ring of the point:', {k: round(v, 2) for k, v in P.items()})
G = []
for i, p in enumerate(pts):
    if 67 <= Zp[i] <= 73.5 and p[1] in C:
        c = C[p[1]]; r = dist(p[6], p[7], c['lat'], c['lon']); near = np.argmin(r); sd = np.sign(c['s'][near]); g = sel(p[1], p[6], p[7], 65, 74, sd, 10)
        if g: G.append((p[1], g['a'], sd, g['n'], g['S'], g['rh']))
G = np.array(G); res = {}
for lab, m in (('both edges', G[:, 2] != 0), ('same edge', G[:, 2] < 0)):
    u = np.unique(G[m, 0]); v = np.array([G[m & (G[:, 0] == o), 1].mean() for o in u]); res[lab] = dict(rings=int(m.sum()), passes=len(u), mean=float(v.mean()), sd=float(v.std(ddof=1)), pct=np.percentile(v, (5, 25, 50, 75, 95)).tolist(), rank=float((v < P['a']).mean())); print('rings near 70 degrees, %s: %d in %d passes, mean %+.2f sd %.2f, share below the ring of the point %.2f' % (lab, m.sum(), len(u), v.mean(), v.std(ddof=1), res[lab]['rank']))
    if lab == 'same edge': pm = v
out['rings'] = res; sig = res['same edge']['sd']; a0 = P['a'] - res['same edge']['mean']; po = np.array([np.median(C[n]['a']) for n in oth if len(C[n]['a']) > 100]); out['anomaly'], out['sigma'] = a0, sig; out['pass_medians'] = dict(sd=float(po.std()), this_pass=float(np.median(C[9992]['a']))); print('anomaly of the region %+.2f +- %.2f K ; whole passes: sd of medians %.2f, this pass %+.2f' % (a0, sig, po.std(), np.median(C[9992]['a'])))
ns = np.array([np.std([C[n]['a'][q].mean() for q in np.array_split(rng.permutation(np.where((C[n]['s'] < -65) & (C[n]['s'] > -74))[0]), 4)]) for n in oth if ((C[n]['s'] < -65) & (C[n]['s'] > -74)).sum() > 100])
for lab, J in (('7-11 km only', P['Ju']), ('whole column', P['Ja'])): f = np.exp((a0 + sig * np.array([0, 1, -1, 1.645, -1.645])) / J); out['factor ' + lab] = f.tolist(); print('  factor %s: %.2f  1 sigma %.2f-%.2f  5-95 %% %.2f-%.2f' % (lab, *f))
c = C[9992]; r = dist(LA, LO, c['lat'], c['lon']); e = c['s'] < 0; out['same_pass'] = []
for lab, m in (('within 150 km', (r < 150)), ('100-300 km', (r >= 100) & (r <= 300) & e & (c['zen'] >= 65) & (c['zen'] <= 74)), ('300-600 km, 65-74 deg', (r > 300) & (r <= 600) & e & (c['zen'] >= 65) & (c['zen'] <= 74)), ('beyond 600 km, 65-74 deg', (r > 600) & e & (c['zen'] >= 65) & (c['zen'] <= 74)), ('beyond 300 km, 50-65 deg', (r > 300) & e & (c['zen'] >= 50) & (c['zen'] < 65)), ('below 50 deg', c['zen'] < 50), ('west edge > 50 deg', (~e) & (c['zen'] > 50))):
    if m.sum(): out['same_pass'].append((lab, int(m.sum()), float(c['a'][m].mean()), float(c['a'][m].std()))); print('   this pass, %s: n %d, anomaly %+.2f (sd %.2f)' % (lab, m.sum(), c['a'][m].mean(), c['a'][m].std()))
A = np.full(len(pts), np.nan); F = np.full((len(pts), 2), np.nan); nn = np.zeros(len(pts))
for i, p in enumerate(pts):
    g = sel(p[1], p[6], p[7], Zp[i] - 6, Zp[i] + 6)
    if g: A[i] = g['a']; F[i] = np.exp(g['a'] / g['Ju']), np.exp(g['a'] / g['Ja']); nn[i] = g['n']
has = np.isfinite(A); th = 59.504361115216575; hi0 = 68.22195527829832; dry = K & (M0 <= th); q = lambda m: (int(m.sum()), float(A[m].mean()), float(A[m].std(ddof=1)), float(np.std([np.mean([A[i] for i in s_]) for s_ in [np.random.default_rng(k).choice(np.where(m)[0], m.sum()) for k in range(200)]])))
out['anomaly_groups'] = {k: q(m) for k, m in (('clouds', K & has), ('clear rows', CL & has), ('clouds below the limit', K & has & (M0 < np.percentile(M0[K], 20))), ('clouds as dry as the point', dry & has), ('other clouds', K & has & ~dry), ('clear rows as dry as the point', CL & has & (M0 <= th)))}; print({k: tuple(round(x, 2) for x in v) for k, v in out['anomaly_groups'].items()})
out['corrected'] = {}
for k, lab in ((0, '7-11 km only'), (1, 'whole column')):
    J = P['Ju' if k == 0 else 'Ja']
    for sub, S in (('all', np.ones(len(pts), bool)), ('with factor', has)):
        mc = M0 * np.where(np.isfinite(F[:, k]), F[:, k], 1.); lim = float(np.percentile(mc[K & S], 20)); l0 = float(np.percentile(M0[K & S], 20)); rr = ratio(mc[CL & S], mc[K & S], lim); pt = hi0 * np.exp(P['a'] / J); lo, hi = sorted(hi0 * np.exp((P['a'] + np.array([1.645, -1.645]) * sig) / J)); x = np.log(lim / hi0) * J; pr = 1 - .5 * (1 + math.erf((P['a'] - x) / sig / math.sqrt(2))); bl = []
        for _ in range(300): t_ = rng.choice(np.where(K & S)[0], (K & S).sum()); bl.append(np.percentile(mc[t_], 20))
        out['corrected'][lab + ' | ' + sub] = dict(limit=lim, limit_err=float(np.std(bl)), limit_uncorrected=l0, point=float(pt), lo=float(lo), hi=float(hi), there=float(th * np.exp(P['a'] / J)), prob_at_or_above=float(pr), dry_ratio=rr['dry']['ratio'], humid_ratio=rr['humid']['ratio']); print('%-13s %-12s limit %.1f+-%.1f (uncorrected %.1f)  highest of the point %.1f (5-95 %% %.1f-%.1f), chance at or above the limit %.2f ; ratio dry %.2f humid %.2f' % (lab, sub, lim, np.std(bl), l0, pt, lo, hi, pr, rr['dry']['ratio'], rr['humid']['ratio']))
    if k == 0: out['dry_clouds'] = dict(n=int(dry.sum()), with_factor=int((dry & has).sum()), still_as_dry=int((mc[dry & has] <= th).sum()))
out['shrink'] = []
for lam in (0, .25, .5, .75, 1.):
    row = [lam]
    for k in (0, 1): mc = M0 * np.where(np.isfinite(F[:, k]), F[:, k], 1.) ** lam; row += [float(np.percentile(mc[K], 20)), float(hi0 * np.exp(lam * P['a'] / P['Ju' if k == 0 else 'Ja']))]
    out['shrink'].append(row); print('share taken as real %.2f: 7-11 km limit %.1f point %.1f | whole column limit %.1f point %.1f' % tuple(row))
print(out['dry_clouds']); json.dump(out, open(W + 'part2b_final%s.json' % TAG, 'w'), indent=1); np.savez(W + 'part2b_final%s.npz' % TAG, G=G, pm=pm, A=A, F=F, b=b, be=be, ND=ND, allT=allT)
