"""Test 2: was a cloud already there before the test? NOAA-6 AVHRR, morning of 16 October 1980.

    python code/test2_before.py fetch     PATMOS-x files (NOAA NCEI, no account) -> data/derived/noaa6_19801016_*.npz
    python code/test2_before.py run       uses only those small files -> results/test2_before.json

Another date can be given as last argument, to try the program on images that do not matter.
"""
import datetime as dt
import json
import pathlib
import sys

import numpy as np
from scipy.ndimage import label

import patches
import scene
import test1_wind as t1
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
URL = "https://www.ncei.noaa.gov/data/avhrr-reflectance-cloud-properties-patmos-extended/access/1980/patmosx_v05r03_NOAA-06_{}_d{}_c20140329.nc"
BOX = (28.0, 54.0, 66.0, 126.0)
HIDDEN = 15.0                          # K
SIMILAR_K, SIMILAR_T, WEAK_K = 45.0, 245.0, 30.0
SIZE = (0.5, 2.0)                      # times the area of the candidate
CANDIDATE_KM2 = 5800.0                 # its area as written in the rule
LEAST = 500.0                          # km2 inside the area
SAME_PASS = 0.2                        # hours; the daily file joins several passes, a cell counts only for the pass that took it
LAST = 4.5 + 29.67 / 3600              # hours UTC, the time of the test


def small(day, node):
    return ROOT / "data" / ("derived" if day == "19801016" else "external") / f"noaa6_{day}_{node}.npz"


def fetch(day):
    import concurrent.futures as cf

    import netCDF4
    import requests
    ext = ROOT / "data" / "external" / "patmosx"
    ext.mkdir(parents=True, exist_ok=True)

    def get(node):
        url = URL.format(node, day)
        path = ext / url.split("/")[-1]
        if not path.exists():
            with requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=120) as r:
                r.raise_for_status()
                tmp = path.with_suffix(".part")
                with open(tmp, "wb") as f:
                    for part in r.iter_content(2 ** 20):
                        f.write(part)
                tmp.replace(path)
        return path

    with cf.ThreadPoolExecutor(2) as ex:
        files = dict(zip(("des", "asc"), ex.map(get, ("des", "asc"))))
    for node, path in files.items():
        with netCDF4.Dataset(path) as d:
            la, lo = np.array(d["latitude"][:]), np.array(d["longitude"][:])
            j, i = np.where((la >= BOX[0]) & (la <= BOX[1]))[0], np.where((lo >= BOX[2]) & (lo <= BOX[3]))[0]
            cut = lambda v: np.ma.filled(d[v][0, j[0]:j[-1] + 1, i[0]:i[-1] + 1].astype(float), np.nan)
            t, clear, vza, hour = (cut(v) for v in ("temp_11_0um_nom", "temp_11_0um_nom_clear_sky", "sensor_zenith_angle", "scan_line_time"))
            line = np.ma.filled(d["scan_line_number"][0, j[0]:j[-1] + 1, i[0]:i[-1] + 1], -1)
            cloudy = np.ma.filled(d["cloud_mask"][0, j[0]:j[-1] + 1, i[0]:i[-1] + 1], -1)
            source = str(getattr(d, "source", ""))
        hour[(hour < 0) | (hour > 24)] = np.nan
        n = lambda a, s: np.where(np.isfinite(a), np.round(np.nan_to_num(a) * s), 65535).astype(np.uint16)
        np.savez_compressed(small(day, node), lat=la[j], lon=lo[i], t=n(t, 100), clear=n(clear, 100), vza=n(vza, 100), hour=n(hour, 2500),
                            line=line.astype(np.int32), cloudy=cloudy.astype(np.int8), source=source)
        print(node, "orbits:", source[:200], "| seen", round(float(np.isfinite(t).mean()), 2))


def read(day, node):
    f = np.load(small(day, node))
    g = lambda k, s: np.where(f[k] == 65535, np.nan, f[k] / s)
    return dict(lat=f["lat"], lon=f["lon"], t=g("t", 100.0), clear=g("clear", 100.0), vza=g("vza", 100.0), hour=g("hour", 2500.0), line=f["line"], cloudy=f["cloudy"])


def nearest(axis, x):
    """Number of the nearest grid line, -1 or len(axis) outside. The file stores its coordinates rounded to 0.003 degrees,
    so the step must not be taken from the first two values."""
    return np.round(np.interp(x, axis, np.arange(len(axis)), left=-1, right=len(axis))).astype(int)


def bearing_to_track(s):
    """Direction from each cell to the satellite: along the scan, toward the side where the view angle falls."""
    lat, lon, v = s["lat"], s["lon"], s["vza"]
    slope = np.full(v.shape, np.nan)
    slope[:, 2:-2] = v[:, 4:] - v[:, :-4]                                     # change of the view angle toward the east
    from scipy.ndimage import median_filter
    slope = median_filter(np.nan_to_num(slope), size=(5, 9))
    # heading of the track from the line of equal scan time: the scan is where the time does not change
    h = s["hour"]
    dx = np.full(h.shape, np.nan)
    dy = np.full(h.shape, np.nan)
    dx[:, 5:-5] = (h[:, 10:] - h[:, :-10]) / (np.cos(np.radians(lat))[:, None])
    dy[5:-5] = h[10:] - h[:-10] if lat[1] > lat[0] else h[:-10] - h[10:]
    ok = np.isfinite(dx) & np.isfinite(dy) & (np.abs(dx) < 0.03) & (np.abs(dy) < 0.03)
    gx, gy = np.median(dx[ok]), np.median(dy[ok])                             # time gradient points along the track
    along = np.degrees(np.arctan2(gx, gy)) % 180
    east = (along + 90) % 360 if 0 < (along + 90) % 360 < 180 else (along + 270) % 360
    return np.where(slope > 0, (east + 180) % 360, east), float(east)


def to_grid(s):
    """The image on the 10 km grid of the patch finder (nearest sample)."""
    terrain = scene.Terrain()
    j, i = nearest(s["lat"], patches.GLAT), nearest(s["lon"], patches.GLON)
    ok = (j >= 0) & (j < len(s["lat"])) & (i >= 0) & (i < len(s["lon"]))
    pick = lambda a, bad=np.nan: np.where(ok, a[np.clip(j, 0, len(s["lat"]) - 1), np.clip(i, 0, len(s["lon"]) - 1)], bad)
    az, _ = bearing_to_track(s)
    g = {"t": pick(s["t"]), "clear": pick(s["clear"]), "vza": pick(s["vza"]), "az": pick(az), "sec": pick(s["hour"]) * 3600, "scan": pick(s["line"], -1).astype(int),
         "cloudy": pick(s["cloudy"], -1)}
    g["sample"] = np.zeros(g["t"].shape, int)
    g["z"] = terrain.at(terrain.z, patches.GLAT, patches.GLON)
    g["tz"] = (g["t"] + patches.LAPSE * np.nan_to_num(g["z"])).astype(np.float32)
    return g


def seen_from(g, la, lo, h):
    """Move true positions to where they appear in this image."""
    j, i = cell(la, lo)
    v, a = g["vza"][j, i], g["az"][j, i]
    ok = np.isfinite(v)
    return thir.destination(la, lo, np.where(ok, a, 0) + 180, np.where(ok, h * np.tan(np.radians(np.where(ok, v, 0))), 0))


def cell(la, lo):
    x, y = patches.to_xy(la, lo)
    return (np.clip(np.round((y - patches.Y[0]) / patches.CELL).astype(int), 0, len(patches.Y) - 1),
            np.clip(np.round((x - patches.X[0]) / patches.CELL).astype(int), 0, len(patches.X) - 1))


def groups(g, area, own):
    """Connected cold groups with at least 500 km2 in the seen part of the area: 15 K below the surroundings, coldest cell 30 K or more."""
    con = (g["around"] if "around" in g else patches.surroundings(g["tz"])) - g["tz"]
    lab, _ = label((np.nan_to_num(con, nan=-99) >= patches.EDGE) & own, structure=np.ones((3, 3)))
    out = []
    for k in np.unique(lab[area]):
        if k == 0:
            continue
        m = lab == k
        inside = float((m & area).sum() * patches.CELL ** 2)
        depth = float(np.nanmax(np.where(m, con, np.nan)))
        if depth < WEAK_K or inside < LEAST:
            continue
        w = np.where(m, con, 0)
        out.append(dict(area_km2=float(m.sum() * patches.CELL ** 2), inside_km2=inside, depth_k=depth, t_min=float(np.nanmin(np.where(m, g["t"], np.nan))),
                        lat=float((patches.GLAT * w).sum() / w.sum()), lon=float((patches.GLON * w).sum() / w.sum())))
    return sorted(out, key=lambda q: -q["depth_k"]), con


def pass_times(g, lat=(36, 46), lon=(80, 100)):
    """Times (hours) of the passes that took the image around Lop Nur. The daily file joins several."""
    box = (patches.GLAT > lat[0]) & (patches.GLAT < lat[1]) & (patches.GLON > lon[0]) & (patches.GLON < lon[1])
    h = np.sort(g["sec"][box & np.isfinite(g["sec"])]) / 3600
    return [float(np.median(q)) for q in np.split(h, np.where(np.diff(h) > SAME_PASS)[0] + 1) if len(q) > 50]


def one_pass(g, steps, hour, size):
    """The search area for the time of one pass, and what that pass itself shows in it."""
    when, la, lo, h = min(steps, key=lambda q: abs((q[0] - q[0].replace(hour=0, minute=0, second=0)).total_seconds() / 3600 - hour))
    la, lo = seen_from(g, la, lo, h)
    area = t1.area(la, lo)
    own = np.isfinite(g["t"]) & (np.abs(g["sec"] / 3600 - hour) < SAME_PASS)
    found, con = groups(g, area, own)
    hidden = own & ((con >= HIDDEN) | (g["clear"] - g["t"] >= HIDDEN))
    for q in found:
        fits = SIZE[0] * size <= q["area_km2"] <= SIZE[1] * size
        q["similar"] = bool(fits and (q["depth_k"] >= SIMILAR_K or q["t_min"] <= SIMILAR_T))
    j, i = cell(la, lo)
    c = thir.latlon(thir.unit(la, lo).mean(0))
    look = area & own
    top = lambda f, a: float(f(a[look])) if look.any() else None
    return dict(pass_time=f"{int(hour)}:{int(hour % 1 * 60):02d}".zfill(5), minutes_before_test=(LAST - hour) * 60, area_time=when.strftime("%H:%M"), area_km2=float(area.sum() * 100),
                centre_lat=float(c[0]), centre_lon=float(c[1]), seen=float(own[area].mean()), visible=float((own & ~hidden)[area].mean()),
                view_zenith=top(np.nanmedian, g["vza"]), coldest_k=top(np.nanmin, g["t"]), median_k=top(np.nanmedian, g["t"]), clear_sky_median_k=top(np.nanmedian, g["clear"]),
                greatest_contrast=top(np.nanmax, con), groups=found, cells=[[int(a), int(b)] for a, b in zip(*np.where(area))]), (own & ~hidden)[j, i]


def run(day):
    obs = json.load(open(scene.RESULTS / "observation.json"))
    air = t1.SmallAir(day)
    s = read(day, "des")
    g = to_grid(s)
    steps = t1.upwind_cloud(air, obs)
    times = [h for h in pass_times(g) if h < LAST]
    out = dict(day=day, scan_bearing=bearing_to_track(s)[1], passes=[])
    seen = np.zeros(len(steps[0][1]), bool)
    for h in times:
        q, clear = one_pass(g, steps, h, CANDIDATE_KM2)
        out["passes"].append(q)
        seen |= clear
    out["paths_seen_clear"] = float(seen.mean())
    found = [q for p in out["passes"] for q in p["groups"]]
    if not out["passes"]:
        out["result"] = "NO DATA"
    elif any(q["similar"] for q in found):
        out["result"] = "FAIL"
    elif not found and max(p["visible"] for p in out["passes"]) >= 0.8:
        out["result"] = "PASS"
    else:
        out["result"] = "UNCLEAR"
    path = scene.RESULTS / "test2_before.json" if day == "19801016" else ROOT / "data" / "external" / f"try_test2_{day}.json"
    json.dump(out, open(path, "w"))
    print(json.dumps({**out, "passes": [{k: v for k, v in p.items() if k != "cells"} for p in out["passes"]]}, indent=1))


if __name__ == "__main__":
    day = sys.argv[2] if len(sys.argv) > 2 else "19801016"
    {"fetch": fetch, "run": run}[sys.argv[1]](day)
