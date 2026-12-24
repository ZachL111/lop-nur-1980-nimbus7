import sys, time; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, geom, orbit as O
from register import limb
F = tape.files(); np.set_printoptions(linewidth=220, precision=2, suppress=True); rows = []
for f in F[::11]:
    o = tape.read(f); q, phi, fr, n = geom.phases(o['c115'], o['tq']); N = len(q); s = np.arange(60, N - 60); A, m = geom.true_angle(q, phi); g = A - np.arange(368)[None] - phi[:, None]    # clock pattern only
    A0 = np.arange(368)[None] + g                                       # without start slip
    L, R = limb(o, s, A0[s]); mid = (L + R) / 2; p4 = np.convolve(phi, np.ones(4) / 4, 'same')[s]; d4 = phi[s] - p4
    # smooth the limb over 4 scans; regress on slow phi in pieces of 400 scans (differences between neighbouring 40-scan means), and on the four-line part
    m4 = np.convolve(np.nan_to_num(mid, nan=np.nanmedian(mid)), np.ones(4) / 4, 'same'); a = d4; b = mid - m4; ok = np.isfinite(b) & (np.abs(b) < 3) & np.isfinite(mid); s4 = np.polyfit(a[ok], b[ok], 1)[0]
    blk = np.arange(len(s)) // 40; M = np.array([np.nanmedian(mid[blk == z]) for z in range(blk.max())]); P = np.array([np.mean(p4[blk == z]) for z in range(blk.max())]); dM, dP = np.diff(M), np.diff(P); k = np.abs(dP) > .1; s1 = np.sum(dM[k] * dP[k]) / np.sum(dP[k] ** 2) if k.sum() > 3 else np.nan
    tr = np.polyfit(np.arange(len(P)), P, 1)[0] * len(P); tm = np.polyfit(np.arange(len(M)), M, 1)[0] * len(M)
    print(o['orbit'], 'four-line slope %.2f (expect -1)' % s4, 'slow slope %.2f (n %d)' % (s1, k.sum()), 'phi slow drift over the orbit %.1f, limb middle drift %.1f' % (tr, tm), 'P', P[::12], 'M', M[::12])
