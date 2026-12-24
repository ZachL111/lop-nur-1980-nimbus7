"""Test 1b: was the air at cirrus height moist enough for a natural cloud?

    python code/test1_moisture.py samples     humidity at the natural patches and on ordinary clear days (ERA5) -> data/derived/moisture_samples.csv
    python code/test1_moisture.py threshold   uses only that small file -> results/test1_moisture_rule.json   (committed before the next step)
    python code/test1_moisture.py cloud       humidity at the cloud and along its path (ERA5) -> data/derived/moisture_cloud.json
    python code/test1_moisture.py run         -> results/test1_moisture.json

The measure and the rule are those of PREDICTIONS.md.
"""
import csv
import datetime as dt
import json
import pathlib
import sys

import numpy as np

import patches
import placebo
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
DER, RES = ROOT / "data" / "derived", ROOT / "results"
TOP = 9.5                                            # km, height used for the parallax and for the drift
BOX = (36.0, 47.0, 76.0, 112.0)
MAX_GROUND = 3000.0                                  # m
LEAST = 40                                           # natural patches needed for a measured ratio
STARTING = {"dry": (0.70, 0.15), "moist": (0.30, 0.85)}


def true_place(lat, lon, vza, az, top=TOP):
    return thir.destination(lat, lon, az, top * np.tan(np.radians(vza)))


def natural_patches():
    """Loosely isolated patches of all Test 3 passes inside the box, moved for the parallax of a 9.5 km top."""
    import scene
    terrain = scene.Terrain()
    ground = terrain.at(terrain.z, patches.GLAT, patches.GLON)
    passes = {}
    for r in csv.DictReader(open(DER / "patches.csv")):
        if r["isolated_loose"] != "True" or r["start"][:10] == placebo.TEST_DAY:
            continue
        lat, lon = float(r["lat"]), float(r["lon"])
        if not (BOX[0] <= lat <= BOX[1] and BOX[2] <= lon <= BOX[3]):
            continue
        j, i = placebo.site_cell(lat, lon)
        if not ground[j, i] < MAX_GROUND:
            continue
        o = int(r["orbit"])
        if o not in passes:
            passes[o] = placebo.load_pass(DER / "passes" / f"{o:05d}.npz")
        p = passes[o]
        la, lo = true_place(lat, lon, p["vza"][j, i], p["az"][j, i])
        when = p["start"] + dt.timedelta(seconds=float(r["sec"]))
        yield dict(kind="patch", orbit=o, site="", when=when, lat=float(la), lon=float(lo), depth=float(r["depth_k"]), strict=r["isolated"] == "True")


def ordinary_days():
    """The place that air at 9.5 km reaches in every trial that counts and has no patch in its area."""
    k = list(winds.HEIGHTS).index(TOP)
    n = len(winds.HEIGHTS)
    ends = {(int(r[0]), r[1]): (r[2], float(r[3 + k]), float(r[3 + n + k])) for r in list(csv.reader(open(DER / "endpoints.csv")))[1:]}
    where = {s: (la, lo) for s, _, la, lo in placebo.SITES}
    for r in csv.DictReader(open(RES / "test3_trials.csv")):
        if r["day"] == placebo.TEST_DAY or float(r["seen"]) < placebo.SEEN or float(r["clear"]) < placebo.CLEAR:
            continue
        if float(r["strict"]) > 0 or float(r["loose"]) > 0:
            continue
        when, e, m = ends[int(r["orbit"]), r["site"]]
        la, lo = thir.destination(*where[r["site"]], np.degrees(np.arctan2(e, m)), np.hypot(e, m))
        yield dict(kind="clear", orbit=int(r["orbit"]), site=r["site"], when=dt.datetime.fromisoformat(when), lat=float(la), lon=float(lo), depth=0.0, strict=False)


def _measure(job):
    import moisture
    hour, items = job
    return [dict(q, hour=hour.isoformat(), **dict(zip(("rh_max", "cloud_max", "rh_median"), moisture.metric(q["lat"], q["lon"], hour)))) for q in items]


def samples():
    import concurrent.futures as cf

    import era5
    import moisture
    items = list(natural_patches()) + list(ordinary_days())
    by = {}
    for q in items:
        by.setdefault(moisture.whole_hour(q["when"]), []).append(q)
    print(len(items), "places,", len(by), "hours")
    era5.fetch_many([(v, h) for h in by for v in ("t", "q", "z", "cc")])
    with cf.ProcessPoolExecutor(6) as ex:
        rows = [r for part in ex.map(_measure, sorted(by.items(), key=lambda a: a[0])) for r in part]
    with open(DER / "moisture_samples.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["kind", "orbit", "site", "hour", "lat", "lon", "depth_k", "strict", "rh_max", "cloud_max", "rh_median"])
        for r in rows:
            w.writerow([r["kind"], r["orbit"], r["site"], r["hour"], f"{r['lat']:.3f}", f"{r['lon']:.3f}", f"{r['depth']:.1f}", r["strict"],
                        f"{r['rh_max']:.2f}", f"{r['cloud_max']:.3f}", f"{r['rh_median']:.2f}"])


def threshold():
    R = list(csv.DictReader(open(DER / "moisture_samples.csv")))
    pick = lambda kind: np.array([float(r["rh_max"]) for r in R if r["kind"] == kind])
    nat, clear = pick("patch"), pick("clear")
    out = dict(natural_patches=len(nat), ordinary_clear_days=len(clear), measured=len(nat) >= LEAST)
    limit = float(np.percentile(nat, 20)) if len(nat) else float("nan")
    k = lambda a, dry: int((a < limit).sum() if dry else (a >= limit).sum())
    share = lambda a, dry: (k(a, dry) + 0.5) / (len(a) + 1)
    out["threshold_rh_percent"] = limit
    for name, dry in (("dry", True), ("moist", False)):
        c, n = (share(clear, dry), share(nat, dry)) if out["measured"] else STARTING[name]
        out[name] = dict(share_of_clear_days=c, share_of_natural_patches=n, ratio=c / n)
    q = lambda a: [float(v) for v in np.percentile(a, [5, 20, 50, 80, 95])]
    out["natural_percentiles_5_20_50_80_95"], out["clear_percentiles_5_20_50_80_95"] = q(nat), q(clear)
    strict = np.array([float(r["rh_max"]) for r in R if r["kind"] == "patch" and r["strict"] == "True"])
    out["strict_patches"] = dict(n=len(strict), median=float(np.median(strict)) if len(strict) else None, below_threshold=int((strict < limit).sum()))
    # how well the measure separates the two groups: chance that a natural patch has the moister air
    out["separation"] = float((nat[:, None] > clear[None]).mean() + 0.5 * (nat[:, None] == clear[None]).mean())
    json.dump(out, open(RES / "test1_moisture_rule.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


def cloud():
    import era5
    import moisture
    import test1_wind as t1
    if not (RES / "test1_moisture_rule.json").exists():
        sys.exit("the threshold comes first")
    obs = json.load(open(RES / "observation.json"))
    day = dt.datetime(1980, 10, 16)
    image = day + dt.timedelta(hours=6, minutes=34, seconds=15)
    hours = [day + dt.timedelta(hours=h) for h in (4, 5, 6, 7)]
    era5.fetch_many([(v, h) for h in hours for v in ("t", "q", "z", "cc", "ciwc")])
    air = t1.SmallAir("19801016")
    la, lo = t1.observed(np.array([TOP]), obs)
    near = moisture.whole_hour(image)
    m = moisture.metric(float(la[0]), float(lo[0]), near)
    out = dict(place=[float(la[0]), float(lo[0])], hour=near.isoformat(), rh_max=m[0], cloud_max=m[1], rh_median=m[2], path=[])
    for h in hours:
        a, b, _, _ = winds.paths(air, la, lo, np.array([TOP]), image, (h - image).total_seconds(), step=300.0, vertical=True)
        r = moisture.metric(float(a[0]), float(b[0]), h)
        near_ = thir.distance_bearing(float(a[0]), float(b[0]), *np.meshgrid(era5.LAT, era5.LON, indexing="ij"))[0] <= moisture.NEAR
        z = era5.field("z", h) / 9.80665
        ice = era5.field("ciwc", h)
        out["path"].append(dict(hour=h.isoformat(), lat=float(a[0]), lon=float(b[0]), rh_max=r[0], cloud_max=r[1], rh_median=r[2],
                                ice_max_mg_per_kg=float(1e6 * ice[near_[None] & (z >= 8000) & (z <= 11000)].max())))
    # the profile above the cloud, for the figure and the text
    t, q, z = (era5.field(v, near) for v in "tqz")
    j, i = int(round((out["place"][0] - era5.LAT[0]) / 0.25)), int(round((out["place"][1] - era5.LON[0]) / 0.25))
    out["profile"] = [dict(hpa=float(p), km=float(z[k, j, i] / 9806.65), kelvin=float(t[k, j, i]), rh_ice=float(moisture.rh_ice(q[k, j, i], t[k, j, i], p * 100)))
                      for k, p in enumerate(era5.P) if 100 <= p <= 850]
    json.dump(out, open(DER / "moisture_cloud.json", "w"), indent=1)


def run():
    rule = json.load(open(RES / "test1_moisture_rule.json"))
    c = json.load(open(DER / "moisture_cloud.json"))
    limit = rule["threshold_rh_percent"]
    values = [c["rh_max"]] + [p["rh_max"] for p in c["path"]]
    dry = all(v < limit for v in values)
    name = "dry" if dry else "moist"
    R = list(csv.DictReader(open(DER / "moisture_samples.csv")))
    pos = lambda kind: float(np.mean([float(r["rh_max"]) < c["rh_max"] for r in R if r["kind"] == kind]))
    out = dict(rh_max_at_cloud=c["rh_max"], threshold=limit, along_path=[p["rh_max"] for p in c["path"]], too_dry_for_cirrus=dry, result=name,
               ratio=rule[name]["ratio"], share_of_natural_patches_drier=pos("patch"), share_of_clear_days_drier=pos("clear"),
               era5_cloud_fraction=max(p["cloud_max"] for p in c["path"]), era5_cloud_ice_mg_per_kg=max(p["ice_max_mg_per_kg"] for p in c["path"]))
    json.dump(out, open(RES / "test1_moisture.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"samples": samples, "threshold": threshold, "cloud": cloud, "run": run}[sys.argv[1]]()
