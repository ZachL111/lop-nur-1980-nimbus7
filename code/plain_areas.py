"""What do the tests give if they follow their rules word by word?

    python code/plain_areas.py        -> results/plain_areas.json

The programs of the tests were on GitHub before the data were opened. Two things in them are not what the words of the rules say.

1. Smoothing. The rules ask for the smallest area that holds 90 % (Test 3) or 95 % (Test 2) of the possible places. The programs draw the
   places at random, count them on the 10 km grid and smooth this map by one cell, to calm the noise. That makes the areas larger. We noticed
   it when the areas of an independent count came out smaller (review/recount/).
2. The clear scene of Test 3. The rule asks that 80 % of what was observed "outside any isolated patch" was clear. The program takes off the
   whole patch, also the part of it that lies outside the predicted area. Two reviewers found this in the last check (review/final/).

Here the tests run once more by the words, so that everybody can see what it changes. The results of the tests stay as they are.
"""
import concurrent.futures as cf
import csv
import functools
import json
import pathlib

import numpy as np

import extra_avhrr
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


def by_the_words(job):
    """One pass, as in placebo._trials_of_pass, but the clear share is counted cell by cell outside the isolated patches."""
    path, ends, plist, cells = job
    p, n = placebo.load_pass(path), len(winds.HEIGHTS)
    patch = {k: np.zeros(p["state"].shape, bool) for k in ("isolated", "isolated_loose")}
    for strict, c in cells:
        for k in ("isolated", "isolated_loose") if strict else ("isolated_loose",):
            patch[k].flat[c] = True
    out = []
    for s, _, lat, lon in placebo.SITES:
        if s not in ends:
            continue
        row = ends[s]
        mask, _ = winds.predicted_area(np.array(row[1:1 + n]), np.array(row[1 + n:]), lat, lon, p["vza"], p["az"])
        j, i = (np.round((np.array([q[k] for q in plist]) - axis[0]) / patches.CELL).astype(int) for k, axis in (("y", patches.Y), ("x", patches.X)))
        inside = [q for q, a, b in zip(plist, j, i) if mask[a, b]]
        state = {k: p["state"][mask & ~m] for k, m in patch.items()}
        clear = {k: float((v == 1).sum() / max((v > 0).sum(), 1)) for k, v in state.items()}
        out.append(dict(orbit=p["orbit"], day=p["start"].strftime("%Y-%m-%d"), site=s, area_km2=float(mask.sum() * patches.CELL ** 2), seen=float((p["state"][mask] > 0).mean()),
                        view=float(np.nanmean(p["vza"][mask])), clear=clear["isolated"], clear_loose=clear["isolated_loose"],
                        strict=max([q["depth_k"] for q in inside if q["isolated"]], default=0.0), loose=max([q["depth_k"] for q in inside if q["isolated_loose"]], default=0.0)))
    return out


def test3(word_by_word=False, smoothed=False):
    ends, plist = {}, {}
    for r in list(csv.reader(open(DER / "endpoints.csv")))[1:]:
        ends.setdefault(int(r[0]), {})[r[1]] = [r[2]] + [float(v) for v in r[3:]]
    for r in csv.DictReader(open(DER / "patches.csv")):
        q = {k: float(r[k]) for k in ("x", "y", "depth_k", "area_km2")}
        q.update(isolated=r["isolated"] == "True", isolated_loose=r["isolated_loose"] == "True")
        plist.setdefault(int(r["orbit"]), []).append(q)
    jobs = [(str(f), ends[int(f.stem)], plist.get(int(f.stem), [])) for f in sorted((DER / "passes").glob("*.npz")) if int(f.stem) in ends]
    if word_by_word:
        c, own = np.load(DER / "patch_cells.npz"), {}
        for orbit, strict, a, b in zip(c["orbit"], c["strict"], c["first"][:-1], c["first"][1:]):
            own.setdefault(int(orbit), []).append((bool(strict), c["cells"][a:b]))
        jobs = [(*job, own.get(int(pathlib.Path(job[0]).stem), [])) for job in jobs]
    with cf.ProcessPoolExecutor(8, initializer=None if smoothed else plain) as ex:
        T = [t for r in ex.map(by_the_words if word_by_word else placebo._trials_of_pass, jobs) for t in r]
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
    out = dict(primary=main, loose=loose, median_area_km2=area, smaller_by=1 - area / old["median_area_km2"],
               real_scene=dict(area_km2=real["area_km2"], clear=real["clear"], holds_our_cloud=real["strict"] > 0))
    if word_by_word:
        before = {(int(r["orbit"]), r["site"]) for r in csv.DictReader(open(RES / "test3_trials.csv")) if r["day"] != placebo.TEST_DAY
                  and float(r["seen"]) >= placebo.SEEN and float(r["clear"]) >= placebo.CLEAR and float(r["strict"]) >= patches.PEAK}
        now = {(t["orbit"], t["site"]): t for t in use if t["strict"] >= patches.PEAK}
        slanted = [t for t in use if t["view"] > 60]
        out.update(beyond_60_degrees=dict(trials=len(slanted), hits=sum(t["strict"] >= patches.PEAK for t in slanted)),
                   hits_that_drop_out=[[*k, *(round(t["clear"], 3) for t in T if (t["orbit"], t["site"]) == k)] for k in sorted(before - set(now))], hits_that_are_new=sorted(map(list, set(now) - before)),
                   list_of_hits=[[t["orbit"], t["day"], t["site"], round(t["strict"], 1), round(t["clear"], 3)] for t in now.values()])
    return out


def second_estimate():
    """The same count for the other satellites (Addendum 4), afternoon passes of TIROS-N and NOAA-7 as in the main number there."""
    ends, plist, own = {}, {}, {}
    for r in list(csv.reader(open(DER / "avhrr_endpoints.csv")))[1:]:
        ends.setdefault(int(r[0]), {})[r[1]] = [r[2]] + [float(v) for v in r[3:]]
    for r in csv.DictReader(open(DER / "avhrr_patches.csv")):
        if r["blurred"] == "0":
            plist.setdefault(int(r["orbit"]), []).append({**{k: float(r[k]) for k in ("x", "y", "depth_k", "area_km2")}, **{k: r[k] == "True" for k in ("isolated", "isolated_loose")}})
    c = np.load(DER / "avhrr_patch_cells.npz")
    for orbit, strict, a, b in zip(c["orbit"], c["strict"], c["first"][:-1], c["first"][1:]):
        own.setdefault(int(orbit), []).append((bool(strict), c["cells"][a:b]))
    files = [f for f in sorted((DER / "avhrr_passes").glob("*.npz")) if int(f.stem) in ends and str(np.load(f)["set"]) in [f"{s}_asc" for s in extra_avhrr.MAIN]]
    with cf.ProcessPoolExecutor(8, initializer=plain) as ex:
        T = [t for r in ex.map(by_the_words, [(str(f), ends[int(f.stem)], plist.get(int(f.stem), []), own.get(int(f.stem), [])) for f in files]) for t in r]
    out = {}
    for name, clear, depth in (("primary", "clear", "strict"), ("loose", "clear_loose", "loose")):
        use = [t for t in T if t["seen"] >= placebo.SEEN and t[clear] >= placebo.CLEAR]
        d = np.array([t[depth] for t in use])
        out[name] = dict(trials=len(use), hits=int((d >= patches.PEAK).sum()), rate=float((d >= patches.PEAK).mean()), deepest=float(d.max()),
                         upper95=placebo.upper_limit(np.array([t["day"] for t in use]), d >= patches.PEAK, np.ones(len(use), int)))
    return out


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
        out = dict(test3=test3(), test3_clear_by_the_words=test3(True, True), test3_word_by_word=test3(True), second_estimate_word_by_word=second_estimate(), test2=two.result(), test2_second_instrument=second.result())
    json.dump(out, open(RES / "plain_areas.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
