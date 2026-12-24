"""Timing inside the 34-sample telemetry frame, measured without assuming a shape: angle of sample k = k + g(m) + phi_i, g free for each of the 34 places m.
Pairs of scans 1, 2 and 3 apart; known start slips phi set the scale (their coefficient s absorbs the loss of sensitivity from noise). Same for 6.7 um (17 places).
Out: frame_pattern.json (g115, g67 with errors)"""
import os, sys, json
import numpy as np
from scipy.ndimage import gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene
o = scene(); q, phi = o['q'].astype(int), o['phi']; out = {}


def run(F, ok, place, nplace, scale, lab, steps=(1, 2, 3), lo=14, hi=352, sig=1.0, quiet=False):
    """F scans x samples; place[i,k] in 0..nplace-1; scale = file samples per sample of this channel"""
    G = np.gradient(gaussian_filter1d(F, sig, axis=1), axis=1); NB = 81; H = np.zeros((NB, nplace + 1, nplace + 1)); V = np.zeros((NB, nplace + 1))
    for st in steps:
        a, b = np.arange(0, 4860 - st), np.arange(st, 4860); keep = ~((a <= 4230) & (b > 4230)); a, b = a[keep], b[keep]; D = F[b] - F[a]; g = .5 * (G[a] + G[b]); good = ok[a] & ok[b]; good[:, :lo] = False; good[:, hi:] = False
        s = 1.4826 * np.median(np.abs(D[good])); w = np.where(good, 1 / (1 + (D / (2.5 * s)) ** 2), 0.0); dphi = (phi[b] - phi[a]) / scale; blk = a // 60
        for z in range(NB):
            r = np.where(blk == z)[0]
            if not len(r): continue
            gg, ww, dd = g[r].ravel(), w[r].ravel(), D[r].ravel(); pa, pb = place[a[r]].ravel(), place[b[r]].ravel(); X = np.zeros((gg.size, nplace + 1), 'f4'); n = np.arange(gg.size); X[n, pb] += gg; X[n, pa] -= gg; X[:, -1] = gg * np.repeat(dphi[r], F.shape[1]); u = ww > 0; Xw = X[u] * ww[u][:, None]; H[z] += Xw.T @ X[u]; V[z] += Xw.T @ dd[u]
    def sol(p):
        A = H[p].sum(0).astype(float); v = V[p].sum(0); A[:nplace, :nplace] += np.ones((nplace, nplace)) * np.trace(A) / nplace; c = np.linalg.solve(A, v); return np.append(c[:-1] / c[-1], c[-1])
    c = sol(np.arange(NB)); rng = np.random.default_rng(0); e = np.std([sol(rng.integers(0, NB, NB)) for _ in range(200)], 0); g = c[:-1]; g = g - g.mean()
    if not quiet: print('%s: sensitivity %.2f+-%.2f ; g(m) in samples of this channel:' % (lab, c[-1], e[-1])); print('   ' + ' '.join('%.2f' % x for x in g)); print('   typical error %.3f' % np.median(e[:-1]))
    return g, e[:-1], c[-1]


T = o['T11'].astype(float); W = o['T67'].astype(float); k = np.arange(368); m = (k[None] - q[:, None] - 1) % 34; ok = np.isfinite(T); F = np.where(ok, T, 285.)
g, e, s = run(F, ok, m, 34, 1.0, '11.5 um (34 places)'); out['g115'], out['e115'] = g.tolist(), e.tolist()
j = np.arange(184); okw = np.isfinite(W); Fw = np.where(okw, W, 240.); mk = (2 * j[None] - q[:, None] - 1) % 34; gw, ew, sw = run(Fw, okw, mk // 2, 17, 2.0, '6.7 um (17 places)', lo=8, hi=176); out['g67'], out['e67'] = gw.tolist(), ew.tolist()
# even/odd: is q always even for the 6.7 um grid?
print('q values', np.unique(q), ' parity of 6.7 place:', np.unique(mk % 2))
# simulation of three hypotheses with the same noise and scene
rng = np.random.default_rng(3); S = gaussian_filter1d(F, .8, axis=1); same = np.zeros_like(ok); same[:, 1:] = T[:, 1:] == T[:, :-1]
for lab, gg in (('extra copy, even spacing (ramp)', np.arange(34) / 33.), ('stand-in (flat)', np.zeros(34))):
    A = k[None] + gg[m] + phi[:, None]; A0 = np.median(phi); row = S[(np.arange(4860) // 8) * 8]; Q = np.array([np.interp(A[i] - A0, k, row[i]) for i in range(4860)]) + rng.normal(0, .35, F.shape); r, *_ = run(Q, ok, m, 34, 1., 'simulated: ' + lab)
json.dump(out, open(os.path.join(HERE, 'frame_pattern.json'), 'w'), indent=1)
