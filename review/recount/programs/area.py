"""Stage 4: predicted areas. ERA5 winds, 5-18 km, 90 % highest-density region on the 10 km grid."""
import sys, os; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, datetime as dt
DRIFT = 7425.0; LEV = 27; EL = os.listdir(tape.INP + 'era5'); HAVE = {v: sorted(f[2:12] for f in EL if f[0] == v and f.endswith('.npy')) for v in 'uvz'}; SETS = {v: set(HAVE[v]) for v in 'uvz'}; _c = {}
stamp = lambda d: d.strftime('%Y%m%d%H')
def rd(v, s):
    k = (v, s)
    if k not in _c:
        if len(_c) > 14: _c.pop(next(iter(_c)))
        _c[k] = np.load(tape.INP + 'era5/%s_%s.npy' % (v, s)).astype('f4')
    return _c[k]


def field(v, hour, reach=3):
    """field of variable v at a whole hour; if the file is missing: linear between the nearest hours before and after (at most `reach` h away), else the nearest one, else for z the same hour of a neighbouring day"""
    s = stamp(hour)
    if s in SETS[v]: return rd(v, s), 'ok'
    b = [k for k in range(1, reach + 1) if stamp(hour - dt.timedelta(hours=k)) in SETS[v]]; a = [k for k in range(1, reach + 1) if stamp(hour + dt.timedelta(hours=k)) in SETS[v]]
    if b and a: kb, ka = b[0], a[0]; return (rd(v, stamp(hour - dt.timedelta(hours=kb))) * ka + rd(v, stamp(hour + dt.timedelta(hours=ka))) * kb) / (ka + kb), 'between'
    if b or a: h = hour - dt.timedelta(hours=b[0]) if b else hour + dt.timedelta(hours=a[0]); return rd(v, stamp(h)), 'nearest'
    if v == 'z':
        for d in range(1, 6):
            for sg in (-1, 1):
                for k in (0, 1, -1, 2, -2):
                    h = hour + dt.timedelta(days=sg * d, hours=k)
                    if stamp(h) in SETS[v]: return rd(v, stamp(h)), 'other day'
    return None, 'missing'


def prof(F, la, lo):
    """bilinear in the horizontal: (27, n)"""
    y, x = (la - 28.) / .25, (lo - 66.) / .25; i, j = np.clip(np.floor(y).astype(int), 0, F.shape[1] - 2), np.clip(np.floor(x).astype(int), 0, F.shape[2] - 2); a, b = y - i, x - j
    return F[:, i, j] * (1 - a) * (1 - b) + F[:, i + 1, j] * a * (1 - b) + F[:, i, j + 1] * (1 - a) * b + F[:, i + 1, j + 1] * a * b


def atheight(Z, V, h):
    """linear in height; levels run from 50 hPa (high) down to 950 hPa"""
    n = Z.shape[1]; k = np.clip((Z > h[None]).sum(0), 1, LEV - 1); q = np.arange(n); z1, z2 = Z[k - 1, q], Z[k, q]; f = np.clip((h - z2) / (z1 - z2), 0, 1); return [v[k - 1, q] * f + v[k, q] * (1 - f) for v in V]


def drift(lat, lon, timg, heights, delays, steps=24, drift_s=DRIFT):
    """end points (lat, lon, height) of the puffs; timg = datetime of the image at the site"""
    mid = timg - dt.timedelta(seconds=drift_s / 2); h0 = mid.replace(minute=0, second=0, microsecond=0); h1 = h0 + dt.timedelta(hours=1); st = {}; F = {}
    for v in 'uvz':
        for n, hh in enumerate((h0, h1)):
            f, how = field(v, hh); F[v, n] = f; st[v + str(n)] = how
            if f is None: return None, st
    HH, DD = np.meshgrid(heights, delays, indexing='ij'); h = HH.ravel() * 1000.; d = DD.ravel(); la, lo = np.full(h.shape, float(lat)), np.full(h.shape, float(lon)); t0 = timg - dt.timedelta(seconds=drift_s); tsec = d.copy(); step = (drift_s - d) / steps; base = (t0 - h0).total_seconds()
    def wind(la, lo, ts):
        w = np.clip((base + ts) / 3600., 0, 1); u = []
        for n in (0, 1): Z = prof(F['z', n], la, lo) / 9.80665; u.append(atheight(Z, [prof(F['u', n], la, lo), prof(F['v', n], la, lo)], h))
        return u[0][0] * (1 - w) + u[1][0] * w, u[0][1] * (1 - w) + u[1][1] * w
    k = 180 / np.pi / 6371000.
    for s in range(steps):
        u, v = wind(la, lo, tsec); lm, om = la + v * step / 2 * k, lo + u * step / 2 * k / np.cos(np.radians(la)); u, v = wind(lm, om, tsec + step / 2); la, lo = la + v * step * k, lo + u * step * k / np.cos(np.radians(lm)); tsec = tsec + step
    return (la, lo, h / 1000.), st


def region(end, ex, ey, zen, sig=(10., 18.5625, 8., 5.), share=.90, ground=True):
    """smallest set of cells holding `share` of the possible places. ex, ey, zen: view geometry of the pass on the grid"""
    la, lo, h = end; x, y = G.fwd(la, lo); i, j = np.clip(((y - G.Y0) / G.CELL).astype(int), 0, G.NY - 1), np.clip(((x - G.X0) / G.CELL).astype(int), 0, G.NX - 1); zz = zen[i, j]; good = np.isfinite(zz)
    zf = np.where(good, zz, np.nanmedian(zz) if good.any() else 60.); a, b = np.where(good, ex[i, j], np.nanmedian(ex[i, j]) if good.any() else 1.), np.where(good, ey[i, j], np.nanmedian(ey[i, j]) if good.any() else 0.); t = np.tan(np.radians(np.minimum(zf, 80.))); hh = h - (G.H[i, j] if ground else 0.); x, y = x + hh * t * a, y + hh * t * b
    r = np.median(G.ROT[i, j]); sE = sig[0] ** 2 + sig[1] ** 2 + sig[2] ** 2; sN = sig[0] ** 2 + sig[1] ** 2 + sig[3] ** 2; c, s = np.cos(r), np.sin(r); C = np.array([[c * c * sE + s * s * sN, c * s * (sE - sN)], [c * s * (sE - sN), s * s * sE + c * c * sN]]); Q = np.linalg.inv(C)
    # window on an extended index range so that places outside the grid are not lost
    m = 90.; j0, j1 = int(np.floor((x.min() - m - G.X0) / 10)), int(np.ceil((x.max() + m - G.X0) / 10)); i0, i1 = int(np.floor((y.min() - m - G.Y0) / 10)), int(np.ceil((y.max() + m - G.Y0) / 10)); gx, gy = G.X0 + 10 * (np.arange(j0, j1) + .5), G.Y0 + 10 * (np.arange(i0, i1) + .5)
    P = np.zeros((len(gy), len(gx))); 
    for q in range(0, len(x), 400):
        dx, dy = gx[None, :] - x[q:q + 400, None], gy[None, :] - y[q:q + 400, None]; e = np.exp(-.5 * Q[0, 0] * dx ** 2).astype('f8'); f = np.exp(-.5 * Q[1, 1] * dy ** 2)
        if abs(Q[0, 1]) < 1e-9: P += np.einsum('ni,nj->ij', f, e)
        else: P += np.einsum('ni,nj,nij->ij', f, e, np.exp(-Q[0, 1] * dx[:, None, :] * dy[:, :, None]), optimize=False)
    P /= P.sum(); o = np.argsort(P.ravel())[::-1]; cs = np.cumsum(P.ravel()[o]); n = int(np.searchsorted(cs, share)) + 1; a_, b_ = np.unravel_index(o[:n], P.shape); return np.stack([a_ + i0, b_ + j0], 1), (float(np.mean(x)), float(np.mean(y)))
