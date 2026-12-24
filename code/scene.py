"""Geometry of one THIR daytime pass: timing of the samples, positions, view angles, registration to terrain.

The first version of this file knew only a line shift measured at the edge of the Earth's disc, and matched the image
to terrain height as if seen from straight above. The blind re-analysis found three effects that it missed: the clock
that restarts inside every line, the slanted view of high ground, and the warmth of sunlit slopes. They move the cloud
by 23 km. The second version had them, but it took all 92 positions of a line as true. A hostile review found that the file
computes only some of them and draws straight lines between the others (COMPUTED below). Near the edge of the view such a line
is off by up to one sample, and that spoiled the fit to the terrain. The computed ones, in turn, already hold a part of the
timing that the second version put in once more. The third version measures the scan angle of every computed position and looks
each sample up by its own angle. With LOPNUR_FIRST=1 or LOPNUR_SECOND=1 the programs use an old version and write to
results/first/ or results/second/, so that all three can be compared.
"""
import json
import os
import pathlib

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter

import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
SAT_HEIGHT = 955.0            # km
NADIR = 184                   # 11.5 um sample at anchor 46
FRAME = 34                    # places of one telemetry frame (40 ms); the last one holds a copy, so there are 33 real samples
RISE = 0.64                   # places by which the last sample of a frame runs ahead: 1.2 ms per sample against 40/34 ms per place
TURN = 1062.5                 # places in one turn of the mirror (1.25 s)
COMPUTED = np.array([2, 3, 4, 5, 6, *range(7, 84, 4), 84, 85, 86, 87, 88, 89, 90])     # the stored positions that are not drawn as a straight line
FIRST = os.environ.get("LOPNUR_FIRST") == "1"
SECOND = os.environ.get("LOPNUR_SECOND") == "1"
RESULTS = ROOT / "results" / ("first" if FIRST else "second" if SECOND else "")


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


def copies(count):
    """Place (0 to 33) of the copied sample in each line: every 34th count equals the one before it."""
    same, i = count[:, 1:] == count[:, :-1], np.arange(1, count.shape[1])
    return np.stack([same[:, i[(i % FRAME) == p] - 1].mean(1) for p in range(FRAME)], 1).argmax(1)


def places(o, rows):
    """Where each sample really lies on the even scale of the file (samples), apart from a constant.
    Inside a frame the samples run ahead a little more each time. A line can only begin at every second place, while the
    mirror turns evenly, so each line slips by a multiple of half a place. Both follow from the place of the copies."""
    i, q = np.arange(368)[None], copies(o.count115[rows]).astype(float)
    m = (i - q[:, None]) % FRAME
    ahead = np.where(m == 0, RISE - 1, RISE * (m - 1) / (FRAME - 2))
    turns = np.round((o.seconds[rows] - o.seconds[rows[0]]) / 1.25)
    phase = (q + TURN * turns) % FRAME                       # stays the same if the mirror turns evenly
    mean = np.angle(np.exp(2j * np.pi * phase / FRAME).mean()) * FRAME / (2 * np.pi)
    slip = (phase - mean + FRAME / 2) % FRAME - FRAME / 2
    return i + ahead - RISE / 2 - slip[:, None]


def angles(ground_range, height=SAT_HEIGHT):
    """Scan angle and view zenith angle (degrees) for a ground range in km from the sub-satellite point."""
    c = np.asarray(ground_range) / thir.R_EARTH
    s = np.arctan2(thir.R_EARTH * np.sin(c), thir.R_EARTH + height - thir.R_EARTH * np.cos(c))
    return np.degrees(s), np.degrees(s + c)


def ground(s, height=SAT_HEIGHT):
    """Ground range (degrees of arc) for a scan angle in degrees."""
    return np.degrees(np.arcsin(np.clip((thir.R_EARTH + height) / thir.R_EARTH * np.sin(np.radians(s)), -1, 1))) - s


def file_places(o, rows):
    """The scan angle of each computed position of the file, as a place on the even scale of the samples.
    It is measured from a smooth track of the satellite. The height is the one that makes the steps of the scan equal on both
    sides, because the mirror turns evenly. Returns the places (line, position) and the height in km."""
    lat, lon, sec = o.lat[rows], o.lon[rows], o.seconds[rows]
    v, x = thir.unit(lat[:, 46], lon[:, 46]), 2 * (sec - sec[0]) / max(sec[-1] - sec[0], 1.0) - 1
    ok = np.isfinite(v).all(1)
    track = np.stack([np.polynomial.chebyshev.chebval(x, np.polynomial.chebyshev.chebfit(x[ok], v[ok, k], 9)) for k in range(3)], 1)
    tla, tlo = thir.latlon(track)
    c = thir.distance_bearing(tla[:, None], tlo[:, None], lat[:, COMPUTED], lon[:, COMPUTED])[0] / thir.R_EARTH
    side = np.where(COMPUTED < 46, -1.0, 1.0)
    clock = places(o, rows)[:, 4 * COMPUTED]

    def at(height):
        return NADIR + angles(c * thir.R_EARTH, height)[0] * side * TURN / 360

    def slope(height):
        return np.polyfit(COMPUTED - 46.0, np.nanmedian(at(height) - clock, 0), 1)[0]

    a, b = slope(940.0), slope(970.0)
    height = 940.0 + 30.0 * a / (a - b)
    return at(height), float(height)


def positions(o, rows, jitter=True, offset=0.0, north_km=0.0):
    """Latitude, longitude, view zenith, bearing to the sub-satellite point for each 11.5 um sample.
    Between two computed positions of the file a sample lies on the great circle, where its scan angle puts it.
    offset (samples) and north_km are the registration found by register()."""
    if FIRST or SECOND or not jitter:
        return old_positions(o, rows, jitter, offset, north_km)
    lat, lon = o.lat[rows], o.lon[rows]
    f, height = file_places(o, rows)
    x = places(o, rows) - offset
    j = np.clip(np.searchsorted(4 * COMPUTED, x, side="right") - 1, 0, len(COMPUTED) - 2)
    r = np.arange(len(rows))[:, None]
    j = np.where((x < f[r, j]) & (j > 0), j - 1, j)
    j = np.where((x >= f[r, j + 1]) & (j < len(COMPUTED) - 2), j + 1, j)
    s0, s1, s = ((q - NADIR) * 360 / TURN for q in (f[r, j], f[r, j + 1], x))
    g0, g1 = ground(s0, height), ground(s1, height)
    w = (ground(s, height) - g0) / (g1 - g0)
    v = thir.unit(lat, lon)
    la, lo = thir.latlon(v[r, COMPUTED[j]] * (1 - w)[..., None] + v[r, COMPUTED[j + 1]] * w[..., None])
    off = (np.abs(x - NADIR) > 176) | ~np.isfinite(la)
    return finish(lat, lon, la, lo, off, north_km, height)


def finish(lat, lon, la, lo, off, north_km, height=SAT_HEIGHT):
    la, lo = np.where(off, np.nan, la) + north_km / 111.2, np.where(off, np.nan, lo)
    d, _ = thir.distance_bearing(lat[:, 46, None], lon[:, 46, None], la, lo)
    _, az = thir.distance_bearing(la, lo, lat[:, 46, None], lon[:, 46, None])
    return la, lo, angles(d, height)[1], az, d


def old_positions(o, rows, jitter=True, offset=0.0, north_km=0.0):
    """The first and the second version, and the positions as the file gives them (jitter=False): sample 4k sits at anchor k."""
    lat, lon = o.lat[rows], o.lon[rows]
    n = len(rows)
    i = np.arange(368)
    if not jitter:
        x = np.zeros((n, 1)) + i - offset
    elif FIRST:
        ja, jb, _, _ = line_shift(o.t115[rows])
        x = i - (ja[:, None] + (jb - ja)[:, None] * np.clip((i - 6) / 358.0, 0, 1)) - offset
    else:
        x = places(o, rows) - offset                                 # nominal sample actually seen
    v = thir.unit(lat, lon)                                          # (n, 92, 3)
    rng = thir.distance_bearing(lat[:, 46, None], lon[:, 46, None], lat, lon)[0]
    sgn = np.where(np.arange(92) < 46, -1.0, 1.0)
    ang = angles(rng)[0] * sgn                                       # signed scan angle at anchors
    k = np.clip(np.floor(x / 4).astype(int), 2, 89)
    r = np.arange(n)[:, None]
    a0, a1 = ang[r, k], ang[r, k + 1]
    want = a0 + (a1 - a0) * (x / 4 - k)                              # equal steps in scan angle
    g0, g1, gw = ground(a0), ground(a1), ground(want)
    w = np.where(np.abs(g1 - g0) > 1e-9, (gw - g0) / (g1 - g0), x / 4 - k)
    p = v[r, k] * (1 - w)[..., None] + v[r, k + 1] * w[..., None]
    la, lo = thir.latlon(p)
    off = (np.abs(x - NADIR) > 176) | ~np.isfinite(la)
    return finish(lat, lon, la, lo, off, north_km)


class Terrain:
    """Elevation and lake cover, smoothed to about the size of an off-nadir THIR footprint."""

    def __init__(self, path=None, sig_ns=6.0, sig_ew=14.0):
        z = np.load(path or ROOT / "data" / "derived" / "terrain.npz")
        self.lat, self.lon = z["lat"], z["lon"]
        ky, kx = 111.2 * (self.lat[1] - self.lat[0]), 111.2 * np.cos(np.radians(41)) * (self.lon[1] - self.lon[0])
        s = self.sig = (sig_ns / ky, sig_ew / kx)
        self.raw = z["z"].astype(np.float32)
        self.z = gaussian_filter(self.raw, s)
        self.lake = gaussian_filter(z["lake"].astype(np.float32), s)

    def at(self, grid, la, lo):
        y, x = (la - self.lat[0]) / (self.lat[1] - self.lat[0]), (lo - self.lon[0]) / (self.lon[1] - self.lon[0])
        return map_coordinates(grid, [np.nan_to_num(y, nan=-9), np.nan_to_num(x, nan=-9)], order=1, cval=np.nan)

    def seen(self, la, lo, vz, az, rounds=6):
        """The point where a slanted line of sight meets the ground: high ground is met earlier, on the satellite's side."""
        t = np.tan(np.radians(np.clip(np.nan_to_num(vz), 0, 78)))
        z = np.nan_to_num(self.at(self.z, la, lo))
        for _ in range(rounds):
            z = 0.5 * z + 0.5 * np.nan_to_num(self.at(self.z, *thir.destination(la, lo, az, z / 1000 * t)))
        return thir.destination(la, lo, az, z / 1000 * t)

    def sunlight(self, when):
        """Extra sunlight on the slopes compared with flat ground, smoothed like the terrain."""
        g = 2 * np.pi * (when.timetuple().tm_yday - 1 + when.hour / 24) / 365.2422
        dec = 0.006918 - 0.399912 * np.cos(g) + 0.070257 * np.sin(g) - 0.006758 * np.cos(2 * g) + 0.000907 * np.sin(2 * g)
        late = 229.18 * (0.000075 + 0.001868 * np.cos(g) - 0.032077 * np.sin(g) - 0.014615 * np.cos(2 * g) - 0.040849 * np.sin(2 * g))
        p, hour = np.radians(self.lat)[:, None], np.radians((when.hour * 60 + when.minute + when.second / 60 + late) / 4 - 180 + self.lon[None])
        up = np.sin(p) * np.sin(dec) + np.cos(p) * np.cos(dec) * np.cos(hour)
        north = np.cos(p) * np.sin(dec) - np.sin(p) * np.cos(dec) * np.cos(hour)
        east = -np.cos(dec) * np.sin(hour)
        ky, kx = 111.2 * (self.lat[1] - self.lat[0]), 111.2 * (self.lon[1] - self.lon[0])
        zy, zx = np.gradient(self.raw / 1000.0, axis=0) / ky, np.gradient(self.raw / 1000.0, axis=1) / (kx * np.cos(p))
        f = (up - zx * east - zy * north) / np.sqrt(1 + zx ** 2 + zy ** 2) - up
        return gaussian_filter(f.astype(np.float32), self.sig)


def register(o, rows, terrain, centre=None, radius=650.0, hole=150.0, boot=0, seed=1, views=(0.0, 90.0), sunlit=True):
    """Find the constant offset along the scan (samples) and along the track (km) that best lines the pass up with
    elevation, lakes and sunlit slopes. With a centre, only samples between hole and radius km of it are used; without, all land
    between 34 and 48 N, 76 and 112 E. views limits the view zenith angle. Errors come from resampling blocks of the image."""
    t = o.t115[rows]
    la, lo, vz, _, _ = positions(o, rows)
    use = np.isfinite(t) & np.isfinite(la) & (vz < 75.5) & (t > 200) & (vz >= views[0]) & (vz <= views[1])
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
    if FIRST:
        es, ns, maps = np.arange(-1.0, 2.01, 0.25), np.arange(-20, 21, 5.0), (terrain.z, terrain.lake)
    else:
        es, ns, maps = np.arange(-1.5, 2.51, 0.25), np.arange(-15, 31, 5.0), (terrain.z, terrain.lake)
        if sunlit:
            maps += (1000 * terrain.sunlight(o.when(rows[len(rows) // 2])),)
    X = np.empty((len(ns), len(es), len(y), len(maps)), np.float32)
    for j, e in enumerate(es):
        a, b, v, z, _ = positions(o, rows, offset=e)
        for i, n in enumerate(ns):
            p, q = a[sl] + n / 111.2, b[sl]
            if not FIRST:
                p, q = terrain.seen(p, q, v[sl], z[sl])
            X[i, j] = np.stack([highpass(np.nan_to_num(terrain.at(g, p, q))) for g in maps], 1)
    block = (np.where(u)[0] // 15) * 100 + np.where(u)[1] // 6
    ids, inv = np.unique(block, return_inverse=True)
    parts = [np.where(inv == b)[0] for b in range(len(ids))]
    xx = np.stack([np.einsum("ijkp,ijkq->ijpq", X[:, :, p], X[:, :, p]) for p in parts])
    xy = np.stack([np.einsum("ijkp,k->ijp", X[:, :, p], y[p]) for p in parts])
    yy = np.array([(y[p] ** 2).sum() for p in parts])

    def peak(w):
        A, b = np.tensordot(w, xx, 1), np.tensordot(w, xy, 1)
        r2 = (np.linalg.solve(A + 1e-6 * np.eye(len(maps)), b[..., None])[..., 0] * b).sum(-1) / (w @ yy)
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
