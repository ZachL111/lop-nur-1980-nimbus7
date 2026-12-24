"""Question 3b: offsets of the image against shorelines (GSHHG), window by window, over the whole orbit.
For each window the land share of every sample's footprint is predicted for trial shifts (along the scan in samples, along the track in scans)
and compared with the measured 11.5 um temperature. The best correlation gives the offset of the positions.
Two position sets are tested: 'file' (positions as given, with their uneven angle pattern) and 'true' (true mirror angles from the timing model)."""
import os, sys, json
import numpy as np
from scipy.ndimage import uniform_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, unit, RE, DTH, zenith
from geo import Geo, Shore
NS, NK, FS = 48, 40, 4                      # window size (scans, samples), fine steps per scan / per sample
DK, DI = np.arange(-5, 5.01, 0.25), np.arange(-3, 3.01, 0.25)


def fine_field(G, val, i0, i1, k0, k1, mode, h=0.0, pad=7, ps=5):
    """predicted land share on a fine (scan, angle) grid, smoothed by the footprint"""
    ti = np.arange(i0 - ps, i1 + ps, 1 / FS); al = np.arange(k0 - pad, k1 + pad, 1 / FS)
    la, lo = G.pos(np.clip(ti, 0, 4859)[:, None], al[None, :], h=h, mode=mode)
    F = val(la, lo); F = np.where(np.isfinite(F), F, 0.0)
    kc = (k0 + k1) / 2; eta = abs(kc - 184) * DTH; zen = float(zenith(eta)); d = RE * np.sin(np.radians(zen - eta)) / np.sin(np.radians(max(eta, 0.3)))
    wt = 0.40 * np.pi / 180 * d / 8.0                                  # footprint along track, in scans (8.0 km per scan)
    F = uniform_filter(uniform_filter(F, (max(1, int(round(wt * FS))), 1)), (1, 5)); F = uniform_filter(F, (1, 4))
    return F, ti[0], al[0]


def match(T, A, F, ti0, al0, i0, k0, use=None, DK=DK, DI=DI):
    """correlation surface over (DI, DK). T, A = window arrays (temperature, angle)."""
    ii, kk = np.mgrid[0:T.shape[0], 0:T.shape[1]]; ok = np.isfinite(T) if use is None else (np.isfinite(T) & use)
    X = np.stack([np.ones(ok.sum()), ii[ok] - T.shape[0] / 2, kk[ok] - T.shape[1] / 2], 1).astype(float); Q, _ = np.linalg.qr(X)
    y = T[ok] - Q @ (Q.T @ T[ok]); yn = np.linalg.norm(y); S = np.zeros((len(DI), len(DK)))
    base_i = (ii[ok] + i0 - ti0) * FS; base_k = (A[ok] - al0) * FS
    for a, di in enumerate(DI):
        P = map_coordinates(F, [np.concatenate([base_i + di * FS] * len(DK)), np.concatenate([base_k + dk * FS for dk in DK])], order=1, mode='nearest').reshape(len(DK), -1).T
        P = P - Q @ (Q.T @ P); n = np.linalg.norm(P, axis=0); S[a] = np.where(n > 0.05 * np.sqrt(len(y)), (y @ P) / np.maximum(n * yn, 1e-9), 0)
    return S


def peak(S, DK=DK, DI=DI):
    """sub-step position of the largest |correlation|; also its 1-sigma from the curvature (240 independent samples assumed)"""
    a, b = np.unravel_index(np.argmax(np.abs(S)), S.shape); r = S[a, b]
    if a in (0, S.shape[0] - 1) or b in (0, S.shape[1] - 1): return np.nan, np.nan, r, np.nan, np.nan
    s = np.sign(r); f = s * S; cb = f[a, b - 1] - 2 * f[a, b] + f[a, b + 1]; ca = f[a - 1, b] - 2 * f[a, b] + f[a + 1, b]
    dk = DK[b] + (DK[1] - DK[0]) * 0.5 * (f[a, b - 1] - f[a, b + 1]) / cb; di = DI[a] + (DI[1] - DI[0]) * 0.5 * (f[a - 1, b] - f[a + 1, b]) / ca
    n = 240.0; sg = lambda c, h: np.sqrt((1 - r * r) / max(abs(r) * abs(c) / h ** 2, 1e-9) / n)
    return dk, di, r, sg(cb, DK[1] - DK[0]), sg(ca, DI[1] - DI[0])


def main():
    o = scene(); G = Geo(); sh = Shore('h'); T = o['T11']; res = []
    for i0 in range(0, 4860 - NS, 24):
        if i0 < 4231 < i0 + NS: continue
        for k0 in range(16, 352 - NK + 1, 20):
            L = o['land'][i0:i0 + NS, k0:k0 + NK]
            if not 0.08 < L.mean() < 0.92: continue
            lat, lon = o['lat'][i0:i0 + NS, k0:k0 + NK], o['lon'][i0:i0 + NS, k0:k0 + NK]
            if not np.isfinite(lat).all(): continue
            c = np.median(lon); lr = ((lon - c + 180) % 360 - 180); la0, la1 = lat.min() - 1.2, lat.max() + 1.2; cs = max(np.cos(np.radians(max(abs(la0), abs(la1)))), 0.02)
            if abs(np.median(lat)) > 82 or np.ptp(lr) > 60: continue
            lo0, lo1 = c + lr.min() - 1.5 / cs, c + lr.max() + 1.5 / cs
            M = sh.grid(lo0, lo1, la0, la1, 0.01, lonstep=0.01 / cs)
            w = slice(i0, i0 + NS), slice(k0, k0 + NK); r = dict(i0=i0, k0=k0, lat=float(np.median(lat)), lon=float(np.median(lon) % 360))
            for mode, A in (('file', G.A_file), ('true', G.A_true)):
                F, a0, b0 = fine_field(G, M, i0, i0 + NS, k0, k0 + NK, 'file'); S = match(T[w], A[w], F, a0, b0, i0, k0); p = peak(S); r[mode] = [float(z) for z in p]
            res.append(r)
    json.dump(res, open(os.path.join(HERE, 'coast_windows.json'), 'w'))
    print('windows tested', len(res))


if __name__ == '__main__':
    main()
