"""Sample times/angles and viewing geometry of one orbit. The physics (Kepler + J2 orbit, scan plane, ellipsoid hit) is taken from the decoder's orbit.py;
the handling of the frame phase for any orbit, the regional selection and the partial derivatives are mine."""
import sys; sys.path.insert(0, 'indep/work/')
import numpy as np
from scipy.optimize import least_squares
import tape, orbit as O
DTH = 360.0 / 1062.5; WE3 = np.array([0, 0, O.WE])
G115 = 0.64 * (np.arange(34) - 1) / 32.; G115[0] = G115[33] - 1            # clock model of the decoder (33 samples of 1.2 ms per 40 ms frame, the 34th is a copy)


def phases(c115, tq):
    """phase q of the copied sample and start slip phi of every scan (file samples); robust to uniform scenes and time gaps"""
    c = c115.astype(int); eq = c[:, 1:] == c[:, :-1]
    qs = np.arange(0, 34, 2)
    fr = np.stack([eq[:, [k for k in range(q, 367, 34) if 9 <= k <= 355]].mean(1) for q in range(34)], 1)
    n = np.round((tq - tq[0]) / 5.0).astype(int)
    # phi (mod 34) for each candidate q
    ph = np.stack([(2 * ((-(q // 2)) % 17) - 1062.5 * n) % 34 for q in range(34)], 1)
    good = (fr == 1).sum(1) == 1; best = fr.argmax(1); p0 = ph[np.arange(len(n)), best]
    q = best.copy(); phi = np.zeros(len(n)); 
    z = np.exp(2j * np.pi * p0 / 34); w = good * 1.0
    # running circular mean over +-20 good scans as the reference branch
    k = np.ones(41); ref = np.convolve(z * w, k, 'same'); ref = np.angle(ref) / 2 / np.pi * 34
    d = (ph - ref[:, None] + 17) % 34 - 17
    score = fr - 0.02 * np.abs(d) - 1.0 * (np.abs(d) > 4)
    q = score.argmax(1); r = np.arange(len(n)); dd = d[r, q]
    refu = np.unwrap(ref / 34 * 2 * np.pi) / 2 / np.pi * 34
    return q, refu + dd, fr[r, q], n


def true_angle(q, phi):
    k = np.arange(368); m = (k[None] - q[:, None] - 1) % 34
    return k[None] + G115[m] + phi[:, None], m


def kp_of(x):
    e = np.hypot(x[1], x[2]); w = np.arctan2(x[2], x[1]); return (x[0], e, x[3], x[4], w, x[5] - w)


def pos(x, t, A, h=0.0, roll=0., pitch=0., yaw=0., full=False):
    """t: scan times (s after node), A: angle in file samples (nadir 184), shape (nscan, nk). Angles in degrees, may be arrays over scans (nscan,1)."""
    r, v, _ = O.kepler(kp_of(x), np.asarray(t, float)); eta = np.radians((A - 184) * DTH) * (1 + x[7]) + x[6]; dt = (A - 184) * DTH / 360 * 1.25
    R = r[:, None] + (v - np.cross(WE3, r))[:, None] * dt[..., None]; V = np.repeat(v[:, None], A.shape[1], 1)
    z = -O.geodetic_nadir(R); X = V - (V * z).sum(-1, keepdims=True) * z; X /= np.linalg.norm(X, axis=-1, keepdims=True); Y = np.cross(z, X)
    yw = np.radians(yaw) + x[8]; p = np.radians(pitch) + x[9]; e = eta + np.radians(roll); yw, p = np.broadcast_to(yw, e.shape), np.broadcast_to(p, e.shape)
    X1 = X * np.cos(yw)[..., None] + Y * np.sin(yw)[..., None]; Y1 = -X * np.sin(yw)[..., None] + Y * np.cos(yw)[..., None]
    d = -z * np.cos(e)[..., None] + Y1 * np.sin(e)[..., None]; d = d * np.cos(p)[..., None] + X1 * np.sin(p)[..., None]
    P = O.hit(R, d, h); la, lo = O.to_ll(P)
    if not full: return la, lo
    # zenith angle at the ground and azimuth pointing AWAY from the satellite
    sla, cla, slo, clo = np.sin(np.radians(la)), np.cos(np.radians(la)), np.sin(np.radians(lo)), np.cos(np.radians(lo))
    U = np.stack([cla * clo, cla * slo, sla], -1); E = np.stack([-slo, clo, 0 * slo], -1); N = np.cross(U, E)
    s = R - P; s /= np.linalg.norm(s, axis=-1, keepdims=True); cz = (s * U).sum(-1); zen = np.degrees(np.arccos(np.clip(cz, -1, 1)))
    ae, an = -(s * E).sum(-1), -(s * N).sum(-1); hyp = np.hypot(ae, an) + 1e-12; rng = np.linalg.norm(R - P, axis=-1)
    return la, lo, zen, ae / hyp, an / hyp, rng


def fit_orbit(o, sel):
    """orbit and constant pointing that the file's own positions imply. sel: scans to use."""
    t = (o['t_ms'] - o['ascnode_ms']) / 1000.0; g = np.arange(11, 84, 4); la, lo = o['glat'][sel][:, g], o['glon'][sel][:, g]; A = np.broadcast_to(g * 4.0, (len(sel), len(g)))
    def res(x):
        y, z = pos(x, t[sel], A); e, n = O.enu_km(y, z, la, lo); return np.concatenate([np.nan_to_num(e, nan=500.).ravel(), np.nan_to_num(n, nan=500.).ravel()])
    x0 = np.array([7330., 0., 0., np.radians(99.28), np.radians(o['lon_asc']), 0., 0., 0., 0., 0.]); sc = np.full(10, 1e-3); sc[0] = 1.
    f = least_squares(res, x0, x_scale=sc, loss='soft_l1', f_scale=2.0, max_nfev=60); r = res(f.x); return f.x, float(np.median(np.abs(r))), float(np.sqrt(np.mean(np.minimum(np.abs(r), 50) ** 2))), t
