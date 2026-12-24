"""The patch finder used for every pass, including the one with the candidate cloud.

A pass is put on a 10 km equal-area grid (nearest sample), corrected for elevation, and compared with its own
clear surroundings. A PATCH is a connected group of cells at least 15 K colder than the surroundings, with a
coldest cell at least 30 K colder, an area of 500 to 30,000 km2, and a clear ring 20 to 60 km outside it.
"""
import numpy as np
from scipy.ndimage import binary_dilation, label
from scipy.spatial import cKDTree

import scene
import thir

CELL = 10.0                       # km
LAT_C, LON_C = 41.0, 93.0         # centre of the Lambert azimuthal equal-area grid
X = np.arange(-1700, 1701, CELL)
Y = np.arange(-850, 851, CELL)
MAX_VZA = 75.0                    # degrees from vertical
LAPSE = 6.5e-3                    # K per metre, removes most of the coldness of high ground
BG_RADIUS, BG_PCT = 150.0, 80     # km, percentile that stands for clear surroundings
EDGE, PEAK = 15.0, 30.0           # K below surroundings
AREA = (500.0, 30000.0)           # km2
RING_IN, RING_OUT = 2, 6          # cells
RING_CLEAR = 10.0                # K, a ring cell is clear if it is less than this below the surroundings
STRICT, LOOSE = 0.95, 0.80       # share of the ring that must be clear
MIN_LINES = 3                    # scan lines a patch must span, so that single bad lines do not count


def grid_latlon():
    x, y = np.meshgrid(X, Y)
    r = np.hypot(x, y)
    c = 2 * np.arcsin(r / (2 * thir.R_EARTH))
    p0, l0 = np.radians(LAT_C), np.radians(LON_C)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = np.arcsin(np.cos(c) * np.sin(p0) + np.where(r > 0, y * np.sin(c) * np.cos(p0) / r, 0))
        l = l0 + np.arctan2(x * np.sin(c), r * np.cos(p0) * np.cos(c) - y * np.sin(p0) * np.sin(c))
    return np.degrees(p), np.degrees(l)


GLAT, GLON = grid_latlon()


def to_xy(lat, lon):
    p, l, p0, l0 = np.radians(lat), np.radians(lon), np.radians(LAT_C), np.radians(LON_C)
    k = np.sqrt(2 / (1 + np.sin(p0) * np.sin(p) + np.cos(p0) * np.cos(p) * np.cos(l - l0)))
    return (thir.R_EARTH * k * np.cos(p) * np.sin(l - l0),
            thir.R_EARTH * k * (np.cos(p0) * np.sin(p) - np.sin(p0) * np.cos(p) * np.cos(l - l0)))


def to_grid(o, offset=0.0, north_km=0.0, terrain=None):
    """Put one pass on the grid. offset (samples) and north_km come from scene.register()."""
    rows = scene.daytime(o)
    t = o.t115[rows]
    la, lo, vz, az, _ = scene.positions(o, rows, offset=offset, north_km=north_km)
    ok = np.isfinite(la) & np.isfinite(t) & (vz <= MAX_VZA) & (t > 150)
    x, y = to_xy(la[ok], lo[ok])
    r, c = np.where(ok)
    d, i = cKDTree(np.c_[x, y]).query(np.c_[np.tile(X, len(Y)), np.repeat(Y, len(X))], distance_upper_bound=26.0)
    hit = np.isfinite(d).reshape(len(Y), len(X))
    i = np.where(np.isfinite(d), i, 0).reshape(len(Y), len(X))
    pick = lambda a: np.where(hit, a[ok][i], np.nan).astype(np.float32)
    g = {"t": pick(t), "vza": pick(vz), "az": pick(az),
         "scan": np.where(hit, rows[r][i], -1).astype(int), "sample": np.where(hit, c[i], -1).astype(int),
         "sec": np.where(hit, o.seconds[rows][r][i], np.nan)}
    terrain = terrain or scene.Terrain()
    ground = (GLAT, GLON) if scene.FIRST else terrain.seen(GLAT, GLON, g["vza"], np.nan_to_num(g["az"]))
    g["z"] = terrain.at(terrain.z, *ground).astype(np.float32)         # height of the ground that the slanted view really meets
    g["tz"] = (g["t"] + LAPSE * np.nan_to_num(g["z"])).astype(np.float32)
    return g


_R = int(BG_RADIUS // CELL)
_OFF = np.array([(j, i) for j in range(-_R, _R + 1) for i in range(-_R, _R + 1) if (i * i + j * j) * CELL ** 2 <= BG_RADIUS ** 2])
_OFF = _OFF[(_OFF.sum(1) % 2) == 0]                      # a checkerboard half of the disc is enough


def surroundings(tz):
    """80th percentile of the elevation-corrected temperature within 150 km (needs half the disc observed)."""
    p = np.pad(tz, _R, constant_values=np.nan)
    out = np.full(tz.shape, np.nan, np.float32)
    for j in range(tz.shape[0]):
        w = np.stack([p[j + _R + dy, _R + dx:_R + dx + tz.shape[1]] for dy, dx in _OFF])
        n = np.isfinite(w).sum(0)
        s = np.sort(w, axis=0)                           # nan goes last
        k = np.clip(np.round((n - 1) * BG_PCT / 100).astype(int), 0, None)
        v = s[k, np.arange(tz.shape[1])]
        out[j] = np.where(n >= 0.5 * len(_OFF), v, np.nan)
    return out


def find(g, reference=None):
    """List the patches. reference: usual clear temperature of each cell in that month (same grid), if known;
    a patch must then also be at least PEAK colder than its own usual clear temperature."""
    bg = surroundings(g["tz"])
    con = bg - g["tz"]
    lab, n = label(np.nan_to_num(con, nan=-99) >= EDGE, structure=np.ones((3, 3)))
    out = []
    for k in range(1, n + 1):
        m = lab == k
        area = m.sum() * CELL ** 2
        if not AREA[0] <= area <= AREA[1]:
            continue
        j, i = np.unravel_index(np.nanargmax(np.where(m, con, np.nan)), m.shape)
        if con[j, i] < PEAK:
            continue
        if reference is not None and not reference[j, i] - g["t"][j, i] >= PEAK:
            continue
        if len(np.unique(g["scan"][m])) < MIN_LINES:
            continue
        ring = binary_dilation(m, np.ones((3, 3)), RING_OUT) & ~binary_dilation(m, np.ones((3, 3)), RING_IN)
        share = float((con[ring] < RING_CLEAR).mean()) if ring.any() else 0.0
        w = con[m] / con[m].sum()
        cx, cy = (np.tile(X, (len(Y), 1))[m] * w).sum(), (np.repeat(Y, len(X)).reshape(m.shape)[m] * w).sum()
        q = np.hypot(np.tile(X, (len(Y), 1)) - cx, np.repeat(Y, len(X)).reshape(m.shape) - cy).argmin()
        q = np.unravel_index(q, m.shape)
        out.append(dict(isolated=share >= STRICT, isolated_loose=share >= LOOSE, ring_clear=round(share, 3), area_km2=float(area),
                        depth_k=float(con[j, i]), t_min=float(g["t"][j, i]), t_around=float(bg[j, i] - LAPSE * g["z"][j, i]),
                        lat=float(GLAT[q]), lon=float(GLON[q]), x=float(cx), y=float(cy), vza=float(g["vza"][j, i]),
                        scan=int(g["scan"][j, i]), sample=int(g["sample"][j, i]), sec=float(g["sec"][j, i])))
    return sorted(out, key=lambda a: -a["depth_k"]), con, bg
