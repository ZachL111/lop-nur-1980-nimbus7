"""Final timing model and its independent test on the Earth's edge.
CLOCK: inside each 40 ms telemetry frame the 11.5 um channel is sampled every 1.2 ms (33 times), the 6.7 um channel every 2.4 ms (17 times); the clock restarts with each frame.
In file samples (34 per frame = 1.17647 ms): 11.5 um spacing 1.02, 6.7 um spacing 2.04. The 34th file place of the 11.5 um channel is a copy.
Writes angles.npz: A_true (angle of each 11.5 um sample; nadir of the file's scale = 184), base (phi_i - C), g115, g67."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load
o = load(); q, phi = o['q'].astype(int), o['phi']; ns = 4860
def g115(x=0.64):
    """offset of place m = 0..33 from the plain file numbering; total rise x over the 33 real samples; place 0 is the copy of place 33 of the frame before"""
    g = x * (np.arange(34) - 1) / 32.; g[0] = g[33] - 1; return g
def g67(x=0.64): return x * np.arange(17) / 16.
if __name__ == '__main__':
    z = np.load(os.path.join(HERE, 'limb.npz')); L, T, L6 = z['L'], z['T'], z['L6']; rob = lambda x: float((np.nanpercentile(x, 84) - np.nanpercentile(x, 16)) / 2); med = lambda x, n=30: np.array([np.nanmedian(x[max(0, i - n):i + n + 1]) for i in range(ns)])
    def ang11(k, x):
        k0 = np.floor(k); f = k - k0; g = g115(x); a = lambda n: n + g[((np.nan_to_num(n).astype(int) - q - 1) % 34)] + phi; b0, b1 = a(k0), a(k0 + 1); return b0 * (1 - f) + b1 * f
    def ang67(j, x): 
        j0 = np.floor(j); f = j - j0; g = g67(x); a = lambda n: 2 * n + g[(((2 * np.nan_to_num(n).astype(int) - q - 1) % 34) - 1) // 2] + phi; return a(j0) * (1 - f) + a(j0 + 1) * f
    out = {}; X = np.arange(0, 1.21, .08)
    for lab, fn, v in (('11.5 leading', ang11, L), ('11.5 trailing', ang11, T), ('6.7 leading', ang67, L6)):
        s = []
        for x in X: a = fn(v, x); s.append(rob(a - med(a)))
        p = np.polyfit(X, np.array(s) ** 2, 2); b = -p[1] / 2 / p[0]; out[lab] = dict(best=float(b), scatter=dict(zip(['%.2f' % x for x in X], s))); print('%-14s scatter for total rise 0 (even file places): %.3f, 0.64 (clock): %.3f, 0.97-1.0 (first model): %.3f ; smallest at rise %.2f' % (lab, s[0], np.interp(.64, X, s), np.interp(.97, X, s), b))
    k = np.arange(368); m = (k[None] - q[:, None] - 1) % 34; f = np.load(os.path.join(HERE, 'fileorbit.npz')); A_file = f['A_file'].astype(float); A = k[None] + g115()[m] + phi[:, None]; C = float(np.mean((A - A_file)[:, 20:350])); A -= C; old = f['A_true'].astype(float)
    print('C = %.3f ; new minus old true angles: mean %.3f, rms %.3f, largest %.2f ; true minus file: rms %.2f, 2.5-97.5 %% %.2f to %.2f' % (C, (A - old).mean(), (A - old)[:, 20:350].std(), np.abs(A - old).max(), (A - A_file)[:, 20:350].std(), *np.percentile((A - A_file)[:, 20:350], [2.5, 97.5])))
    np.savez_compressed(os.path.join(HERE, 'angles.npz'), A_true=A.astype('f4'), base=phi - C, g115=g115(), g67=g67(), C=C, limbL=ang11(L, .64) - C, limbT=ang11(T, .64) - C, limb67=ang67(L6, .64) - C); json.dump(out, open(os.path.join(HERE, 'clock.json'), 'w'), indent=1)
    c = .5 * (ang11(L, .64) + ang11(T, .64)) - C; w = ang11(T, .64) - ang11(L, .64); print('Earth centre in the file scale (184 = nadir), and width, by scan:'); [print('  scans %4d-%4d centre %.2f (scatter %.2f)  width %.2f' % (a + 1, a + 200, np.nanmedian(c[a:a + 200]), rob(c[a:a + 200]), np.nanmedian(w[a:a + 200]))) for a in range(0, 4860, 200)]
