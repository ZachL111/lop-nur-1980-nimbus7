"""Second step after fit_file_orbit.py: the file's positions also contain a slowly varying pitch and yaw. Extract them scan by scan,
find single scans whose positions are wrong, and store a smooth description of the file's geolocation (fileatt.npz)."""
import os, sys, json
import numpy as np
from scipy.ndimage import median_filter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, DTH
import orbit as O
o = load(); f = np.load(os.path.join(HERE, 'fileorbit.npz')); x = f['x']; t = f['t']; g = np.arange(3, 90); u = f['A_file'][:, g * 4] - 184
e = np.hypot(x[1], x[2]); w = np.arctan2(x[2], x[1]); r, v, _ = O.kepler((x[0], e, x[3], x[4], w, x[5] - w), t)
def P(du=0., dp=0., dy=0.):
    eta = np.radians((u + du) * DTH) * (1 + x[7]) + x[6]; dt = np.radians((u + du) * DTH) / (2 * np.pi) * 1.25
    R = r[:, None] + (v - np.cross(np.array([0, 0, O.WE]), r))[:, None] * dt[..., None]; V = np.repeat(v[:, None], len(g), 1)
    p = np.broadcast_to(np.asarray(dp + x[9]), (4860,))[:, None]; q = np.broadcast_to(np.asarray(dy + x[8]), (4860,))[:, None]
    z = -O.geodetic_nadir(R); X = V - (V * z).sum(-1, keepdims=True) * z; X /= np.linalg.norm(X, axis=-1, keepdims=True); Y = np.cross(z, X)
    X1 = X * np.cos(q)[..., None] + Y * np.sin(q)[..., None]; Y1 = -X * np.sin(q)[..., None] + Y * np.cos(q)[..., None]
    d = -z * np.cos(eta)[..., None] + Y1 * np.sin(eta)[..., None]; d = d * np.cos(p)[..., None] + X1 * np.sin(p)[..., None]
    return O.to_ll(O.hit(R, d))
def comps(lat, lon, base, step):
    e1, n1 = O.enu_km(lat, lon, *base); ex, nx = O.enu_km(*step, *base); L = np.hypot(ex, nx); return (e1 * ex + n1 * nx) / L ** 2 * 0.5, (-e1 * nx + n1 * ex) / L
pitch, yaw = np.zeros(4860), np.zeros(4860); D = np.radians(0.1)
for it in range(3):
    b, st = P(0, pitch, yaw), P(.5, pitch, yaw)
    s, c = comps(o['glat'][:, g], o['glon'][:, g], b, st); _, cp = comps(*P(0, pitch + D, yaw), b, st); _, cy = comps(*P(0, pitch, yaw + D), b, st)
    ok = np.isfinite(c) & np.isfinite(cp) & np.isfinite(cy); w_ = np.where(ok, 1.0, 0)
    c0, p0, y0 = np.nan_to_num(c), np.nan_to_num(cp) / D, np.nan_to_num(cy) / D
    a11, a12, a22 = (w_ * p0 * p0).sum(1), (w_ * p0 * y0).sum(1), (w_ * y0 * y0).sum(1); b1, b2 = (w_ * p0 * c0).sum(1), (w_ * y0 * c0).sum(1); det = a11 * a22 - a12 ** 2
    pitch += (a22 * b1 - a12 * b2) / det; yaw += (a11 * b2 - a12 * b1) / det
b, st = P(0, pitch, yaw), P(.5, pitch, yaw); s, c = comps(o['glat'][:, g], o['glon'][:, g], b, st)
sm = np.median(s[:, 5:-5], 1); bad = np.where((np.abs(sm - median_filter(sm, 9)) > 0.5) | (np.abs(np.degrees(pitch - median_filter(pitch, 9))) > 0.15))[0]
good = np.setdiff1d(np.arange(4860), bad)
ps, ys = np.interp(np.arange(4860), good, pitch[good]), np.interp(np.arange(4860), good, yaw[good])
seg = [(0, 3830), (3830, 4231), (4231, 4860)]
print('single scans with displaced positions (1-based):', [int(b + 1) for b in bad], 'spacing', np.diff(bad))
for k in bad:
    e1, n1 = O.enu_km(o['glat'][k, 46], o['glon'][k, 46], (o['glat'][k - 1, 46] + o['glat'][min(k + 1, 4859), 46]) / 2, (o['glon'][k - 1, 46] + o['glon'][min(k + 1, 4859), 46]) / 2)
    print('   scan %d displaced near nadir by %.0f km' % (k + 1, np.hypot(e1, n1)))
m9 = lambda a: median_filter(a, 9)
fl = (o['flags'] & 0x0400) > 0
print('file pitch (deg) mean %.3f, range %.3f to %.3f ; yaw mean %.3f, range %.3f to %.3f' % (np.degrees(x[9] + m9(ps).mean()), *np.degrees(x[9] + np.percentile(m9(ps), [0.5, 99.5])), np.degrees(x[8] + m9(ys).mean()), *np.degrees(x[8] + np.percentile(m9(ys), [0.5, 99.5]))))
print('scans with flag bit 10: %d to %d, there pitch spread %.4f yaw spread %.4f deg (elsewhere %.4f, %.4f)' % (np.where(fl)[0][0] + 1, np.where(fl)[0][-1] + 1, np.degrees(np.std(pitch[fl])), np.degrees(np.std(yaw[fl])), np.degrees(np.std(pitch[good])), np.degrees(np.std(yaw[good]))))
b, st = P(0, m9(ps), m9(ys)), P(.5, m9(ps), m9(ys)); s, c = comps(o['glat'][:, g], o['glon'][:, g], b, st)
print('file positions reproduced: across-scan error half 16-84 %% %.2f km, 95 %% within %.2f km ; along-scan %.3f samples, 95 %% within %.3f' % ((np.nanpercentile(c, 84) - np.nanpercentile(c, 16)) / 2, np.nanpercentile(np.abs(c), 95), (np.nanpercentile(s, 84) - np.nanpercentile(s, 16)) / 2, np.nanpercentile(np.abs(s), 95)))
np.savez(os.path.join(HERE, 'fileatt.npz'), pitch=x[9] + m9(ps), yaw=x[8] + m9(ys), bad=bad)
