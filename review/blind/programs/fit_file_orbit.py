"""Finds the orbit, pointing and sample-angle pattern that the FILE's own latitudes/longitudes imply. Nothing external goes in.
Out: fileorbit.npz  (x = a, e cos w, e sin w, inc, node, mean arg. of latitude at node time, nadir offset, step error, yaw, pitch;
     A_file, A_true = scan angle of every 11.5 um sample in units of 0.33882 deg, zero of the scale = sample index 184 of the file's own scale)"""
import os, sys
import numpy as np
from scipy.optimize import least_squares
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, DTH
import orbit as O
o = load(); t = (o['t_ms'] - o['ascnode_ms']) / 1000.0; q, fill, phi = o['q'], o['fill'].astype(int), o['phi']; cls = q + 100 * fill
g = np.arange(2, 91); ga = np.arange(7, 84, 4); idx = np.arange(0, 4860, 7)


def geom(x, ii, gg, off):
    a, e1, e2, inc, raan, lam, c0, st, yaw, pitch = x
    e = np.hypot(e1, e2); w = np.arctan2(e2, e1); r, v, _ = O.kepler((a, e, inc, raan, w, lam - w), t[ii])
    units = gg[None, :] * 4 - 184 + off
    eta = np.radians(units * DTH) * (1 + st) + c0; dt = np.radians(units * DTH) / (2 * np.pi) * 1.25           # seconds from the nadir view
    R = r[:, None] + (v - np.cross(np.array([0, 0, O.WE]), r))[:, None] * dt[..., None]; V = np.repeat(v[:, None], len(gg), 1)
    return O.to_ll(O.hit(R, O.look(R, V, eta, yaw=yaw, pitch=pitch)))


OFF = np.zeros((4860, 92)); x = np.array([7330., 0., 0., np.radians(99.28), np.radians(82.0), 0., 0., 0., 0., 0.]); sc = np.full(10, 1e-3); sc[0] = 1.
for it in range(4):
    la, lo, off = o['glat'][idx][:, ga], o['glon'][idx][:, ga], OFF[idx][:, ga]
    def res(x):
        y, z = geom(x, idx, ga, off); e, n = O.enu_km(y, z, la, lo); return np.concatenate([np.nan_to_num(e, nan=500.).ravel(), np.nan_to_num(n, nan=500.).ravel()])
    f = least_squares(res, x, x_scale=sc, loss='soft_l1', f_scale=0.7, max_nfev=300); x = f.x; r = res(x)
    ii = np.arange(4860); y, z = geom(x, ii, g, OFF[:, g]); y2, z2 = geom(x, ii, g, OFF[:, g] + 0.5)
    e, n = O.enu_km(o['glat'][:, g], o['glon'][:, g], y, z); ex, nx = O.enu_km(y2, z2, y, z); L = np.hypot(ex, nx)
    s = (e * ex + n * nx) / L ** 2 * 0.5; c = (-e * nx + n * ex) / L
    print('iteration %d  rms %.2f km  median |error| %.2f km' % (it, np.sqrt(np.mean(r ** 2)), np.median(np.abs(r))))
    if it < 3:
        for k in np.unique(cls): m = np.where(cls == k)[0]; OFF[np.ix_(m, g)] += np.nanmedian(s[m], 0)[None]
        # the zero of the scale stays the file's nadir: put any common offset into c0
print('file orbit: a %.1f km  e %.5f  inclination %.3f  node longitude %.3f  nadir offset %.4f deg  step %.5f deg  yaw %.4f  pitch %.4f deg' % (x[0], np.hypot(x[1], x[2]), *np.degrees(x[3:5]), np.degrees(x[6]), (1 + x[7]) * DTH, *np.degrees(x[8:10])))
print('error left, along scan (samples) half 16-84 %%: %.3f ; across scan (km): median %.2f, half 16-84 %% %.2f' % ((np.nanpercentile(s[:, 5:-5], 84) - np.nanpercentile(s[:, 5:-5], 16)) / 2, np.nanmedian(c), (np.nanpercentile(c, 84) - np.nanpercentile(c, 16)) / 2))
for a in range(0, 4860, 405):
    print('  scans %4d-%4d  along-scan error median %.3f samples, across-scan median %.2f km' % (a + 1, a + 405, np.nanmedian(s[a:a + 405, 5:-5]), np.nanmedian(c[a:a + 405])))
k = np.arange(368); OFF[:, 0] = OFF[:, 1] = OFF[:, 2]; OFF[:, 91] = OFF[:, 90]
A_file = np.stack([k + np.interp(k / 4.0, np.arange(92), OFF[i]) for i in range(4860)])
m = (k[None] - q[:, None] - 1) % 34
A_true = k + m / 33.0 + phi[:, None]
C = np.mean((A_true - A_file)[:, 20:350]); A_true = A_true - C
alt = np.linalg.norm(O.kepler((x[0], np.hypot(x[1], x[2]), x[3], x[4], np.arctan2(x[2], x[1]), x[5] - np.arctan2(x[2], x[1])), t)[0], axis=1)
print('C = %.3f samples. True minus file angle (samples): rms %.2f, 2.5-97.5 %% %.2f to %.2f' % (C, np.std((A_true - A_file)[:, 20:350]), *np.percentile((A_true - A_file)[:, 20:350], [2.5, 97.5])))
print('distance from Earth centre: min %.0f max %.0f km' % (alt.min(), alt.max()))
np.savez_compressed(os.path.join(HERE, 'fileorbit.npz'), x=x, A_file=A_file.astype('f4'), A_true=A_true.astype('f4'), C=C, t=t)
