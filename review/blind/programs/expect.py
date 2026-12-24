"""What the 11.5 um channel should read without cloud: terrain height, slope towards the sun (day), land/water, position and view angle, along the corrected lines of sight,
averaged over each sample's footprint and fitted to the warm side of the data within 500 km."""
import os, sys, json
import numpy as np
from scipy.ndimage import map_coordinates, uniform_filter
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, zenith, RE, DTH
from geo import Geo, Shore
from dem import Dem
import terrain as TR, orbit as O


def expected(o, G, i, k, rpy, lat0, lon0, half=70, radius=500., res='h', simple=False):
    """simple=True (scenes that are mostly cloud): no curved position terms and a stronger pull to the warm side"""
    A = G.A_true; i0, i1 = max(0, i - half), min(4860, i + half + 1); i0 = 4231 if i0 < 4231 < i else i0; S = np.arange(i0, i1); la, lo = G.pos(S[:, None].astype(float), A[S], h=0., mode='file', **rpy); e, n = O.enu_km(la, lo, lat0, lon0); r = np.hypot(e, n); cols = np.where((r < radius + 60).any(0))[0]; k0, k1 = max(6, cols.min()), min(362, cols.max() + 1)
    l0 = (lon0 + 180) % 360 - 180; box = (l0 - 13, l0 + 13, lat0 - 9, lat0 + 9); dem = Dem(7, *box); M = Shore(res).grid(*box, .01); ti = np.arange(i0 - 5, i1 + 5, 1 / TR.FS); al = np.arange(k0 - 7, k1 + 7, 1 / TR.FS)
    hm = max(.4, min(8.5, float(np.nanmax(dem.a)) / 1000 + .05)); lat, lon, z = TR.trace(G, dem, np.clip(ti, 0, 4859)[:, None], al[None], 'file', hm, **rpy); s = TR.sun_vector(o['t_ms'][i]); dl = .02; cs = np.cos(np.radians(lat)); zx = (dem(lat, lon + dl / cs) - dem(lat, lon - dl / cs)) / 1000 / (2 * dl * 111.2); zy = (dem(lat + dl, lon) - dem(lat - dl, lon)) / 1000 / (2 * dl * 111.2)
    a, b = np.radians(lat), np.radians(lon); up = np.stack([np.cos(a) * np.cos(b), np.cos(a) * np.sin(b), np.sin(a)], -1); ea = np.stack([-np.sin(b), np.cos(b), 0 * b], -1); no = np.cross(up, ea); day = np.nanmedian(up @ s) > .1; sl = np.nan_to_num((-zx * (ea @ s) - zy * (no @ s)) / np.sqrt(1 + zx ** 2 + zy ** 2)) * day
    D = RE * np.sin(np.radians(zenith(abs(k - 184) * DTH) - abs(k - 184) * DTH)) / np.sin(np.radians(max(abs(k - 184) * DTH, .3))); wt = max(1, int(round(np.radians(.4) * D / 8 * TR.FS))); sm = lambda f: uniform_filter(uniform_filter(uniform_filter(np.nan_to_num(f), (wt, 1)), (1, 5)), (1, 4)); F = [sm(f) for f in (z, sl, np.nan_to_num(M(lat, lon)))]
    ii, kk = np.mgrid[i0:i1, k0:k1]; al_ = A[i0:i1, k0:k1]; P = [map_coordinates(f, [(ii - ti[0]) * TR.FS, (al_ - al[0]) * TR.FS], order=1, mode='nearest') for f in F]; T = o['T11'][i0:i1, k0:k1].astype(float); rr = r[:, k0:k1]; E, N = e[:, k0:k1] / 500, n[:, k0:k1] / 500; X = np.stack([np.ones(T.shape), np.nan_to_num(E), np.nan_to_num(N), np.nan_to_num(E * E), np.nan_to_num(N * N), np.nan_to_num(E * N), *P], -1)
    g = np.isfinite(T) & (rr < radius); y, XX = T[g], X[g]; w = np.ones(len(y)); keep = np.ones(X.shape[-1], bool); keep[[j for j in range(6, 9) if np.std(XX[:, j]) < 1e-3]] = False; tau = .75
    if simple: keep[[1, 3, 4, 5]] = False; tau = .90
    for _ in range(60):
        c = np.zeros(X.shape[-1]); c[keep] = np.linalg.lstsq(XX[:, keep] * w[:, None], y * w, rcond=None)[0]; q = y - XX @ c; w = np.sqrt(np.where(q < 0, 1 - tau, tau) / np.maximum(np.abs(q), .5))
    pred = X @ c; dif = T - pred; warm = dif[g & (dif > -8)]; return dict(i0=i0, k0=k0, i1=i1, k1=k1, T=T, pred=pred, dif=dif, r=rr, e=e[:, k0:k1], n=n[:, k0:k1], lat=la[:, k0:k1], lon=lo[:, k0:k1], z=P[0] * 1000, coef=dict(per_km=float(c[6]), slope=float(c[7]), land=float(c[8])), scatter=float(1.4826 * np.median(np.abs(warm - np.median(warm)))), day=bool(day), dem=dem, mask=M)
