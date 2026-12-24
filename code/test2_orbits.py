"""Test 2 with the original NOAA-6 orbit files, as given out by EUMETSAT. Rules: Test 2 and Addenda 1, 2 and 6 of PREDICTIONS.md.

    python code/test2_orbits.py cut FILE [FILE]     the files as downloaded (free EUMETSAT account) -> data/derived/noaa6_orbit_HHMM.npz
    python code/test2_orbits.py run                 uses only those small files and the ones of PATMOS-x -> results/test2_orbits.json

An orbit file holds the full width of its pass, so nothing is cut off by a seam. The format is that of EUMETSAT's PyGAC AVHRR
record (doi 10.15770/EUM_SEC_CLM_0060). tools/try_orbits.py tries this program on an invented image.
"""
import datetime as dt
import json
import pathlib
import sys

import numpy as np
from scipy.ndimage import uniform_filter
from scipy.spatial import cKDTree

import patches
import scene
import test1_wind as t1
import test2_before as t2
import test2_version7 as t7
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
DAY = dt.datetime(1980, 10, 16)
BAD = (1, 2, 3)                        # columns of qual_flags: fatal error, too little for the calibration, too little for the position
REACH = 26.0                           # km, farthest sample that may stand for a cell, as for Nimbus 7
CLOSE = dict(depth=(73.0, 10.0), coldest=(229.0, 10.0), area=1.5, heights=(9.0, 9.5, 10.0, 10.5, 11.0))


def small(name):
    return ROOT / "data" / "derived" / f"noaa6_orbit_{name}.npz"


def cut(path, out=None):
    """Keep the scan lines that touch the region."""
    import netCDF4
    with netCDF4.Dataset(path) as d:
        get = lambda k: np.ma.filled(np.ma.asarray(d[k][:]).astype(float), np.nan)
        la, lo, t, v = (get(k) for k in ("latitude", "longitude", "brightness_temperature_channel_4", "sensor_zenith_angle"))
        when = netCDF4.num2date(np.ma.filled(d["acq_time"][:], 0), getattr(d["acq_time"], "units", "seconds since 1970-01-01"), only_use_cftime_datetimes=False)
        flags = np.ma.filled(np.ma.asarray(d["qual_flags"][:]), 1)
        whole, source = int(np.ma.filled(d["global_quality_flag"][...], -1)), str(getattr(d, "gac_filename", ""))
    sec = np.array([(w - DAY).total_seconds() for w in when])
    good = (flags[:, BAD] == 0).all(1)
    box = (la >= t2.BOX[0]) & (la <= t2.BOX[1]) & (lo >= t2.BOX[2]) & (lo <= t2.BOX[3]) & (sec > 0)[:, None] & (sec < 86400)[:, None]
    rows = np.where(box.any(1))[0]
    k = slice(rows[0], rows[-1] + 1)
    t[~good] = np.nan
    i = lambda a, s: np.where(np.isfinite(a), np.round(np.nan_to_num(a) * s), -32768).astype(np.int16)
    name = (DAY + dt.timedelta(seconds=float(np.median(sec[k])))).strftime("%H%M")
    out = out or small(name)
    np.savez_compressed(out, lat=la[k].astype(np.float32), lon=lo[k].astype(np.float32), t=i(t[k], 100), vza=i(v[k], 100), sec=sec[k],
                        dropped=int((~good[k]).sum()), quality=whole, source=source, origin=pathlib.Path(path).name)
    print(pathlib.Path(out).name, "| lines", k.stop - k.start, "| dropped", int((~good[k]).sum()), "| quality flag of the file", whole, "|", source)
    return out


def read(path):
    f = np.load(path)
    g = lambda k: np.where(f[k] == -32768, np.nan, f[k] / 100.0)
    return dict(lat=f["lat"].astype(float), lon=f["lon"].astype(float), t=g("t"), vza=g("vza"), sec=f["sec"], dropped=int(f["dropped"]),
                quality=int(f["quality"]), source=str(f["source"]), origin=str(f["origin"]))


def to_grid(s, clear, terrain=None):
    """The pass on the 10 km grid of the patch finder, nearest sample. clear: usual clear-sky temperature of each cell (PATMOS-x)."""
    mid = s["lat"].shape[1] // 2
    _, az = thir.distance_bearing(s["lat"], s["lon"], s["lat"][:, mid:mid + 1], s["lon"][:, mid:mid + 1])     # along the scan, toward the track
    sec = np.repeat(s["sec"][:, None], s["lat"].shape[1], 1)
    ok = np.isfinite(s["lat"]) & np.isfinite(s["lon"]) & np.isfinite(s["t"]) & (s["vza"] <= patches.MAX_VZA)
    x, y = patches.to_xy(s["lat"][ok], s["lon"][ok])
    X, Y = patches.X, patches.Y
    d, i = cKDTree(np.c_[x, y]).query(np.c_[np.tile(X, len(Y)), np.repeat(Y, len(X))], distance_upper_bound=REACH)
    hit = np.isfinite(d).reshape(len(Y), len(X))
    i = np.where(np.isfinite(d), i, 0).reshape(hit.shape)
    pick = lambda a: np.where(hit, a[ok][i], np.nan)
    terrain = terrain or scene.Terrain()
    g = dict(t=pick(s["t"]), vza=pick(s["vza"]), az=pick(az), sec=pick(sec), clear=clear, z=terrain.at(terrain.z, patches.GLAT, patches.GLON))
    g["tz"] = (g["t"] + patches.LAPSE * np.nan_to_num(g["z"])).astype(np.float32)
    return g


def agrees(g, daily, hour, lat=(33, 49), lon=(74, 104)):
    """The orbit file against the daily file of PATMOS-x where both show this pass: means over 3 by 3 cells of the grid."""
    box = (patches.GLAT > lat[0]) & (patches.GLAT < lat[1]) & (patches.GLON > lon[0]) & (patches.GLON < lon[1])
    m = np.isfinite(g["t"]) & np.isfinite(daily["t"]) & (np.abs(daily["sec"] / 3600 - hour) < t2.SAME_PASS)
    share = uniform_filter(m.astype(float), 3, mode="constant")
    mean = lambda a: uniform_filter(np.where(m, np.nan_to_num(a), 0.0), 3, mode="constant")[(share > 0.99) & box]
    a, b = mean(g["t"]), mean(daily["t"])
    if len(a) < 100:
        return dict(cells=len(a), correlation=None, median_difference_k=None, ok=False)
    c, k = float(np.corrcoef(a, b)[0, 1]), float(np.median(a - b))
    return dict(cells=len(a), correlation=c, median_difference_k=k, ok=bool(c >= t7.AGREE[0] and abs(k) <= t7.AGREE[1]))


def close(q, air, obs, when):
    """Is a similar group a close match of the cloud? Depth or coldest cell, size, and place on the path at one height."""
    lim = CLOSE
    if not (abs(q["depth_k"] - lim["depth"][0]) <= lim["depth"][1] or abs(q["t_min"] - lim["coldest"][0]) <= lim["coldest"][1]):
        return False
    if not t2.CANDIDATE_KM2 / lim["area"] <= q["area_km2"] <= t2.CANDIDATE_KM2 * lim["area"]:
        return False
    end = DAY + dt.timedelta(hours=6, minutes=34, seconds=15)
    back = (when - end).total_seconds()
    h = np.array(lim["heights"])
    la, lo = t1.observed(h, obs)
    la, lo, top, _ = winds.paths(air, np.array(la), np.array(lo), h, end, back, vertical=True)
    ola, olo = thir.destination(q["lat"], q["lon"], q["bearing_to_track"], top * np.tan(np.radians(q["view_zenith"])))
    e, n = t1.offset_km(ola, olo, la, lo)
    wind = winds.SD_WIND * abs(back) / 1000
    return bool((np.hypot(e / np.hypot(wind, np.hypot(25.0, 8.0)), n / np.hypot(wind, np.hypot(25.0, 5.0))) <= 1).any())


def judge(files, daily, clear, air, areas):
    """areas: name -> (observation, parcels). Returns the passes, each with the area of the corrected position and the groups of all areas."""
    terrain, out = scene.Terrain(), []
    for path in files:
        s = read(path)
        g = to_grid(s, clear, terrain)
        hour = t2.pass_times(g)[0]
        q = dict(file=s["origin"], source=s["source"], quality_flag=s["quality"], lines_dropped=s["dropped"], against_patmosx=agrees(g, daily, hour), areas={})
        for name, (obs, steps) in areas.items():
            r, _ = t2.one_pass(g, steps, hour, t2.CANDIDATE_KM2)
            for c in r["groups"]:
                j, i = t2.cell(np.array([c["lat"]]), np.array([c["lon"]]))
                c.update(view_zenith=float(g["vza"][j, i][0]), bearing_to_track=float(g["az"][j, i][0]))
                c["close_match"] = bool(c["similar"] and close(c, air, obs, DAY + dt.timedelta(hours=hour)))
            q["areas"][name] = r
        main = q["areas"]["corrected"]
        q.update({k: v for k, v in main.items() if k not in ("groups", "cells")}, groups=[c for a in q["areas"].values() for c in a["groups"]])
        out.append(q)
    return sorted(out, key=lambda p: p["pass_time"])


def result(passes):
    """The last pass before the test decides on what was seen. Cold groups count in every pass."""
    if not all(p.get("against_patmosx", {"ok": True})["ok"] for p in passes):
        return "NOT USED"
    found = [c for p in passes for c in p["groups"]]
    if any(c["similar"] for c in found):
        return "FAIL"
    return "PASS" if passes[-1]["visible"] >= t7.NEED and not found else "UNCLEAR"


def run():
    air = t1.SmallAir("19801016")
    areas = {}
    for name, path in (("corrected", ROOT / "results"), ("second", ROOT / "results" / "second"), ("first", ROOT / "results" / "first")):
        obs = json.load(open(path / "observation.json"))
        areas[name] = obs, t1.upwind_cloud(air, obs)
    g7, g5 = t2.to_grid(t7.read("19801016")), t2.to_grid(t2.read("19801016", "des"))
    clear = np.where(np.isfinite(g7["clear"]), g7["clear"], g5["clear"])
    files = sorted((ROOT / "data" / "derived").glob("noaa6_orbit_*.npz"))
    if not files:
        sys.exit("no orbit file yet: python code/test2_orbits.py cut FILE")
    passes = judge(files, g7, clear, air, areas)
    if len(passes) == 1:                                  # the other pass then stays as PATMOS-x shows it
        for p in json.load(open(ROOT / "results" / "test2_version7.json"))["passes"]:
            a = p["areas"]["corrected"]
            if abs(a["minutes_before_test"] - passes[0]["minutes_before_test"]) > 30:
                passes.append({**{k: v for k, v in a.items() if k not in ("groups", "cells")}, "file": "PATMOS-x", "groups": [c for b in p["areas"].values() for c in b["groups"]]})
        passes.sort(key=lambda p: p["pass_time"])
    out = dict(passes=passes, result=result(passes))
    json.dump(out, open(ROOT / "results" / "test2_orbits.json", "w"))
    show(out)


def show(out):
    for p in out["passes"]:
        print(p["pass_time"], "UTC:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in p.items() if k not in ("areas", "groups")})
        for c in p["groups"]:
            print("    cold group", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in c.items()})
    print(out["result"])


if __name__ == "__main__":
    if sys.argv[1] == "cut":
        for name in sys.argv[2:]:
            cut(name)
    else:
        run()
