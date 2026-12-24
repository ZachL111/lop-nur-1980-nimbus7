"""Test 2 again, with version 7 of NOAA's PATMOS-x record beside version 5.3. Rules: Addendum 5 of PREDICTIONS.md.

    python code/test2_version7.py fetch     NOAA's open bucket on AWS, no account -> data/derived/noaa6_v7_19801016.npz
    python code/test2_version7.py run       uses only small files -> results/test2_version7.json

Both versions hold the same measurements, one sample of 4 km for every 0.1 degree. They differ in the pass they choose where
two passes overlap, so version 7 shows more of the 02:57 pass. Another date can be given as last argument, to try the program
on images that do not matter.
"""
import json
import pathlib
import sys

import numpy as np
from scipy.spatial import cKDTree

import patches
import scene
import test1_wind as t1
import test2_before as t2
import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
BUCKET = "https://noaa-cdr-patmosx-radiances-and-clouds-pds.s3.amazonaws.com/data/v07r00/1980/"
FILES = {"19801016": "patmosx_v07r00_NOAA-06_des_d19801016_c20260902.nc", "19801110": "patmosx_v07r00_NOAA-06_des_d19801110_c20260820.nc"}
NEED = 0.8                             # share of the search area that must be seen and not hidden
AGREE = (0.9, 3.0)                     # version 7 is used only if it follows version 5.3 where both show the same pass: correlation, median difference in K


def small(day):
    return ROOT / "data" / ("derived" if day == "19801016" else "external") / f"noaa6_v7_{day}.npz"


def fetch(day):
    import netCDF4
    import requests
    path = ROOT / "data" / "external" / "patmosx_v7" / FILES[day]
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with requests.get(BUCKET + FILES[day], headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=120) as r:
            r.raise_for_status()
            tmp = path.with_suffix(".part")
            with open(tmp, "wb") as f:
                for part in r.iter_content(2 ** 20):
                    f.write(part)
            tmp.replace(path)
    with netCDF4.Dataset(path) as d:
        la, lo = np.array(d["latitude"][:]), np.array(d["longitude"][:])
        la, lo = (la[:, 0], lo[0]) if la.ndim == 2 else (la, lo)
        j, i = np.where((la >= t2.BOX[0]) & (la <= t2.BOX[1]))[0], np.where((lo >= t2.BOX[2]) & (lo <= t2.BOX[3]))[0]
        box = slice(j[0], j[-1] + 1), slice(i[0], i[-1] + 1)
        cut = lambda v: np.ma.filled(np.ma.asarray(np.squeeze(d[v][(0, *box) if d[v].ndim == 3 else box])).astype(float), np.nan)
        t, clear, vza, when = (cut(v) for v in ("temp_ch31", "temp_clear_sky_ch31", "sensor_zenith_angle", "datetime"))
        source = str(getattr(d, "source", ""))
    hour = when / 3600 - np.floor(np.nanmin(when) / 86400) * 24
    n = lambda a, s: np.where(np.isfinite(a) & (a >= 0), np.round(np.nan_to_num(a) * s), 65535).astype(np.uint16)
    np.savez_compressed(small(day), lat=la[j], lon=lo[i], t=n(t, 100), clear=n(clear, 100), vza=n(vza, 100), hour=n(np.where(hour < 24, hour, np.nan), 2500), source=source, origin=FILES[day])
    print(FILES[day], "| seen", round(float(np.isfinite(t).mean()), 2), "| hours", np.round(np.nanpercentile(hour, [0, 50, 100]), 2))


def read(day):
    f = np.load(small(day))
    g = lambda k, s: np.where(f[k] == 65535, np.nan, f[k] / s)
    s = dict(lat=f["lat"], lon=f["lon"], t=g("t", 100.0), clear=g("clear", 100.0), vza=g("vza", 100.0), hour=g("hour", 2500.0))
    s["line"] = np.where(np.isfinite(s["hour"]), np.nan_to_num(s["hour"]) * 7200, -1).astype(np.int32)       # two lines a second
    s["cloudy"] = np.full(s["t"].shape, -1)
    return s


def view(s, hour):
    """How one pass sees the whole grid: view angle and bearing to the satellite for every cell, seen or not.
    The ground track is the smooth line through the points of smallest view angle."""
    v = np.where(np.abs(s["hour"] - hour) < t2.SAME_PASS, s["vza"], np.nan)
    rows = [j for j in range(len(s["lat"])) if np.isfinite(v[j]).sum() > 50 and np.nanmin(v[j]) < 3]
    la, lo = s["lat"][rows], np.array([s["lon"][np.nanargmin(v[j])] for j in rows])
    line = np.polynomial.Polynomial.fit(la, lo, 3)
    fine = np.arange(la.min(), la.max(), 0.02)
    p = thir.unit(fine, line(fine))
    d, k = cKDTree(p).query(thir.unit(patches.GLAT, patches.GLON).reshape(-1, 3))
    arc = 2 * np.arcsin(d / 2)
    at = lambda h, c: np.degrees(np.arctan2(np.sin(c), np.cos(c) - thir.R_EARTH / (thir.R_EARTH + h)))           # from the vertical, at the ground
    j, i = t2.nearest(s["lat"], patches.GLAT.ravel()), t2.nearest(s["lon"], patches.GLON.ravel())
    ok = (j >= 0) & (j < len(s["lat"])) & (i >= 0) & (i < len(s["lon"]))
    w = np.where(ok, v[np.clip(j, 0, len(s["lat"]) - 1), np.clip(i, 0, len(s["lon"]) - 1)], np.nan)
    use = np.isfinite(w) & (patches.GLAT.ravel() > fine[0] + 2) & (patches.GLAT.ravel() < fine[-1] - 2)
    heights = np.arange(780, 881, 5.0)
    h = heights[np.argmin([np.median(np.abs(at(x, arc[use]) - w[use])) for x in heights])]
    zen = at(h, arc)
    _, az = thir.distance_bearing(patches.GLAT.ravel(), patches.GLON.ravel(), fine[k], line(fine)[k])
    shape = patches.GLAT.shape
    return zen.reshape(shape), az.reshape(shape), dict(height_km=float(h), typical_error_deg=float(np.median(np.abs(zen[use] - w[use]))), cells=int(use.sum()))


def together(g7, g5, hour):
    """One pass on the 10 km grid: version 7 where it shows this pass, else version 5.3. The cells of other passes stay in for the surroundings only."""
    mine = lambda g: np.isfinite(g["t"]) & (np.abs(g["sec"] / 3600 - hour) < t2.SAME_PASS)
    own7, own5 = mine(g7), mine(g5)
    first = np.where(own7, 0, np.where(own5, 1, np.where(np.isfinite(g7["t"]), 0, 1)))
    g = {k: np.where(first == 0, g7[k], g5[k]) for k in ("t", "tz", "clear", "sec")}
    return g | {"z": g7["z"]}, own7, own5


def compare(s7, s5, hour, lat=(33, 49), lon=(74, 104)):
    """Both versions where both show this pass: single cells of 0.1 degree, and means over 3 by 3 cells. The versions do not always
    keep the same 4 km sample of a cell, so only the means decide whether they agree."""
    from scipy.ndimage import uniform_filter
    assert s7["t"].shape == s5["t"].shape and np.abs(s7["lat"] - s5["lat"]).max() < 0.01 and np.abs(s7["lon"] - s5["lon"]).max() < 0.01
    box = np.ix_((s7["lat"] > lat[0]) & (s7["lat"] < lat[1]), (s7["lon"] > lon[0]) & (s7["lon"] < lon[1]))
    a, b = (np.where(np.abs(s["hour"] - hour) < t2.SAME_PASS, s["t"], np.nan)[box] for s in (s7, s5))
    m = np.isfinite(a) & np.isfinite(b)
    share = uniform_filter(m.astype(float), 3, mode="constant")
    mean = lambda x: uniform_filter(np.where(m, x, 0.0), 3, mode="constant")[share > 0.99]
    x, y = mean(a), mean(b)
    return dict(cells=int(m.sum()), same_sample=float((np.abs(a[m] - b[m]) < 0.15).mean()), correlation_cells=float(np.corrcoef(a[m], b[m])[0, 1]),
                correlation=float(np.corrcoef(x, y)[0, 1]), median_difference_k=float(np.median(x - y)), sd_k=float(np.std(x - y)))


def run(day):
    air = t1.SmallAir(day)
    s7 = read(day)
    s5 = t2.read(day, "des")
    g7, g5 = t2.to_grid(s7), t2.to_grid(s5)
    times = [h for h in t2.pass_times(g7) if h < t2.LAST]
    steps = {name: t1.upwind_cloud(air, json.load(open(path / "observation.json")))
             for name, path in (("corrected", ROOT / "results"), ("second", ROOT / "results" / "second"), ("first", ROOT / "results" / "first"))}
    out = dict(day=day, file=FILES[day], passes=[])
    paths = {name: np.zeros(len(steps[name][0][1]), bool) for name in steps}
    for hour in times:
        g, own7, own5 = together(g7, g5, hour)
        g["vza"], g["az"], fit = view(s7, hour)
        g["around"] = patches.surroundings(g["tz"])
        r = dict(view=fit, against_version_5=compare(s7, s5, hour), areas={})
        for name in steps:
            q, clear = t2.one_pass(g, steps[name], hour, t2.CANDIDATE_KM2)
            paths[name] |= clear
            m = np.zeros(own7.shape, bool)
            c = np.array(q["cells"])
            m[c[:, 0], c[:, 1]] = True
            q.update(seen_version_5=float(own5[m].mean()), seen_version_7=float(own7[m].mean()))
            r["areas"][name] = q
        r["pass_time"] = q["pass_time"]
        out["passes"].append(r)
    agree = all(p["against_version_5"]["correlation"] >= AGREE[0] and abs(p["against_version_5"]["median_difference_k"]) <= AGREE[1] for p in out["passes"])
    found = [c for p in out["passes"] for a in p["areas"].values() for c in a["groups"]]
    seen = out["passes"][-1]["areas"]["corrected"]["visible"] if out["passes"] else 0.0
    out["versions_agree"] = bool(agree)
    out["paths_seen_clear"] = {name: float(v.mean()) for name, v in paths.items()}          # reported, does not decide
    out["result"] = "NOT USED" if not agree else "FAIL" if any(c["similar"] for c in found) else "PASS" if seen >= NEED and not found else "UNCLEAR"
    path = ROOT / "results" / "test2_version7.json" if day == "19801016" else ROOT / "data" / "external" / f"try_version7_{day}.json"
    json.dump(out, open(path, "w"))
    for p in out["passes"]:
        print(p["pass_time"], "| view", p["view"], "| against version 5.3", {k: round(v, 3) for k, v in p["against_version_5"].items()})
        for name, a in p["areas"].items():
            print("  ", name, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in a.items() if k != "cells"})
    print("possible paths seen clear in at least one pass", out["paths_seen_clear"])
    print(out["result"])


if __name__ == "__main__":
    day = sys.argv[2] if len(sys.argv) > 2 else "19801016"
    {"fetch": fetch, "run": run}[sys.argv[1]](day)
