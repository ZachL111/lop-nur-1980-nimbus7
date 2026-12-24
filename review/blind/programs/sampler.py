"""Three hypotheses for when each sample is taken inside the 40 ms telemetry frame, and tests that decide between them.
 flat   : all 34 file places evenly spaced, the copied sample stands in for a missing one
 ramp   : 33 real 11.5 um samples evenly spread over the frame (my first model)
 slots  : one sampler, 50 even slots per frame, order 11.5 - 6.7 - 11.5; 17 triples would need 51 slots, so the last 11.5 um sample of the frame is missing and is filled with a copy
Angles in file samples (34 per frame). Out: sampler.json, sampler_angles.npz (g115 for places 0..33, g67 for 17 triples)"""
import os, sys, json
import numpy as np
from scipy.ndimage import gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene
SL = 34 / 50.                                                                     # one slot in file samples


def patterns():
    m = np.arange(34); n1, n2 = (m - 1) // 2, (m - 2) // 2; slot = np.where(m % 2 == 1, 3 * n1, 3 * n2 + 2); slot[0] = 48 - 50                       # place 0 repeats place 33 (slot 48) of the frame before
    first = np.where(m % 2 == 1, 0, 1); idx = np.where(m == 0, -1, m - 1); g_slots = slot * SL - idx                                              # idx = file position counted from the first sample of the frame
    return {'flat': np.where(m == 0, -1.0, 0.0), 'ramp': m / 33., 'slots': g_slots}, {'flat': np.zeros(17), 'ramp': np.zeros(17), 'slots': (3 * np.arange(17) + 1) * SL - 2 * np.arange(17)}


def place(q): return (np.arange(368)[None] - q[:, None] - 1) % 34
def triple(q): return ((2 * np.arange(184)[None] - q[:, None] - 1) % 34 - 1) // 2     # 2j has an odd place because q is even


if __name__ == '__main__':
    o = scene(); q, phi = o['q'].astype(int), o['phi']; T, W = o['T11'].astype(float), o['T67'].astype(float); g115, g67 = patterns(); m = place(q); n = triple(q); k = np.arange(368); j = np.arange(184); out = {}
    # test 1: predict each scan from the one before and after; angles by each hypothesis. Only where the 3 scans see structure; score = median absolute error, and mean squared (clipped)
    def predict(F, ang, lo, hi):
        e = np.full((4860, F.shape[1]), np.nan)
        for i in range(1, 4859):
            if i in (4230, 4231): continue
            p = []
            for d in (-1, 1):
                a, f = ang[i + d], F[i + d]; ok = np.isfinite(f) & np.append(True, np.diff(a) > 1e-6); p.append(np.interp(ang[i], a[ok], f[ok]))
            e[i] = F[i] - .5 * (p[0] + p[1])
        return e[:, lo:hi]
    sel = None
    for lab, F, ang, lo, hi in (('11.5 um', T, lambda h: k[None] + g115[h][m] + phi[:, None], 14, 352), ('6.7 um', W, lambda h: 2. * j[None] + g67[h][n] + phi[:, None], 8, 176)):
        E = {h: predict(F, ang(h), lo, hi) for h in g115}; grad = np.abs(np.gradient(np.where(np.isfinite(F), F, 270.), axis=1))[:, lo:hi]; use = np.isfinite(E['flat']) & (grad > (3 if lab[0] == '1' else 1)) & (np.abs(E['flat']) < 40)
        r = {h: float(np.sqrt(np.mean(np.minimum(np.abs(E[h][use]), 20) ** 2))) for h in E}; blk = np.repeat(np.arange(4860)[:, None] // 60, hi - lo, 1)[use]; wins = {}
        per = {h: np.bincount(blk, np.minimum(np.abs(E[h][use]), 20) ** 2, 81) for h in E}; ok = np.bincount(blk, minlength=81) > 200
        print(lab, 'error when each scan is predicted from its neighbours (K):', {h: round(r[h], 3) for h in r}, '| slots beats ramp in %d of %d blocks, beats flat in %d' % ((per['slots'] < per['ramp'])[ok].sum(), ok.sum(), (per['slots'] < per['flat'])[ok].sum())); out[lab] = r
    np.savez(os.path.join(HERE, 'sampler_angles.npz'), g115=g115['slots'], g67=g67['slots']); json.dump(out, open(os.path.join(HERE, 'sampler.json'), 'w'), indent=1)
    # test 2: free estimate of the pattern, unbiased by noise (gradient of other scans as instrument), iterated; 11.5 um: 33 real places, 6.7 um: 17
    def free(F, real, plc, npl, step, lo, hi, start, lab, rounds=6):
        g = start.copy(); g -= g.mean(); N = F.shape[1]; kk = step * np.arange(N)
        for it in range(rounds):
            H, V = np.zeros((81, npl, npl)), np.zeros((81, npl)); ang = kk[None] + g[plc] + phi[:, None]; grid = np.arange(0, 368.)
            res = np.full((4860, N), np.nan)
            Y = np.array([np.interp(grid, ang[i][real[i]], F[i][real[i]]) for i in range(4860)]); Gr = np.gradient(gaussian_filter1d(Y, .8 * step, axis=1), axis=1)
            for i in range(2, 4857):
                if 4228 <= i <= 4234: continue
                r = real[i].copy(); r[:lo] = False; r[hi:] = False; a = ang[i][r]; ai, fi = ang[i + 1][real[i + 1]], F[i + 1][real[i + 1]]; pi = plc[i + 1][real[i + 1]]; x = np.clip(np.searchsorted(ai, a), 1, len(ai) - 1); w = (a - ai[x - 1]) / (ai[x] - ai[x - 1]); pred = fi[x - 1] * (1 - w) + fi[x] * w; d = F[i][r] - pred
                gx = .5 * (np.interp(a, grid, Gr[i]) + np.interp(a, grid, Gr[i + 1])); gz = .5 * (np.interp(a, grid, Gr[i - 1]) + np.interp(a, grid, Gr[i + 2])); wt = 1 / (1 + (d / 6.) ** 2) * (np.abs(gx) < 20)
                X = np.zeros((a.size, npl)); u = np.arange(a.size); X[u, plc[i][r]] += 1; X[u, pi[x - 1]] -= 1 - w; X[u, pi[x]] -= w; z = i // 60; H[z] += (X * (gz * wt)[:, None]).T @ (X * gx[:, None]); V[z] += (X * (gz * wt)[:, None]).T @ d
            def sol(p):
                A = H[p].sum(0) + np.ones((npl, npl)) * np.trace(H[p].sum(0)) / npl; return np.linalg.lstsq(A, V[p].sum(0), rcond=1e-8)[0]
            dg = sol(np.arange(81)); 
            use = np.isfinite(dg); g = g + .8 * np.where(use, np.clip(dg, -.5, .5), 0); g -= g.mean()
        rng = np.random.default_rng(0); e = np.std([sol(rng.integers(0, 81, 81)) for _ in range(200)], 0); print(lab, 'free pattern after %d rounds, last change %.3f' % (rounds, np.abs(dg).max())); return g, e
    real = np.isfinite(T) & (m != 0); p33 = np.maximum(m - 1, 0); s0 = (np.arange(1, 34) / 33.); g, e = free(T, real, p33, 33, 1., 14, 352, s0, '11.5 um'); th = {h: g115[h][1:] - g115[h][1:].mean() for h in g115}
    print('  place :', ' '.join('%5d' % x for x in range(1, 34))); print('  free  :', ' '.join('%5.2f' % x for x in g)); print('  slots :', ' '.join('%5.2f' % x for x in th['slots'])); print('  ramp  :', ' '.join('%5.2f' % x for x in th['ramp'])); print('  error :', ' '.join('%5.2f' % x for x in e))
    print('  rms difference from free pattern: slots %.3f, ramp %.3f, flat %.3f' % tuple(np.sqrt(np.mean((g - th[h]) ** 2)) for h in ('slots', 'ramp', 'flat'))); out['free115'] = [g.tolist(), e.tolist()]
    rw = np.isfinite(W); gw, ew = free(W, rw, n, 17, 2., 8, 176, np.zeros(17), '6.7 um'); tw = {h: g67[h] - g67[h].mean() for h in g67}; print('  free  :', ' '.join('%5.2f' % x for x in gw)); print('  slots :', ' '.join('%5.2f' % x for x in tw['slots'])); print('  error :', ' '.join('%5.2f' % x for x in ew)); print('  rms difference: slots %.3f, flat %.3f' % tuple(np.sqrt(np.mean((gw - tw[h]) ** 2)) for h in ('slots', 'flat'))); out['free67'] = [gw.tolist(), ew.tolist()]
    json.dump(out, open(os.path.join(HERE, 'sampler.json'), 'w'), indent=1)
