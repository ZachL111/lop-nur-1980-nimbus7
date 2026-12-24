"""Question 4, check: separate the cold core from the warmer skirt of each patch (two betas), show the 6.7 um residual map, and an upper limit where there is no signal."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cloudtop as CT
from footprint import average, R11, R67, Tb67
o, G, A, W0, T11, T67 = CT.o, CT.G, CT.A, CT.W0, CT.T11, CT.T67; C2 = json.load(open(os.path.join(HERE, 'channels3.json')))['c67']; D = json.load(open(os.path.join(HERE, 'detect_v2.json'))); cands = [c for c in D['candidates'] if not c['fail']]; cands.sort(key=lambda c: -c['contrast']); out = {}
for n, P in CT.PAT.items():
    mem = [tuple(x) for x in cands[P['cand']]['members']]; full, c11, t11, s = CT.deficit(mem, P['scans'], P['samples']); v = np.array([T11[a, b] for a, b in mem]); cut = {1: 262., 2: 245., 3: 280.}[n]
    core = np.where(T11 < cut, full, 0); skirt = full - core; i0, i1, j0, j1 = *P['i'], *P['j']; e1, e2 = (np.array([average(f, A, i, W0[i, j0:j1] + C2) for i in range(i0, i1)]) for f in (core, skirt)); y = R67(T67[i0:i1, j0:j1]); ii, jj = np.mgrid[i0:i1, j0:j1]; u, w = (ii - ii.mean()) / 10., (jj - jj.mean()) / 5.
    X = np.stack([e1.ravel(), e2.ravel(), np.ones(e1.size), u.ravel(), w.ravel(), (w * w).ravel(), (u * w).ravel(), (u * u).ravel()], 1); c, *_ = np.linalg.lstsq(X, y.ravel(), rcond=None); r = y.ravel() - X @ c; cov = np.linalg.inv(X.T @ X) * (r @ r) / (X.shape[0] - 8) * 3; b1, b2, s1, s2 = -c[0], -c[1], np.sqrt(cov[0, 0]), np.sqrt(cov[1, 1]); clear = (X[:, 2:] @ c[2:]).reshape(y.shape); c67 = float(np.average(clear, weights=e1 + 1e-9))
    tt = np.arange(185, 290, .25); bb = (c67 - R67(tt)) / (c11 - R11(tt)); inv = lambda b: float(np.interp(-b, -bb, tt)); q = dict(core_beta=[float(b1), float(s1)], skirt_beta=[float(b2), float(s2)], core_T_nowater=[inv(b1), inv(b1 - s1), inv(b1 + s1)], n_core=int((v < cut).sum()), clear67=float(Tb67(c67))); q['atm'] = {}
    print('patch %d: core (<%.0f K, %d samples) beta %.4f+-%.4f -> top %.1f K (%.1f to %.1f) if no vapour above ; skirt beta %.4f+-%.4f' % (n, cut, q['n_core'], b1, s1, *q['core_T_nowater'], b2, s2))
    for a in 'mbcfa':
        h, fac, cl, mx = CT.solve_height(a, float(o['zen'][{1: 22, 2: 276, 3: 255}[n]]), c67, c11, b1); lo, hi = (CT.solve_height(a, float(o['zen'][{1: 22, 2: 276, 3: 255}[n]]), c67, c11, b1 + d)[0] for d in (-s1, s1)); up = CT.solve_height(a, float(o['zen'][{1: 22, 2: 276, 3: 255}[n]]), c67, c11, max(b1, 0) + 2 * s1)[0]; q['atm'][a] = [h[0], h[1], lo[0], hi[0], up[0], up[1]]; print('    %-22s core top %.1f km (%.1f K), range %.1f to %.1f ; two-sigma upper limit %.1f km (%.0f K)' % (CT.NAMES[a], h[0], h[1], lo[0], hi[0], up[0], up[1]))
    loss = Tb67(y) - Tb67(clear); print('    6.7 um change against its background (K): largest %.1f at scan %d sample %d ; scatter elsewhere %.2f' % (loss.min(), *(np.array(np.unravel_index(loss.argmin(), loss.shape)) + (i0 + 1, j0 + 1)), np.std(loss[(e1 + e2) < .02 * (e1 + e2).max()]))); q['loss67'] = [float(loss.min()), float(np.std(loss[(e1 + e2) < .02 * (e1 + e2).max()]))]; out[n] = q
json.dump(out, open(os.path.join(HERE, 'cloudtop2.json'), 'w'), indent=1)
