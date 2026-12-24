"""What if the areas in which a cloud should appear are not smoothed?

    python code/plain_areas.py        -> results/plain_areas.json

The rules ask for the smallest area that holds 90 % (Test 3) or 95 % (Test 2) of the possible places. The programs draw the places at
random, count them on the 10 km grid and smooth this map by one cell, to calm the noise. The smoothing was there from the first commit on,
but the rules in words do not mention it, and it makes the areas larger. We noticed it when the areas of an independent count came out
smaller (review/recount/). Here the areas are drawn again without it, from more random places, so that everybody can see what it changes.
The results of the tests stay as they are.
"""
import concurrent.futures as cf
import csv
import functools
import json
import pathlib

import numpy as np

import patches
import placebo
import test1_wind as t1
import test2_before as t2
import test2_hirs
import test2_version7 as v7
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
DER, RES = ROOT / "data" / "derived", ROOT / "results"
PLACES_3, PLACES_2 = 100000, 50000
SMOOTHED = winds.predicted_area


def plain():
    """From here on this process draws its areas without the smoothing."""
    winds.gaussian_filter = t1.gaussian_filter = lambda h, s: h
    winds.predicted_area = functools.partial(SMOOTHED, n=PLACES_3)


def test3():
    ends, plist = {}, {}
    for r in list(csv.reader(open(DER / "endpoints.csv")))[1:]:
        ends.setdefault(int(r[0]), {})[r[1]] = [r[2]] + [float(v) for v in r[3:]]
    for r in csv.DictReader(open(DER / "patches.csv")):
        q = {k: float(r[k]) for k in ("x", "y", "depth_k", "area_km2")}
        q.update(isolated=r["isolated"] == "True", isolated_loose=r["isolated_loose"] == "True")
        plist.setdefault(int(r["orbit"]), []).append(q)
    jobs = [(str(f), ends[int(f.stem)], plist.get(int(f.stem), [])) for f in sorted((DER / "passes").glob("*.npz")) if int(f.stem) in ends]
    with cf.ProcessPoolExecutor(8, initializer=plain) as ex:
        T = [t for r in ex.map(placebo._trials_of_pass, jobs) for t in r]
    real = next(t for t in T if t["orbit"] == placebo.TEST_ORBIT and t["site"] == "S00")
    T = [t for t in T if t["day"] != placebo.TEST_DAY]

    def rate(clear, depth):
        use = [t for t in T if t["seen"] >= placebo.SEEN and t[clear] >= placebo.CLEAR]
        d = np.array([t[depth] for t in use])
        hit = d >= patches.PEAK
        return dict(trials=len(use), hits=int(hit.sum()), rate=float(hit.mean()), upper95=placebo.upper_limit(np.array([t["day"] for t in use]), hit, np.ones(len(use), int)),
                    deepest=float(d.max()), hits_60K=int((d >= 60).sum())), use
    (main, use), (loose, _) = rate("clear", "strict"), rate("clear_loose", "loose")
    old = json.load(open(RES / "test3_placebo.json"))
    area = float(np.median([t["area_km2"] for t in use]))
    return dict(primary=main, loose=loose, median_area_km2=area, smaller_by=1 - area / old["median_area_km2"],
                real_scene=dict(area_km2=real["area_km2"], clear=real["clear"], holds_our_cloud=real["strict"] > 0))


def test2():
    """The search areas of the two NOAA-6 passes, with version 7 of the record and version 5.3 where that shows more."""
    plain()
    air = t1.SmallAir("19801016")
    s7, s5 = v7.read("19801016"), t2.read("19801016", "des")
    g7, g5 = t2.to_grid(s7), t2.to_grid(s5)
    steps = t1.upwind_cloud(air, json.load(open(RES / "observation.json")), n=PLACES_2)
    out = []
    for hour in [h for h in t2.pass_times(g7) if h < t2.LAST]:
        g, _, _ = v7.together(g7, g5, hour)
        g["vza"], g["az"], _ = v7.view(s7, hour)
        g["around"] = patches.surroundings(g["tz"])
        q, _ = t2.one_pass(g, steps, hour, t2.CANDIDATE_KM2)
        out.append(dict(pass_time=q["pass_time"], area_km2=q["area_km2"], visible=q["visible"], greatest_contrast=q["greatest_contrast"], cold_patches=len(q["groups"])))
    return out


def test2_second_instrument():
    """The same for HIRS on NOAA-6, by its rule as first written and by the corrected one."""
    plain()
    steps = t1.upwind_cloud(t1.SmallAir("19801016"), json.load(open(RES / "observation.json")), n=PLACES_2)
    s, look, f = t2.read("19801016", "des"), test2_hirs.pattern(), np.load(test2_hirs.SMALL)
    passes = []
    for k in range(len(f["files"])):
        p = {key: f[f"{key}_{k}"] for key in ("lat", "lon", "t", "hour", "edge", "line")}
        hour = float(p["hour"][np.nanmin(thir.distance_bearing(41.3, 89.2, p["lat"], p["lon"])[0], axis=1).argmin()])
        q = test2_hirs.views({key: v[np.abs(p["hour"] - hour) < 0.12] for key, v in p.items()})
        j, i = np.clip(t2.nearest(s["lat"], q["lat"]), 0, len(s["lat"]) - 1), np.clip(t2.nearest(s["lon"], q["lon"]), 0, len(s["lon"]) - 1)
        passes.append(test2_hirs.judge(q, steps, hour, look, clear=s["clear"][j, i])[0]["rules"])
    out = {}
    for name in ("as_written", "corrected"):
        found, seen = [c for p in passes for c in p[name]["cold_views"]], passes[-1][name]["seen"]
        out[name] = dict(seen_in_the_last_pass=seen, cold_views=len(found), as_cold_as_our_cloud=sum(c["similar"] for c in found),
                         result="FAIL" if any(c["similar"] for c in found) else "PASS" if seen >= test2_hirs.NEED and not found else "UNCLEAR")
    return out


def main():
    with cf.ProcessPoolExecutor(2) as ex:
        two, second = ex.submit(test2), ex.submit(test2_second_instrument)
        out = dict(test3=test3(), test2=two.result(), test2_second_instrument=second.result())
    json.dump(out, open(RES / "plain_areas.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
