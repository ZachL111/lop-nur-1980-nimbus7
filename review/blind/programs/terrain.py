"""Question 3b, second method: offsets of the image against shorelines AND terrain.
Prediction: T = linear trend + b1 * land share + b2 * terrain height + b3 * sunlit-slope term, all averaged over each sample's footprint,
with every line of sight traced to the first point where it meets the terrain (so mountains are displaced and can hide what is behind them)."""
import os, sys, json, argparse
import numpy as np
from scipy.ndimage import uniform_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, RE, DTH, zenith
from geo import Geo, Shore
from dem import Dem
import orbit as O
FS = 4


def sun_vector(ms, dec=-8.959):
    """Earth-fixed unit vector to the sun; equation of time on 16 October = +14.4 min"""
    lon = -(ms / 3600000.0 + 14.4 / 60 - 12) * 15; la, lo = np.radians(dec), np.radians(lon)
    return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def trace(G, dem, ti, al, mode, hmax, roll=0., pitch=0., yaw=0., n=48):
    """first intersection of each line of sight with the terrain; returns lat, lon, height (km)"""
    P0, R, d = G.pos(ti, al, h=0.0, mode=mode, ecef=True, roll=roll, pitch=pitch, yaw=yaw); P1, _, _ = G.pos(ti, al, h=hmax, mode=mode, ecef=True, roll=roll, pitch=pitch, yaw=yaw)
    lat = np.full(P0.shape[:2], np.nan); lon = lat.copy(); z = lat.copy(); done = ~np.isfinite(P0[..., 0]); f0 = None; g0 = None
    fr = np.linspace(0, 1, n)
    for j, f in enumerate(fr):
        P = P1 * (1 - f) + P0 * f; la, lo = O.to_ll(P); hray = hmax * (1 - f); zt = np.nan_to_num(dem(la, lo) / 1000.0); zt = np.maximum(zt, 0.0) if j == n - 1 else zt; g = hray - zt
        new = (~done) & (g <= 0)
        if new.any():
            if g0 is None: w = np.ones(new.sum())
            else: w = np.clip(g0[new] / np.maximum(g0[new] - g[new], 1e-6), 0, 1)
            fb = (fr[j - 1] if j else 0) * (1 - w) + f * w; Q = P1[new] * (1 - fb)[:, None] + P0[new] * fb[:, None]; a, b = O.to_ll(Q); lat[new], lon[new] = a, b; z[new] = np.nan_to_num(dem(a, b)) / 1000.0
        done |= new; g0 = g
    left = ~done & np.isfinite(P0[..., 0])
    if left.any(): a, b = O.to_ll(P0[left]); lat[left], lon[left], z[left] = a, b, 0.0
    return lat, lon, z


def predictors(G, dem, M, i0, i1, k0, k1, mode, ms, hmax, pad=7, ps=5, day=True):
    ti = np.arange(i0 - ps, i1 + ps, 1 / FS); al = np.arange(k0 - pad, k1 + pad, 1 / FS)
    lat, lon, z = trace(G, dem, np.clip(ti, 0, 4859)[:, None], al[None, :], mode, hmax)
    L = np.nan_to_num(M(lat, lon)); F = [L, z]
    if day:
        dl = 0.02; cs = np.cos(np.radians(lat)); zx = (dem(lat, lon + dl / cs) - dem(lat, lon - dl / cs)) / 1000 / (2 * dl * 111.2); zy = (dem(lat + dl, lon) - dem(lat - dl, lon)) / 1000 / (2 * dl * 111.2)
        s = sun_vector(ms); la, lo = np.radians(lat), np.radians(lon); up = np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1); ea = np.stack([-np.sin(lo), np.cos(lo), 0 * lo], -1); no = np.cross(up, ea)
        su, se, sn = up @ s, ea @ s, no @ s; F.append(np.nan_to_num((-zx * se - zy * sn) / np.sqrt(1 + zx ** 2 + zy ** 2)))       # extra sunlight on the slope compared with flat ground
    kc = (k0 + k1) / 2; eta = abs(kc - 184) * DTH; zen = float(zenith(eta)); D = RE * np.sin(np.radians(zen - eta)) / np.sin(np.radians(max(eta, 0.3))); wt = np.radians(0.40) * D / 8.0
    sm = lambda f: uniform_filter(uniform_filter(uniform_filter(f, (max(1, int(round(wt * FS))), 1)), (1, 5)), (1, 4))
    return [sm(f) for f in F], ti[0], al[0]


def surface(T, A, F, ti0, al0, i0, DK, DI, ok, sun=None):
    """explained share of variance (R2, after removing a linear trend) for each trial shift; regressors in F share one shift"""
    ii, kk = np.mgrid[0:T.shape[0], 0:T.shape[1]]; X = np.stack([np.ones(ok.sum()), ii[ok] - T.shape[0] / 2, kk[ok] - T.shape[1] / 2], 1).astype(float); Q, _ = np.linalg.qr(X)
    y = T[ok] - Q @ (Q.T @ T[ok]); yy = y @ y; S = np.zeros((len(DI), len(DK))); bi = (ii[ok] + i0 - ti0) * FS; bk = (A[ok] - al0) * FS; C = np.zeros((len(DI), len(DK), len(F)))
    for a, di in enumerate(DI):
        P = [map_coordinates(f, [np.tile(bi + di * FS, len(DK)), np.concatenate([bk + dk * FS for dk in DK])], order=1, mode='nearest').reshape(len(DK), -1) for f in F]
        for b in range(len(DK)):
            B = np.stack([p[b] for p in P], 1); B = B - Q @ (Q.T @ B); G_ = B.T @ B; G_ += np.diag(np.diag(G_)) * 1e-6 + 1e-9 * np.eye(len(F)); v = B.T @ y; c = np.linalg.solve(G_, v)
            if sun is not None and c[sun] < 0:                                # sunlit slopes cannot be colder: leave the term out
                keep = [j for j in range(len(F)) if j != sun]; c = np.zeros(len(F)); c[keep] = np.linalg.solve(G_[np.ix_(keep, keep)], v[keep]) if keep else 0
            S[a, b] = (c @ v) / yy; C[a, b] = c
    return S, C


def locate(T, A, F, ti0, al0, i0, DK, DI, sun=None):
    ok = np.isfinite(T)
    for _ in range(3):                                                        # drop samples much colder than predicted (cloud), then repeat
        S, C = surface(T, A, F, ti0, al0, i0, DK, DI, ok, sun); a, b = np.unravel_index(np.argmax(S), S.shape)
        ii, kk = np.mgrid[0:T.shape[0], 0:T.shape[1]]; P = np.stack([map_coordinates(f, [(ii + i0 - ti0 + DI[a]) * FS, (A - al0 + DK[b]) * FS], order=1, mode='nearest') for f in F], -1)
        X = np.concatenate([np.stack([np.ones(T.shape), ii, kk], -1), P], -1); co, *_ = np.linalg.lstsq(X[ok], T[ok], rcond=None); r = T - X @ co; s = 1.4826 * np.nanmedian(np.abs(r[ok] - np.median(r[ok])))
        new = np.isfinite(T) & (r > -3.0 * s) & (r < 4 * s)
        if new.sum() < 0.6 * T.size: break
        ok = new
    S, C = surface(T, A, F, ti0, al0, i0, DK, DI, ok, sun); a, b = np.unravel_index(np.argmax(S), S.shape); R2 = S[a, b]
    if a in (0, S.shape[0] - 1) or b in (0, S.shape[1] - 1): return dict(dk=np.nan, di=np.nan, r2=float(R2), sk=np.nan, si=np.nan, n=int(ok.sum()), coef=C[a, b].tolist(), base=float(np.median(S)))
    cb = S[a, b - 1] - 2 * S[a, b] + S[a, b + 1]; ca = S[a - 1, b] - 2 * S[a, b] + S[a + 1, b]; hk, hi = DK[1] - DK[0], DI[1] - DI[0]
    neff = ok.sum() / 8.0; sg = lambda c, h: float(np.sqrt((1 - R2) / max(abs(c) / 2 / h ** 2, 1e-9) / neff))
    return dict(dk=float(DK[b] + hk * 0.5 * (S[a, b - 1] - S[a, b + 1]) / cb), di=float(DI[a] + hi * 0.5 * (S[a - 1, b] - S[a + 1, b]) / ca), r2=float(R2), sk=sg(cb, hk), si=sg(ca, hi), n=int(ok.sum()), coef=C[a, b].tolist(), base=float(np.median(S)))


def one_window(o, G, sh, i0, k0, NS, NK, zoom, modes=('file', 'true'), DK=np.arange(-5, 5.01, .25), DI=np.arange(-3, 3.01, .25), dem=None, relief_min=None):
    w = slice(i0, i0 + NS), slice(k0, k0 + NK); lat, lon = o['lat'][w], o['lon'][w]
    if not np.isfinite(lat).all(): return None
    c = np.median(lon); lr = (lon - c + 180) % 360 - 180; la0, la1 = lat.min() - 1.5, lat.max() + 1.5; cs = max(np.cos(np.radians(max(abs(la0), abs(la1)))), .03)
    if np.ptp(lr) > 50 or max(abs(la0), abs(la1)) > 84: return None
    lo0, lo1 = c + lr.min() - 2.0 / cs, c + lr.max() + 2.0 / cs; cc = (lo0 + 180) % 360 - 180; lo1 += cc - lo0; lo0 = cc
    dem = dem or Dem(zoom, lo0, lo1, la0, la1); z = np.nan_to_num(dem(lat, lon)); land = o['land'][w].mean()
    if relief_min is not None and not (0.08 < land < 0.92 or np.std(z) > relief_min): return None
    M = sh.grid(lo0, lo1, la0, la1, .01, lonstep=.01 / cs); ms = o['t_ms'][i0 + NS // 2]; lam = np.radians(np.median(lon)); s = sun_vector(ms); la = np.radians(np.median(lat)); day = (np.cos(la) * np.cos(lam) * s[0] + np.cos(la) * np.sin(lam) * s[1] + np.sin(la) * s[2]) > 0.1
    hmax = max(0.3, float(np.nanmax(dem.a)) / 1000 + 0.05)
    F, a0, b0 = predictors(G, dem, M, i0, i0 + NS, k0, k0 + NK, 'file', ms, hmax, day=day)
    r = dict(i0=i0, k0=k0, ns=NS, nk=NK, lat=float(np.median(lat)), lon=float(np.median(lon) % 360), land=float(land), relief=float(np.std(z)), day=bool(day))
    use = [f for f in range(len(F)) if np.std(F[f]) > 1e-4]; sun = use.index(2) if 2 in use else None; F = [F[f] for f in use]
    if not F: return None
    for m in modes:
        r[m] = locate(o['T11'][w], (G.A_file if m == 'file' else G.A_true)[w], F, a0, b0, i0, DK, DI, sun)
        r[m]['terms'] = [('land', 'height', 'sun')[f] for f in use]
    return r


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--zoom', type=int, default=6); ap.add_argument('--start', type=int, default=0); ap.add_argument('--stop', type=int, default=4860); ap.add_argument('--ns', type=int, default=48); ap.add_argument('--nk', type=int, default=40); ap.add_argument('--di', type=int, default=32); ap.add_argument('--dk', type=int, default=28); ap.add_argument('--out', default='terrain_windows.json'); ap.add_argument('--kmin', type=int, default=14); ap.add_argument('--kmax', type=int, default=354)
    a = ap.parse_args(); o = scene(); G = Geo(); sh = Shore('h'); res = []
    for i0 in range(a.start, a.stop - a.ns, a.di):
        if i0 < 4231 < i0 + a.ns: continue
        for k0 in range(a.kmin, a.kmax - a.nk + 1, a.dk):
            if o['land'][i0:i0 + a.ns, k0:k0 + a.nk].mean() < 0.08 or not np.isfinite(o['lat'][i0:i0 + a.ns, k0:k0 + a.nk]).all(): continue
            r = one_window(o, G, sh, i0, k0, a.ns, a.nk, a.zoom, relief_min=250.)
            if r: res.append(r)
    json.dump(res, open(os.path.join(HERE, a.out), 'w')); print('windows', len(res))
