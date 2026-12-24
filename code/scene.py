"""Geometry of one THIR daytime pass: line jitter, sample positions, view angles, registration to terrain."""
import json
import pathlib

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter

import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
SAT_HEIGHT = 955.0            # km
NADIR = 184                   # 11.5 um sample at anchor 46
STEP = None                   # degrees of scan angle per sample, measured in observe.py


def daytime(o, lat0=20.0, lat1=62.0):
    """Scan numbers of the northbound (daytime) half with the sub-satellite point between two latitudes."""
    la = o.lat[:, 46]
    up = np.gradient(np.where(np.isfinite(la), la, np.nan)) > 0
    return np.where(up & (la > lat0) & (la < lat1))[0]


def _edge(rows, level=200.0):
    """First crossing from cold space to Earth on each line, in fractional samples."""
    out = np.full(len(rows), np.nan)
    for i, r in enumerate(rows):
        j = np.where((r[:-1] < level) & (r[1:] >= level))[0]
        if len(j):
            j = j[0]
            out[i] = j + (level - r[j]) / (r[j + 1] - r[j])
    return out


def line_shift(t):
    """How far each line is displaced along the scan (samples), at the left and right edge of the Earth's disc,
    relative to a running median over 41 lines."""
    left, right = _edge(t[:, :60]), 367 - _edge(t[:, ::-1][:, :60])
    dev = []
    for e in (left, right):
        f = np.where(np.isfinite(e), e, np.nanmedian(e))
        d = f - median_filter(f, size=41, mode="nearest")
        d[~np.isfinite(e) | (np.abs(d) > 4)] = np.nan
        dev.append(d)
    a, b = dev
    a, b = np.where(np.isfinite(a), a, b), np.where(np.isfinite(b), b, a)
    return np.nan_to_num(a), np.nan_to_num(b), left, right


def angles(ground_range):
    """Scan angle and view zenith angle (degrees) for a ground range in km from the sub-satellite point."""
    c = np.asarray(ground_range) / thir.R_EARTH
    s = np.arctan2(thir.R_EARTH * np.sin(c), thir.R_EARTH + SAT_HEIGHT - thir.R_EARTH * np.cos(c))
    return np.degrees(s), np.degrees(s + c)


def positions(o, rows, jitter=True, offset=0.0, north_km=0.0):
    """Latitude, longitude, view zenith, bearing to the sub-satellite point for each 11.5 um sample.
    Sample 4k sits at anchor k; between anchors positions follow the great circle, spaced by scan angle.
    offset (samples) and north_km are the registration found by register()."""
    t = o.t115[rows]
    lat, lon = o.lat[rows], o.lon[rows]
    n = len(rows)
    ja, jb, _, _ = line_shift(t)
    i = np.arange(368)
    sh = ja[:, None] + (jb - ja)[:, None] * np.clip((i - 6) / 358.0, 0, 1) if jitter else np.zeros((n, 368))
    x = i - sh - offset                                              # nominal sample actually seen
    v = thir.unit(lat, lon)                                          # (n, 92, 3)
    rng = thir.distance_bearing(lat[:, 46, None], lon[:, 46, None], lat, lon)[0]
    sgn = np.where(np.arange(92) < 46, -1.0, 1.0)
    ang = angles(rng)[0] * sgn                                       # signed scan angle at anchors
    k = np.clip(np.floor(x / 4).astype(int), 2, 89)
    r = np.arange(n)[:, None]
    a0, a1 = ang[r, k], ang[r, k + 1]
    want = a0 + (a1 - a0) * (x / 4 - k)                              # equal steps in scan angle
    ground = lambda s: np.degrees(np.arcsin(np.clip((thir.R_EARTH + SAT_HEIGHT) / thir.R_EARTH * np.sin(np.radians(s)), -1, 1))) - s
    g0, g1, gw = ground(a0), ground(a1), ground(want)
    w = np.where(np.abs(g1 - g0) > 1e-9, (gw - g0) / (g1 - g0), x / 4 - k)
    p = v[r, k] * (1 - w)[..., None] + v[r, k + 1] * w[..., None]
    la, lo = thir.latlon(p)
    off = (np.abs(x - NADIR) > 176) | ~np.isfinite(la)
    la, lo = np.where(off, np.nan, la) + north_km / 111.2, np.where(off, np.nan, lo)
    d, _ = thir.distance_bearing(lat[:, 46, None], lon[:, 46, None], la, lo)
    _, az = thir.distance_bearing(la, lo, lat[:, 46, None], lon[:, 46, None])
    return la, lo, angles(d)[1], az, d


class Terrain:
    """Elevation and lake cover, smoothed to about the size of an off-nadir THIR footprint."""

    def __init__(self, path=None, sig_ns=6.0, sig_ew=14.0):
        z = np.load(path or ROOT / "data" / "derived" / "terrain.npz")
        self.lat, self.lon = z["lat"], z["lon"]
        ky, kx = 111.2 * (self.lat[1] - self.lat[0]), 111.2 * np.cos(np.radians(41)) * (self.lon[1] - self.lon[0])
        s = (sig_ns / ky, sig_ew / kx)
        self.raw = z["z"].astype(np.float32)
        self.z = gaussian_filter(self.raw, s)
        self.lake = gaussian_filter(z["lake"].astype(np.float32), s)

    def at(self, grid, la, lo):
        y, x = (la - self.lat[0]) / (self.lat[1] - self.lat[0]), (lo - self.lon[0]) / (self.lon[1] - self.lon[0])
        return map_coordinates(grid, [np.nan_to_num(y, nan=-9), np.nan_to_num(x, nan=-9)], order=1, cval=np.nan)


def register(o, rows, terrain, centre=None, radius=650.0, hole=150.0, boot=0, seed=1):
    """Find the constant offset along the scan (samples) and along the track (km) that best lines the pass up with
    elevation and lakes. With a centre, only samples between hole and radius km of it are used; without, all land
    between 34 and 48 N, 76 and 112 E. Errors come from resampling blocks of the image."""
    t = o.t115[rows]
    la, lo, vz, _, _ = positions(o, rows)
    use = np.isfinite(t) & np.isfinite(la) & (vz < 75.5) & (t > 200)
    if centre is not None:
        dc = thir.distance_bearing(centre[0], centre[1], la, lo)[0]
        use &= (dc < radius) & (dc > hole)
    else:
        use &= (la > 34) & (la < 48) & (lo > 76) & (lo < 112)
    if use.sum() < 1500:
        return None
    rr, cc = np.where(use.any(1))[0], np.where(use.any(0))[0]
    sl = (slice(rr[0], rr[-1] + 1), slice(cc[0], cc[-1] + 1))
    u, tb = use[sl], t[sl]
    warm = tb + 0.0065 * terrain.at(terrain.z, la[sl], lo[sl])
    u = u & (warm > np.nanmedian(warm[u]) - 14)                      # drop cloud

    def highpass(a):
        s = (12, 4)
        w = np.maximum(gaussian_filter(u.astype(float), s), 1e-3)
        return np.where(u, a - gaussian_filter(np.where(u, a, 0), s) / w, 0)[u]

    y = highpass(np.nan_to_num(tb))
    es, ns = np.arange(-1.0, 2.01, 0.25), np.arange(-20, 21, 5.0)
    X = np.empty((len(ns), len(es), len(y), 2), np.float32)
    for j, e in enumerate(es):
        a, b, _, _, _ = positions(o, rows, offset=e)
        for i, n in enumerate(ns):
            X[i, j] = np.stack([highpass(np.nan_to_num(terrain.at(g, a[sl] + n / 111.2, b[sl]))) for g in (terrain.z, terrain.lake)], 1)
    block = (np.where(u)[0] // 15) * 100 + np.where(u)[1] // 6
    ids, inv = np.unique(block, return_inverse=True)
    parts = [np.where(inv == b)[0] for b in range(len(ids))]
    xx = np.stack([np.einsum("ijkp,ijkq->ijpq", X[:, :, p], X[:, :, p]) for p in parts])
    xy = np.stack([np.einsum("ijkp,k->ijp", X[:, :, p], y[p]) for p in parts])
    yy = np.array([(y[p] ** 2).sum() for p in parts])

    def peak(w):
        A, b = np.tensordot(w, xx, 1), np.tensordot(w, xy, 1)
        r2 = (np.linalg.solve(A + 1e-6 * np.eye(2), b[..., None])[..., 0] * b).sum(-1) / (w @ yy)
        i, j = np.unravel_index(r2.argmax(), r2.shape)
        f = lambda v, k: 0.0 if k in (0, len(v) - 1) else 0.5 * (v[k - 1] - v[k + 1]) / (v[k - 1] - 2 * v[k] + v[k + 1])
        return es[j] + 0.25 * f(r2[i], j), ns[i] + 5 * f(r2[:, j], i), r2.max(), j in (0, len(es) - 1) or i in (0, len(ns) - 1)

    b = peak(np.ones(len(ids)))
    out = dict(offset=float(b[0]), north_km=float(b[1]), r2=float(b[2]), at_limit=bool(b[3]), samples=int(len(y)))
    if boot:
        rng = np.random.default_rng(seed)
        bs = np.array([peak(np.bincount(rng.integers(0, len(ids), len(ids)), minlength=len(ids)).astype(float))[:2] for _ in range(boot)])
        out.update(offset_sd=float(bs[:, 0].std()), north_sd=float(bs[:, 1].std()))
    return out
