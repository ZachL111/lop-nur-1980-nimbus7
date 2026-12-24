"""Test of the timing rule on long stretches: the start slip phi gives groups of scans whose mean offset from the file's angles differs by about one sample.
If the rule is right, the Earth's limb (corrected angles) is continuous across every group boundary, while the limb at file positions jumps by the size of the step. If the rule is wrong, it is the other way round.
Out: group_steps.json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load
from geo import Geo
G = Geo(); a = np.load(os.path.join(HERE, 'angles.npz')); z = np.load(os.path.join(HERE, 'limb.npz')); d = load(); n = 4860
D = (G.A_true - G.A_file)[:, 20:350]; md = np.nanmedian(D, 1); m4 = np.array([np.mean(md[max(0, i - 1):i + 3]) for i in range(n)])
med4 = lambda x, s: np.nanmean([np.nanmedian(x[s[j::4]]) for j in range(4)])                                 # mean over the four phases of the cycle, robust inside each phase
lim = {'leading': (a['limbL'], z['L']), 'trailing': (a['limbT'], z['T'])}; rows = []
gap = 4231; i = 12
while i < n - 12:
    b, f = np.arange(i - 12, i), np.arange(i, i + 12)
    if abs(i - gap) > 12:
        s = np.mean(md[f]) - np.mean(md[b])
        if abs(s) > .6 and np.ptp(m4[b[:9]]) < .15 and np.ptp(m4[f[1:-3]]) < .15:
            r = dict(scan=int(i + 1), step=float(s))
            for lab, (t, raw) in lim.items(): r[lab] = [float(med4(t, f) - med4(t, b)), float(med4(raw, f) - med4(raw, b))]
            rows.append(r); i += 11
    i += 1
print('%d boundaries where the mean offset (rule minus file) changes by a sample' % len(rows)); print(' scan   step |  leading: corrected, as stored | trailing: corrected, as stored')
for r in rows: print(' %4d  %+.2f |  %+.2f  %+.2f |  %+.2f  %+.2f' % (r['scan'], r['step'], *r['leading'], *r['trailing']))
S = np.array([r['step'] for r in rows]); out = dict(boundaries=rows, n=len(rows), mean_step=float(np.mean(np.abs(S))))
for lab in lim:
    C, F = np.array([r[lab][0] for r in rows]), np.array([r[lab][1] for r in rows]); ok = np.isfinite(C) & np.isfinite(F); u = np.sign(S)
    out[lab] = dict(corrected=[float(np.nanmedian(u[ok] * C[ok])), float(1.4826 * np.median(np.abs(u[ok] * C[ok] - np.median(u[ok] * C[ok]))))], stored=[float(np.nanmedian(u[ok] * F[ok])), float(1.4826 * np.median(np.abs(u[ok] * F[ok] - np.median(u[ok] * F[ok]))))], n=int(ok.sum()))
    print('%-8s limb jump in the direction of the step: corrected %.2f (scatter %.2f), as stored %.2f (scatter %.2f), %d boundaries, mean step %.2f' % (lab, *out[lab]['corrected'], *out[lab]['stored'], ok.sum(), out['mean_step']))
json.dump(out, open(os.path.join(HERE, 'group_steps.json'), 'w'), indent=1)
