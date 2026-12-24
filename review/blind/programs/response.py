"""Does the 11.5 um channel lag or overshoot after a sharp change?  Two tests.
(1) Earth's edge: mean profile going onto the Earth against the mirrored profile going off it, on the clock-model angles, normalised by the level 12-20 samples inside.
(2) small isolated cold features inside warm uniform surroundings (all of the orbit): mean of the samples just before and just after, against the level farther out."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, scene
from geo import Geo
from footprint import R11, Tb11
o = scene(); d = load(); c = d['c115'].astype(float); c[c == 255] = np.nan; G = Geo(); A = G.A_true; z = np.load(os.path.join(HERE, 'angles.npz')); L, T = z['limbL'], z['limbT']; out = {}
x = np.arange(-6, 20.1, .5); P = {}
for lab, E, s in (('onto', L, 1), ('off', T, -1)):
    S, N = np.zeros(len(x)), np.zeros(len(x)); a = s * (A - E[:, None]); near = (a > 12) & (a < 20); lev = np.array([np.nanmedian(c[i][near[i]]) if near[i].any() else np.nan for i in range(4860)]); b = np.round((a - x[0]) / .5).astype(int, copy=False) if False else np.floor((np.nan_to_num(a, nan=-99) - x[0]) / .5 + .5).astype(int); v = c / lev[:, None]; ok = np.isfinite(v) & (b >= 0) & (b < len(x)) & (lev[:, None] > 60); np.add.at(S, b[ok], v[ok]); np.add.at(N, b[ok], 1); P[lab] = np.where(N > 100, S / np.maximum(N, 1), np.nan)
print('distance inside the edge (samples):', ' '.join('%5.1f' % q for q in x[::2])); [print('  %-5s ' % l + ' ' * 28 + ' '.join('%5.2f' % q for q in P[l][::2])) for l in P]; out['limb'] = dict(x=x.tolist(), onto=np.nan_to_num(P['onto'], nan=-1).tolist(), off=np.nan_to_num(P['off'], nan=-1).tolist())
# (2) isolated cold samples: local minimum at least 12 K below the median of samples 4-9 away on both sides, both sides quiet, feature at most 3 samples wide
T11 = o['T11'].astype(float); R = R11(np.where(np.isfinite(T11), T11, 280.)); R[~np.isfinite(T11)] = np.nan; q = d['q'].astype(int); prof = []; 
for i in range(4860):
    r = R[i]; t = T11[i]
    for k in range(20, 346):
        if not np.isfinite(t[k - 10:k + 11]).all() or t[k] > min(t[k - 1], t[k + 1]): continue
        l, h = t[k - 9:k - 3], t[k + 4:k + 10]
        if np.ptp(l) > 3.0 or np.ptp(h) > 3.0 or abs(np.median(l) - np.median(h)) > 1.5: continue
        bg = .5 * (np.median(l) + np.median(h))
        if bg - t[k] < 12 or max(bg - t[k - 3], bg - t[k + 3]) > .25 * (bg - t[k]) : continue
        if ((np.arange(k - 9, k + 10) - q[i] - 1) % 34 == 0).any(): continue
        b = np.mean(np.concatenate([r[k - 9:k - 3], r[k + 4:k + 10]])); prof.append((r[k - 9:k + 10] - b) / (b - r[k]))
prof = np.array(prof); m = np.median(prof, 0); e = 1.25 * prof.std(0) / np.sqrt(len(prof)); print('isolated cold features: %d ; mean shape (share of the depth) from 9 samples before to 9 after:' % len(prof)); print('   ', ' '.join('%5.2f' % v for v in m)); out['isolated'] = dict(n=len(prof), shape=m.tolist(), err=e.tolist())
asym = m[12:15].mean() - m[4:7].mean(); print('   after minus before, 3-5 samples from the minimum: %+.3f of the depth (error %.3f)' % (asym, np.hypot(*[1.25 * np.std(prof[:, s].mean(1)) / np.sqrt(len(prof)) for s in (slice(12, 15), slice(4, 7))]))); out['isolated']['asym'] = float(asym)
json.dump(out, open(os.path.join(HERE, 'response.json'), 'w'), indent=1)
