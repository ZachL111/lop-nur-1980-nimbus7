"""Small grids of the scene around Lop Nur for the passes of 12 to 20 October 1980, for figure 2.

    python code/views.py        needs the THIR orbit files -> data/derived/site_views.npz
"""
import pathlib
import sys

import numpy as np
from scipy.spatial import cKDTree

import scene
import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT, DER = ROOT / "data" / "external" / "thir", ROOT / "data" / "derived"
LAT, LON = np.arange(38.3, 42.71, 0.05), np.arange(86.8, 94.21, 0.06)
SITE = (40.6, 90.5)


def main(ext=EXT, der=DER, first=12, last=20):
    terrain = scene.Terrain()
    out = []
    for path in sorted(ext.glob("*.TAP")):
        o = thir.read(path)
        if not (o.start.year == 1980 and o.start.month == 10 and first <= o.start.day <= last):
            continue
        rows = scene.daytime(o)
        if len(rows) < 100:
            continue
        reg = scene.register(o, rows, terrain) or dict(offset=0.0, north_km=0.0, at_limit=True, r2=0.0)
        if reg["at_limit"] or reg["r2"] < 0.2:
            reg = dict(offset=1.0, north_km=0.0)
        la, lo, vz, _, _ = scene.positions(o, rows, offset=reg["offset"], north_km=reg["north_km"])
        ok = np.isfinite(la) & (vz < 76) & np.isfinite(o.t115[rows])
        k = np.cos(np.radians(SITE[0]))
        d, i = cKDTree(np.c_[la[ok], lo[ok] * k]).query(np.c_[np.repeat(LAT, len(LON)), np.tile(LON, len(LAT)) * k], distance_upper_bound=0.3)
        t = np.where(np.isfinite(d), o.t115[rows][ok][np.where(np.isfinite(d), i, 0)], 0).reshape(len(LAT), len(LON))
        near = thir.distance_bearing(*SITE, la, lo)[0]
        near = np.where(ok, near, 9e9)
        r, c = np.unravel_index(near.argmin(), near.shape)
        if (t > 0).mean() < 0.9 or near[r, c] > 60:
            continue
        when = o.when(rows[r])
        out.append((o.orbit, f"{when:%d %B, %H:%M}".lstrip("0"), np.round(t * 10).astype(np.uint16)))
    out.sort(key=lambda q: q[0])
    np.savez_compressed(der / "site_views.npz", lat=LAT, lon=LON, orbit=[q[0] for q in out], label=[q[1] for q in out], t=np.stack([q[2] for q in out]))
    print(len(out), "passes:", [q[1] for q in out])


if __name__ == "__main__":
    main()
