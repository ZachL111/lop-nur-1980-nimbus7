"""Question 3c, final: offset c67 between the channels with the clock model (clock.py):  angle(6.7, j) = 2 j + g67 + c67 + base ,  angle(11.5, k) = k + g115 + base.
All blocks share c; each block has its own quadratic relation between the two channels. Errors from resampling blocks. Also: does c depend on the place m of the sample
in the telemetry frame (test of the timing model), on the scan position, or on time?   Out: channels3.json (c67 is used by geo.py)"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene
from geo import Geo
from footprint import average, R11, R67
o = scene(); G = Geo(); A = G.A_true; q = o['q'].astype(int); base = G.base; W0 = G.A67(0.0)
L11 = R11(np.where(np.isfinite(o['T11']), o['T11'], 250.)); L11[~np.isfinite(o['T11'])] = np.nan; W = o['T67'].astype(float); j = np.arange(184); k = np.arange(368); CS = np.arange(-3.5, 0.51, .25)
rng = np.random.default_rng(1); NB, KB = 45, [(10, 32), (32, 54), (54, 76), (76, 98), (98, 120), (120, 142), (142, 164), (164, 178)]
def sims():
    S = np.full((len(CS), 4860, 184), np.nan, 'f4')
    for a, c in enumerate(CS):
        for i in range(4860): S[a, i] = average(L11, A, i, W0[i] + c)
    return S
def pooled(S, sel=None):
    rows = []
    for i0 in range(0, 4860 - NB + 1, NB):
        if i0 < 4231 < i0 + NB: continue
        for a, b in KB:
            y = W[i0:i0 + NB, a:b]; f = S[:, i0:i0 + NB, a:b].astype(float); ok = np.isfinite(y) & np.isfinite(f).all(0)
            if sel is not None: ok &= sel[i0:i0 + NB, a:b]
            if ok.sum() < 60: continue
            ii, jj = np.mgrid[0:NB, 0:b - a]; e = []
            for c in range(len(CS)):
                x = f[c][ok]; x = (x - x.mean()) / (x.std() + 1e-9); X = np.stack([np.ones(ok.sum()), x, x * x, ii[ok] / NB, jj[ok] / 10., (jj[ok] / 10.) ** 2], 1); r = y[ok] - X @ np.linalg.lstsq(X, y[ok], rcond=None)[0]; e.append(r @ r)
            e = np.array(e); y0 = y[ok]; X0 = X[:, [0, 3, 4, 5]]; r0 = y0 - X0 @ np.linalg.lstsq(X0, y0, rcond=None)[0]
            rows.append((i0 + NB / 2, (a + b) / 2, ok.sum(), 1 - e.min() / (r0 @ r0), -ok.sum() / 12. / 2 * np.log(e / e.min())))
    return rows
def solve(rows, w=None):
    L = np.array([np.maximum(r[4], -8) for r in rows]); L = L if w is None else L * w[:, None]; s = L.sum(0); b = int(s.argmax())
    if b in (0, len(CS) - 1): return np.nan
    return CS[b] + .125 * (s[b - 1] - s[b + 1]) / (s[b - 1] - 2 * s[b] + s[b + 1])
def boot(rows, n=300): 
    v = [solve([rows[x] for x in rng.integers(0, len(rows), len(rows))]) for _ in range(n)]; return float(np.nanstd(v))
out = {}; S = sims(); rows = [r for r in pooled(S) if r[3] > .15]; c = solve(rows); e = boot(rows); out.update(c67=float(c), err=e, blocks=len(rows)); print('c67 = %.3f +- %.3f file samples of 11.5 um, from %d blocks (median explained share %.2f)' % (c, e, len(rows), np.median([r[3] for r in rows])))
for lab, key, cuts in (('scan', 0, (0, 800, 1600, 2430, 2850, 3250, 3700, 4231, 4860)), ('6.7 sample', 1, (0, 32, 54, 76, 98, 120, 142, 184))):
    lst = []
    for a, b in zip(cuts[:-1], cuts[1:]):
        s = [r for r in rows if a <= r[key] < b]
        if len(s) >= 6: lst.append((a, b, len(s), solve(s), boot(s, 150)))
    out[lab] = [list(map(float, x)) for x in lst]; print('   by %s: ' % lab + ' ; '.join('%d-%d (%d) %.2f+-%.2f' % x for x in lst)); v = np.array(out[lab]); x = (v[:, 0] + v[:, 1]) / 2; w = 1 / np.maximum(v[:, 4], .04); X = np.stack([np.ones(len(x)), x - (92 if lab != 'scan' else 2430)], 1); cv = np.linalg.inv((X * w[:, None]).T @ (X * w[:, None])); p = cv @ ((X * w[:, None]).T @ (v[:, 3] * w)); chi = np.sqrt(np.sum(((v[:, 3] - X @ p) * w) ** 2) / (len(x) - 2)); er = np.sqrt(np.diag(cv)) * max(chi, 1)
    out[lab + ' line'] = dict(middle=[float(p[0]), float(er[0])], per_100=[float(p[1] * 100), float(er[1] * 100)], chi=float(chi)); print('   straight line against %s: change per 100 = %+.4f +- %.4f (chi %.1f)' % (lab, p[1] * 100, er[1] * 100, chi))
mj = (2 * j[None] - q[:, None] - 1) % 34; g = []
for a, b in ((0, 9), (9, 17), (17, 26), (26, 34)):
    rr = [r for r in pooled(S, (mj >= a) & (mj < b)) if r[3] > .15]; g.append((a, b, len(rr), solve(rr), boot(rr, 150)))
out['frame place'] = [list(map(float, x)) for x in g]; print('   by place in the telemetry frame: ' + ' ; '.join('%d-%d (%d) %.2f+-%.2f' % x for x in g))
# across-scan slope in plain sample numbers: K whose angle equals the 6.7 um angle, averaged over all scans
WA = W0 + c; KK = np.full(WA.shape, np.nan)
for i in range(4860):
    ok = np.append(True, np.diff(A[i]) > 1e-6); KK[i] = np.interp(WA[i], A[i][ok], k[ok], left=np.nan, right=np.nan)
ok = np.isfinite(KK); jj = np.broadcast_to(j, KK.shape); p = np.polyfit(jj[ok] + 1, KK[ok] + 1, 1); r = KK[ok] + 1 - (2 * (jj[ok] + 1)); slope_err = out['6.7 sample line']['per_100'][1] / 100; slope_meas = out['6.7 sample line']['per_100'][0] / 100
out['plain'] = dict(offset_at_slope2=float(r.mean()), scatter=float(r.std()), lo=float(np.percentile(r, 2.5)), hi=float(np.percentile(r, 97.5)), slope=float(p[0] + slope_meas), slope_err=float(slope_err), offset=float(p[1] - 0 * slope_meas))
print('plain 1-based numbers: K(11.5) = 2 J(6.7) %+.2f +- %.2f ; single scans scatter by %.2f (2.5-97.5 %%: %+.2f to %+.2f) because the copies and slips move about ; slope if left free %.4f +- %.4f' % (r.mean(), e, r.std(), *np.percentile(r, [2.5, 97.5]), 2 + slope_meas, slope_err))
json.dump(out, open(os.path.join(HERE, 'channels3.json'), 'w'), indent=1)
