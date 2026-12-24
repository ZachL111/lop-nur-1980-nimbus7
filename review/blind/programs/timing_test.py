"""Is the copied 11.5 um sample an extra one (the scene is pushed one place further, x = 1) or a stand-in for a missing one (x = 0)?
Angle of sample k:  k + x*m/33 + phi_i.   x is measured three ways, none of which uses the limb or the 6.7/11.5 comparison unless stated.
(1) neighbouring scans of 11.5 um: the shift between scan i and i+1 as a function of the places of their copies
(2) the same for 6.7 um (which has no copies): any pattern inside the frame there?
(3) 6.7 um against 11.5 um, by place in the frame"""
import os, sys, json
import numpy as np
from scipy.ndimage import gaussian_filter1d
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene
o = scene(); T = o['T11'].astype(float); W = o['T67'].astype(float); q, phi = o['q'], o['phi']; k = np.arange(368); m = (k[None] - q[:, None] - 1) % 34; out = {}
ok = np.isfinite(T); Tf = np.where(ok, T, np.nanmedian(T))
# (1) pairs of scans: difference D = T[i+1]-T[i]; gradient from the mean of both scans, smoothed a little; bins by place m_i and m_{i+1}
G = np.gradient(gaussian_filter1d(Tf, 1.0, axis=1), axis=1); same = np.zeros_like(ok); same[:, 1:] = T[:, 1:] == T[:, :-1]
def pair_test(step, lab):
    a, b = slice(0, 4860 - step), slice(step, 4860); D = Tf[b] - Tf[a]; g = .5 * (G[a] + G[b]); good = ok[a] & ok[b] & (np.abs(g) < 25); good[:, :14] = False; good[:, 352:] = False
    good[4231 - step + 1 - 1:4232] = False if step else good[4231:4232]
    dphi = (phi[b] - phi[a])[:, None]; dm = (m[b] - m[a]) / 33.; # expected: T[i](k)=f(A_i(k)) ; T[i+1](k)=f(A_{i+1}(k)) -> D = f' * (A_{i+1}-A_i) = f' * (dphi + x*dm)
    # remove scans with strong along-track change by using, for each pair, the residual after a mean shift; regress D on g*dphi and g*dm, and g*1
    X = np.stack([(g * dm)[good], (g * dphi)[good], g[good]], 1); y = D[good]; s = 1.4826 * np.median(np.abs(y - np.median(y))); w = 1 / (1 + (y / (2.5 * s)) ** 2)
    # weights by pair noise
    N = X.T @ (X * w[:, None]); c = np.linalg.solve(N, X.T @ (y * w)); idx = np.repeat(np.arange(good.shape[0])[:, None], 368, 1)[good]; blocks = idx // 60; bs = []
    parts = [((X[blocks == z].T @ (X[blocks == z] * w[blocks == z][:, None])), X[blocks == z].T @ (y * w)[blocks == z]) for z in np.unique(blocks)]
    rng = np.random.default_rng(0)
    for _ in range(300):
        p = rng.integers(0, len(parts), len(parts)); bs.append(np.linalg.solve(sum(parts[z][0] for z in p), sum(parts[z][1] for z in p)))
    e = np.std(bs, 0); print('%s: x (copy counts as) %.3f+-%.3f ; start slip counts as %.3f+-%.3f ; constant %.3f+-%.3f' % (lab, c[0], e[0], c[1], e[1], c[2], e[2])); return [float(v) for v in (c[0], e[0], c[1], e[1], c[2], e[2])]
for st in (1, 2, 3): out['pairs %d' % st] = pair_test(st, '11.5 um, scans %d apart' % st)
json.dump(out, open(os.path.join(HERE, 'timing_test.json'), 'w'), indent=1)
# simulation: how much does this regression underestimate? make scans from smooth scene rows with known x and add noise
rng = np.random.default_rng(3); S = gaussian_filter1d(Tf, .8, axis=1); xs = {}
for x in (0., .5, 1.):
    A = k[None] + x * m / 33. + phi[:, None]; A0 = np.median(phi); row = S[(np.arange(4860) // 8) * 8]           # same scene for groups of 8 scans
    F = np.array([np.interp(A[i] - A0, k, row[i]) for i in range(4860)]); F += rng.normal(0, .35, F.shape); F[same] = np.roll(F, 1, 1)[same]; Tf_, G_ = Tf, G; Tf = F; G = np.gradient(gaussian_filter1d(Tf, 1.0, axis=1), axis=1); print('  simulated x = %.1f ->' % x, end=' '); xs[x] = pair_test(1, 'recovered'); Tf, G = Tf_, G_
