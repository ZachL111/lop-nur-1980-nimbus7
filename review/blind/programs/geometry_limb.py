"""Question 3a: scan-to-scan jitter of the Earth's start, measured on both limbs in both channels, and the timing model that explains it.

Model.  One mirror turn = 1.25 s = 531.25 samples of the 6.7 um channel (425 per s) = 31.25 telemetry frames of 17 samples.
In every frame the 11.5 um channel has 33 real samples (825 per s); the file has 34 places, so one is filled with a copy.
Angle of 6.7 um sample j of scan i      :  2*(j) + phi_i            (units: 11.5 um file samples of 0.33882 deg)
Angle of 11.5 um file sample k of scan i:  k + m/33 + phi_i - c     m = (k - q_i - 1) mod 34
phi_i = 2*(start sample) - 1062.5*(turn number), known from the position q_i of the copy.
"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, DTH
o = load(); c = o['c115'].astype(float); d = o['c67'].astype(float); q = o['q']; fill = o['fill'].astype(int); phi = o['phi']; ns = len(q)


def ang11(k, q, phi):
    """angle (file-sample units) of fractional file position k, between the real samples on either side"""
    k = np.asarray(k, float); k0 = np.floor(k); f = k - k0
    a = lambda n: n + ((n - q - 1) % 34) / 33.0 + phi
    return a(k0) * (1 - f) + a(k0 + 1) * f


def crossing(row, thr, ks, rising):
    for k in ks:
        a, b = row[k], row[k + 1]
        if (rising and a < thr <= b) or (not rising and a >= thr > b):
            return k + (thr - a) / (b - a)
    return np.nan


def limb(x, n0, n1, far, lo_first, lo_last):
    """half-height crossing on both sides; plateau = median of samples n0..n1 inside the edge"""
    N = x.shape[1]; L = np.full(ns, np.nan); T = L.copy()
    for i in range(ns):
        r = x[i].copy(); r[r == 255] = lo_first
        p = np.median(r[far:far + 10])
        for _ in range(4):
            e = crossing(r, lo_first + (p - lo_first) / 2, range(1, far), True)
            if np.isnan(e): break
            a = int(np.ceil(e)); p = np.median(r[a + n0:a + n1])
        L[i] = e
        p = np.median(r[N - far - 10:N - far])
        for _ in range(4):
            e = crossing(r, lo_last + (p - lo_last) / 2, range(N - 2, N - 2 - far, -1), False)
            if np.isnan(e): break
            a = int(np.floor(e)); p = np.median(r[a - n1:a - n0 + 1])
        T[i] = e
    return L, T


def smooth(x, n=30):
    return np.array([np.nanmedian(x[max(0, i - n):i + n + 1]) for i in range(len(x))])


L, T = limb(c, 2, 8, 22, 1.0, 12.0); L6, _ = limb(d, 2, 5, 12, 0.5, 0.0)
aL, aT, aL6 = ang11(L, q, phi), ang11(T, q, phi), 2 * L6 + phi
rob = lambda x: float((np.nanpercentile(x, 84) - np.nanpercentile(x, 16)) / 2)
out = {}
print('robust scatter (half 16-84 %) about a 61-scan running median, in 11.5 um file samples')
for n, raw, cor in (('11.5 leading limb', L, aL), ('11.5 trailing limb', T, aT), ('6.7 leading limb (x2)', 2 * L6, aL6)):
    r, k = raw - smooth(raw), cor - smooth(cor); s = [rob(r), rob(k)]; out[n] = s
    print('  %-24s as stored %.3f   after timing model %.3f   (n=%d)' % (n, s[0], s[1], np.isfinite(raw).sum()))
# pattern: mean stored position for each state of the cycle, relative to its running mean
print('stored position of the Earth start by scan state (relative to running median), leading | trailing | 6.7 leading x2 ; model')
pat = []
for f in (0, 1):
    for qq in sorted(set(q[fill == f])):
        m = (q == qq) & (fill == f)
        if m.sum() < 50: continue
        k7, k364 = 7.0, 363.0
        mod = [-(ang11(k, qq, phi[m]) - k).mean() for k in (k7, k364)] + [-phi[m].mean()]
        pat.append(dict(fill=f, q=int(qq), n=int(m.sum()), lead=float(np.nanmedian((L - smooth(aL))[m])), trail=float(np.nanmedian((T - smooth(aT))[m])), lead67=float(np.nanmedian((2 * L6 - smooth(aL6))[m])), model_lead=float(mod[0]), model_trail=float(mod[1]), model67=float(mod[2])))
b = np.average([[p['lead'] - p['model_lead'], p['trail'] - p['model_trail'], p['lead67'] - p['model67']] for p in pat], axis=0, weights=[p['n'] for p in pat])
for p in pat: print('  fill %d q %2d n %4d   %6.2f | %6.2f | %6.2f    model %6.2f | %6.2f | %6.2f' % (p['fill'], p['q'], p['n'], p['lead'] - b[0], p['trail'] - b[1], p['lead67'] - b[2], p['model_lead'], p['model_trail'], p['model67']))
# peak to peak over each group of 4 consecutive scans
pp = lambda x: np.array([np.ptp(x[i:i + 4]) for i in range(0, ns - 3) if np.all(np.isfinite(x[i:i + 4])) and not (4228 <= i <= 4231)])
for n, x in (('11.5 leading', L), ('11.5 trailing', T), ('6.7 leading x2', 2 * L6)):
    v = pp(x); out['ptp ' + n] = [float(np.median(v)), float(np.percentile(v, 10)), float(np.percentile(v, 90))]
    print('peak-to-peak over 4 consecutive scans, %-15s median %.2f samples (10-90 %%: %.2f to %.2f) = %.2f deg = %.1f km at nadir' % (n, *out['ptp ' + n], np.median(v) * DTH, np.median(v) * np.radians(DTH) * 955))
v = np.array([np.ptp(-(phi)[i:i + 4]) for i in range(0, ns - 3)]); print('model peak-to-peak from phi alone: median %.2f' % np.median(v))
mid = (aL + aT) / 2; wid = aT - aL
print('Earth centre (both limbs, true angle units): median %.2f, 5-95 %% %.2f to %.2f ; width %.2f (%.2f to %.2f) = %.2f deg -> altitude %.0f km for R 6371' % (np.nanmedian(mid), *np.nanpercentile(mid, [5, 95]), np.nanmedian(wid), *np.nanpercentile(wid, [5, 95]), np.nanmedian(wid) * DTH, 6371 / np.sin(np.radians(np.nanmedian(wid) * DTH / 2)) - 6371))
np.savez(os.path.join(HERE, 'limb.npz'), L=L, T=T, L6=L6, aL=aL, aT=aT, aL6=aL6)
json.dump(dict(scatter=out, pattern=pat, centre=float(np.nanmedian(mid)), width=float(np.nanmedian(wid))), open(os.path.join(HERE, 'geometry_limb.json'), 'w'), indent=1)
