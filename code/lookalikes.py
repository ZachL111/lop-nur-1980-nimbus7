"""The natural clouds that count as hits in Test 3, and the one that looks most like ours.

    python code/lookalikes.py cut     needs the original files (code/fetch_thir.py) -> data/raw/lookalike/, data/derived/lookalike_registration.json
    python code/lookalikes.py wind    needs the internet (ERA5, no account)         -> data/derived/lookalike_wind.json
    python code/lookalikes.py         -> results/lookalikes.json, data/derived/lookalike_views.npz (figure 5)

Nothing here enters the odds. The program was written after Test 3 had its result. It describes the hits, so that a reader can judge
them: how deep and how large they are, how slanted the view was, and how our cloud compares with the closest of them. That cloud
stood over the western Taklamakan on 28 October 1979 and was seen by two passes. The parts of 500 scan lines around it are cut
unchanged out of the two files.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import struct
import sys

import numpy as np
from scipy.ndimage import binary_dilation, distance_transform_edt, label
from scipy.spatial import cKDTree

import patches
import placebo
import scene
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DER, RES = ROOT / "data" / "raw", ROOT / "data" / "derived", ROOT / "results"
REG = DER / "lookalike_registration.json"
WIND = DER / "lookalike_wind.json"
TWIN = (5099, 5100)                                 # the two passes that show the cloud of 28 October 1979
PLACE = (38.7, 79.0)
HALF, STEP = (300.0, 200.0), 5.0                    # km, size and cells of the small pictures of figure 5
SIMILAR = (45.0, 2900.0, 11600.0)                   # K and km2: a similar cloud in the words of Test 2
COMPANY = 300.0                                     # km2, smallest cold group that counts as a neighbour
SLANTED = 60.0                                      # degrees


def cut():
    """Header record and the 50 records (500 scan lines) around the cloud, byte for byte."""
    out, reg = RAW / "lookalike", {}
    out.mkdir(parents=True, exist_ok=True)
    for orbit in TWIN:
        path = next(placebo.EXT.glob(f"*_o{orbit:05d}_*.TAP"))
        o, r = placebo.one_pass(path)
        reg[orbit] = dict(offset=r["offset"], north_km=r["north_km"], r2=r["r2"], file=path.name)
        d = np.where(np.isfinite(o.lat), thir.distance_bearing(*PLACE, o.lat, o.lon)[0], 9e9)
        d[~np.isin(np.arange(len(d)), scene.daytime(o))] = 9e9
        middle = int(o.record[np.unravel_index(d.argmin(), d.shape)[0]])
        body = [b for b in thir.records(path)]
        kind = [(struct.unpack(">I", b[:4])[0] >> 8) & 0x3F for b in body]
        number = [struct.unpack(">I", b[:4])[0] >> 20 for b in body]
        head = next(b for b, k in zip(body, kind) if k == 10)
        part = [b for b, k, n in zip(body, kind, number) if k == 11 and middle - 25 < n <= middle + 25]
        wrap = lambda b: struct.pack("<I", len(b)) + b + struct.pack("<I", len(b))
        (out / f"Nimbus7-THIRCLDT_orbit{orbit:05d}_excerpt.TAP").write_bytes(b"".join(map(wrap, [head] + part)) + struct.pack("<I", 0))
        print(orbit, len(part), "records")
    json.dump(reg, open(REG, "w"), indent=1)


def wind():
    """Is it the same cloud in both passes? ERA5 carries air from the first place of the cloud until the second pass, for tops at 7 to 14 km."""
    a, b = [min((p for p in csv.DictReader(open(DER / "patches.csv")) if int(p["orbit"]) == orbit and p["isolated"] == "True"),
                key=lambda p: thir.distance_bearing(*PLACE, float(p["lat"]), float(p["lon"]))[0]) for orbit in TWIN]
    when = lambda p: dt.datetime.fromisoformat(p["start"]) + dt.timedelta(seconds=float(p["sec"]))
    seconds = (when(b) - when(a)).total_seconds()
    first = when(a).replace(minute=0, second=0, microsecond=0)
    air = winds.Air([first + dt.timedelta(hours=k) for k in range(4)], z_hour=first + dt.timedelta(hours=1))

    def true_place(p, top):
        q = placebo.load_pass(DER / "passes" / f"{int(p['orbit']):05d}.npz")
        j, i = placebo.site_cell(float(p["lat"]), float(p["lon"]))
        return [float(v) for v in thir.destination(float(p["lat"]), float(p["lon"]), q["az"][j, i], top * np.tan(np.radians(q["vza"][j, i])))]

    out = []
    for top in np.arange(7.0, 14.1, 0.5):
        la, lo, _, _ = winds.paths(air, *true_place(a, top), [top], when(a), seconds)
        miss, _ = thir.distance_bearing(float(la[0]), float(lo[0]), *true_place(b, top))
        out.append(dict(top_km=float(top), miss_km=float(miss)))
    json.dump(dict(minutes=seconds / 60, heights=out), open(WIND, "w"), indent=1)
    print(json.dumps(out))


def trial_views(job):
    """Mean view angle in the area where each imagined test of one pass puts its cloud."""
    path, ends = job
    p, n, out = placebo.load_pass(path), len(winds.HEIGHTS), []
    for s, _, lat, lon in placebo.SITES:
        if s in ends:
            mask, _ = winds.predicted_area(ends[s][:n], ends[s][n:], lat, lon, p["vza"], p["az"])
            out.append(((p["orbit"], s), float(np.nanmean(p["vza"][mask])), mask))
    return out


def neighbours(o, reg, depth):
    """How far from the edge of the cloud are the other cold groups of the image? Same grid and same 15 K as in the patch finder."""
    g = patches.to_grid(o, reg["offset"], reg["north_km"], scene.Terrain())
    con = patches.surroundings(g["tz"]) - g["tz"]
    lab, n = label(np.nan_to_num(con, nan=-99) >= patches.EDGE, structure=np.ones((3, 3)))
    cloud = lab == lab[np.unravel_index(np.nanargmin(np.abs(np.where(lab > 0, con, np.nan) - depth)), con.shape)]
    far = distance_transform_edt(~cloud) * patches.CELL
    size = np.bincount(lab.ravel()) * patches.CELL ** 2
    return sorted(float(far[lab == k].min()) for k in range(1, n + 1) if size[k] >= COMPANY and not cloud[lab == k].any())


def picture(job):
    """One cloud: a small picture at 11.5 um around its middle, and its numbers in both channels."""
    path, q, reg = job
    o = thir.read(path)
    rows = scene.daytime(o)
    la, lo, vz, _, _ = scene.positions(o, rows, offset=reg["offset"], north_km=reg["north_km"])
    t, wet = o.t115[rows], np.repeat(o.t67[rows], 2, axis=1)
    x0, y0 = patches.to_xy(q["lat"], q["lon"])
    x, y = patches.to_xy(la, lo)
    x, y = x - x0, y - y0
    ok = np.isfinite(x) & np.isfinite(t) & (vz < 76) & (np.abs(x) < HALF[0] + 60) & (np.abs(y) < HALF[1] + 60)
    gx, gy = np.arange(-HALF[0], HALF[0] + 1, STEP), np.arange(-HALF[1], HALF[1] + 1, STEP)
    d, i = cKDTree(np.c_[x[ok], y[ok]]).query(np.c_[np.tile(gx, len(gy)), np.repeat(gy, len(gx))], distance_upper_bound=30.0)
    shown = np.where(np.isfinite(d), t[ok][np.where(np.isfinite(d), i, 0)], 0).reshape(len(gy), len(gx))
    far = np.where(np.isfinite(x), np.hypot(x, y), 9e9)
    ring = (far > 110) & (far < 220) & np.isfinite(wet)
    others = neighbours(o, reg, q["depth_k"])
    return np.round(shown * 10).astype(np.uint16), dict(
        orbit=o.orbit, time=(o.start + dt.timedelta(seconds=q["sec"])).strftime("%Y-%m-%dT%H:%M:%S"), clock=(o.start + dt.timedelta(seconds=q["sec"])).strftime("%H:%M"),
        view=q["vza"], depth_k=q["depth_k"], area_km2=q["area_km2"], ring_clear=q["ring_clear"], lat=q["lat"], lon=q["lon"], coldest_k=q["t_min"], surroundings_k=q["t_around"],
        water_vapour_coldest_k=float(np.nanmin(np.where(far < 60, wet, np.nan))), water_vapour_around_k=float(np.median(wet[ring])),
        other_cold_groups_within_150_km=sum(v < 150 for v in others), nearest_other_cold_group_km=others[0])


def real_scene(ends):
    """Which cells keep the real scene from counting as fully clear? Cloudy cells of the predicted area outside the cloud, and how many of them touch it."""
    g, _, lat, lon, _ = placebo._real_view()
    _, contrast, _ = patches.find(g)
    p = json.load(open(RES / "observation.json"))["patch"]
    lab, _ = label(np.nan_to_num(contrast, nan=-99) >= patches.EDGE, structure=np.ones((3, 3)))
    j, i = int(round((p["y"] - patches.Y[0]) / patches.CELL)), int(round((p["x"] - patches.X[0]) / patches.CELL))
    cloud = lab == lab[j, i]
    z = placebo.load_pass(DER / "passes" / f"{placebo.TEST_ORBIT:05d}.npz")
    n = len(winds.HEIGHTS)
    area, _ = winds.predicted_area(ends[:n], ends[n:], lat, lon, z["vza"], z["az"])
    other = area & (z["state"] == 2) & ~cloud
    return dict(cells=int(area.sum()), cells_of_the_cloud=int((area & cloud).sum()), other_cloudy_cells=int(other.sum()), of_these_within_20_km_of_it=int((other & binary_dilation(cloud, np.ones((3, 3)), 2)).sum()))


def main():
    P = [{k: (v if k in ("start", "isolated", "isolated_loose") else float(v)) for k, v in q.items()} for q in csv.DictReader(open(DER / "patches.csv"))]
    T = [{k: (v if k in ("day", "site", "time") else float(v)) for k, v in t.items()} for t in csv.DictReader(open(RES / "test3_trials.csv"))]
    of = {}
    for q in P:
        of.setdefault(int(q["orbit"]), []).append(q)
    strict = [q for q in P if q["isolated"] == "True"]
    ours = max((q for q in strict if int(q["orbit"]) == placebo.TEST_ORBIT), key=lambda q: q["depth_k"])
    nature = sorted((q["depth_k"] for q in strict if q["start"][:10] != placebo.TEST_DAY), reverse=True)
    ends = {}
    for r in list(csv.reader(open(DER / "endpoints.csv")))[1:]:
        ends.setdefault(int(r[0]), {})[r[1]] = np.array([float(v) for v in r[3:]])
    with cf.ProcessPoolExecutor(6) as ex:
        seen = {k: (v, m) for part in ex.map(trial_views, [(str(f), ends[int(f.stem)]) for f in sorted((DER / "passes").glob("*.npz")) if int(f.stem) in ends]) for k, v, m in part}
    counted = [t for t in T if t["day"] != placebo.TEST_DAY and t["seen"] >= placebo.SEEN and t["clear"] >= placebo.CLEAR]
    hit, loose = lambda t: t["strict"] >= patches.PEAK, lambda t: t["loose"] >= patches.PEAK
    where, zero = {s: (la, lo) for s, _, la, lo in placebo.SITES}, placebo.SITES[0][2:]
    away = lambda s: float(thir.distance_bearing(*zero, *where[s])[0])
    hits = []
    for t in sorted(filter(hit, counted), key=lambda t: t["time"]):
        q = next(q for q in of[int(t["orbit"])] if q["isolated"] == "True" and abs(q["depth_k"] - t["strict"]) < 1e-3)
        hits.append(dict(time=t["time"], orbit=int(t["orbit"]), site=t["site"], site_km_from_ground_zero=away(t["site"]), depth_k=q["depth_k"], area_km2=q["area_km2"], view=q["vza"],
                         ring_clear=q["ring_clear"], lat=q["lat"], lon=q["lon"], similar_as_in_test_2=q["depth_k"] >= SIMILAR[0] and SIMILAR[1] <= q["area_km2"] <= SIMILAR[2]))
    slanted = [t for t in counted if seen[int(t["orbit"]), t["site"]][0] > SLANTED]
    here = [t for t in counted if t["site"] == "S00"]
    count = lambda q: dict(trials=len(q), hits=sum(map(hit, q)), rate=sum(map(hit, q)) / len(q))
    before = next(t for t in T if t["site"] == "S00" and int(t["orbit"]) == 9978)
    out = dict(strict_natural_patches=len(nature), at_least_60k=sum(v >= 60 for v in nature), deepest_natural_k=nature[0], ours_k=ours["depth_k"], deeper_than_ours=sum(v > ours["depth_k"] for v in nature),
               deeper_with_loose_isolation=sorted((q["depth_k"] for q in P if q["isolated_loose"] == "True" and q["start"][:10] != placebo.TEST_DAY and q["depth_k"] > ours["depth_k"]), reverse=True),
               hits=hits, days_with_hits=len({h["time"][:10] for h in hits}), hits_below_50k=sum(h["depth_k"] < 50 for h in hits), hits_similar_to_ours=sum(h["similar_as_in_test_2"] for h in hits),
               deep_hits=[h for h in hits if h["depth_k"] >= 60], slanted_views=dict(beyond_degrees=SLANTED, **count(slanted)), largest_view=max(seen[int(t["orbit"]), t["site"]][0] for t in counted),
               ground_zero_itself=dict(count(here), loose_hits=sum(map(loose, [t for t in T if t["site"] == "S00" and t["day"] != placebo.TEST_DAY and t["seen"] >= placebo.SEEN and t["clear_loose"] >= placebo.CLEAR]))),
               real_scene_clear=next(t["clear"] for t in T if t["site"] == "S00" and int(t["orbit"]) == placebo.TEST_ORBIT),
               day_before=dict(clear=before["clear"], clear_loose=before["clear_loose"], strict_depth_k=before["strict"], loose_depth_k=before["loose"]))
    reg = json.load(open(REG))
    raw = next(RAW.glob(f"*_o{placebo.TEST_ORBIT:05d}_*.TAP"))
    jobs = [(raw, ours, json.load(open(RES / "observation.json"))["registration"])]
    for orbit in TWIN:
        near = [q for q in of[orbit] if q["isolated"] == "True" and thir.distance_bearing(*PLACE, q["lat"], q["lon"])[0] < 100]
        jobs.append((RAW / "lookalike" / f"Nimbus7-THIRCLDT_orbit{orbit:05d}_excerpt.TAP", near[0], reg[str(orbit)]))
    with cf.ProcessPoolExecutor(3) as ex:
        views = list(ex.map(picture, jobs))
    out["ours"], out["twin"] = views[0][1], [v[1] for v in views[1:]]
    for q in out["twin"]:                           # what ERA5 has there (Test 1): highest humidity over ice and cloud cover between 8 and 11 km
        r = min((r for r in csv.DictReader(open(DER / "moisture_samples.csv")) if r["kind"] == "patch" and int(r["orbit"]) == q["orbit"]),
                key=lambda r: abs(float(r["lat"]) - q["lat"]) + abs(float(r["lon"]) - q["lon"]))
        q["era5_humidity"], q["era5_cloud_cover"] = float(r["rh_max"]), float(r["cloud_max"])
    out["real_scene"] = dict(clear=out.pop("real_scene_clear"), **real_scene(ends[placebo.TEST_ORBIT]["S00"]))
    a, b = out["twin"]
    out["twin_km_from_ground_zero"] = float(thir.distance_bearing(*zero, b["lat"], b["lon"])[0])
    out["twin_minutes_between"] = (dt.datetime.fromisoformat(b["time"]) - dt.datetime.fromisoformat(a["time"])).total_seconds() / 60
    best = min(json.load(open(WIND))["heights"], key=lambda q: q["miss_km"])
    two = [h for h in out["deep_hits"]]
    out["deep_hits_apart_km"] = float(thir.distance_bearing(two[0]["lat"], two[0]["lon"], two[1]["lat"], two[1]["lon"])[0]) if len(two) == 2 else None
    out["twin_carried_by_the_wind"] = dict(best_top_km=best["top_km"], miss_km=best["miss_km"])
    np.savez_compressed(DER / "lookalike_views.npz", t=np.stack([v[0] for v in views]), x=np.arange(-HALF[0], HALF[0] + 1, STEP), y=np.arange(-HALF[1], HALF[1] + 1, STEP))
    json.dump(out, open(RES / "lookalikes.json", "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "hits"}, indent=1))
    for h in hits:
        print(h["time"], h["site"], f"{h['depth_k']:.0f} K, {h['area_km2']:.0f} km2, view {h['view']:.0f}", "similar" if h["similar_as_in_test_2"] else "")


if __name__ == "__main__":
    {"cut": cut, "wind": wind}.get((sys.argv + [""])[1], main)()
