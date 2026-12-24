"""What did the same place look like on the other days? Natural clouds near Lop Nur on 14, 15 and 17 October 1980.

    python code/other_days.py        -> results/other_days.json, data/derived/site_views.npz (figure 2)

The passes are parts of 500 scan lines, cut unchanged out of six THIR files (data/raw/other_days/). They were known before any
rule was written, so nothing here is a test. The program measures what a hostile review found in them: a natural cloud near
ground zero on the day before the test, and more natural patches per area than in the second estimate for Test 3.
"""
import concurrent.futures as cf
import csv
import json
import pathlib

import numpy as np
from scipy.ndimage import label
from scipy.spatial import cKDTree

import patches
import scene
import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW, DER = ROOT / "data" / "raw", ROOT / "data" / "derived"
GZ = (40.719, 89.651)
LAT, LON = np.arange(38.3, 42.71, 0.05), np.arange(86.8, 94.21, 0.06)          # frame of figure 2
SITE = (40.6, 90.5)
TOP = 9.5                      # km, height for which places are moved for the slanted view; the same for all clouds
MAX_VIEW = 72.0                # degrees, as in the second estimate
NEAR = 300.0                   # km from ground zero


def fit(path):
    o = thir.read(path)
    return scene.register(o, scene.daytime(o), scene.Terrain())


def look(job):
    """One pass: its small picture for figure 2, its patches, the area it shows."""
    path, offset, north = job
    o, terrain = thir.read(path), scene.Terrain()
    rows, t = scene.daytime(o), None
    t = o.t115[rows]
    la, lo, vz, _, _ = scene.positions(o, rows, offset=offset, north_km=north)
    ok = np.isfinite(la) & (vz < 76) & np.isfinite(t)
    k = np.cos(np.radians(SITE[0]))
    d, i = cKDTree(np.c_[la[ok], lo[ok] * k]).query(np.c_[np.repeat(LAT, len(LON)), np.tile(LON, len(LAT)) * k], distance_upper_bound=0.3)
    picture = np.where(np.isfinite(d), t[ok][np.where(np.isfinite(d), i, 0)], 0).reshape(len(LAT), len(LON))
    near = np.where(ok, thir.distance_bearing(*SITE, la, lo)[0], 9e9)
    r = np.unravel_index(near.argmin(), near.shape)
    shows = (picture > 0).mean() >= 0.9 and near[r] <= 60
    g = patches.to_grid(o, offset, north, terrain)
    found = patches.find(g)[0]
    j, i = np.round((np.array([p["y"] for p in found]) - patches.Y[0]) / patches.CELL).astype(int), np.round((np.array([p["x"] for p in found]) - patches.X[0]) / patches.CELL).astype(int)
    for p, b, a in zip(found, j, i):
        p["bearing_to_satellite"] = float(g["az"][b, a])
        p["time"] = (o.start + np.timedelta64(int(p["sec"]), "s").astype(object)).strftime("%d %B, %H:%M").lstrip("0")
    seen = float((np.isfinite(g["t"]) & (g["vza"] <= MAX_VIEW)).sum() * patches.CELL ** 2)
    return dict(orbit=o.orbit, label=f"{o.when(rows[r[0]]):%d %B, %H:%M}".lstrip("0"), shows=bool(shows), picture=np.round(picture * 10).astype(np.uint16), found=found, seen_km2=seen)


def place(p):
    """Where the cloud is from ground zero: as seen in the image, and moved toward the satellite for a top at 9.5 km."""
    a = thir.distance_bearing(*GZ, p["lat"], p["lon"])
    q = thir.destination(p["lat"], p["lon"], p["bearing_to_satellite"], TOP * np.tan(np.radians(p["vza"])))
    b = thir.distance_bearing(*GZ, *q)
    return dict(lat=p["lat"], lon=p["lon"], km=float(a[0]), bearing=float(a[1]) % 360, true_lat=float(q[0]), true_lon=float(q[1]), true_km=float(b[0]), true_bearing=float(b[1]) % 360)


def density(folder, blurred):
    """Natural patches per million km2 in the second estimate for Test 3 (afternoon passes of TIROS-N and NOAA-7)."""
    sets = ("TIROS-N_asc", "NOAA-07_asc")
    area = 0.0
    for f in sorted(folder.glob("*.npz")):
        z = np.load(f)
        if str(z["set"]) in sets:
            area += float((z["state"] > 0).sum()) * patches.CELL ** 2
    q = [r for r in csv.DictReader(open(DER / "avhrr_patches.csv")) if r["set"] in sets and r["blurred"] == str(blurred) and float(r["vza"]) <= MAX_VIEW]
    return dict(million_km2=area / 1e6, strict=sum(r["isolated"] == "True" for r in q), loose=sum(r["isolated_loose"] == "True" for r in q),
                strict_per_million_km2=sum(r["isolated"] == "True" for r in q) / area * 1e6, loose_per_million_km2=sum(r["isolated_loose"] == "True" for r in q) / area * 1e6)


def main():
    files = sorted((RAW / "other_days").glob("*.TAP"))
    real = next(RAW.glob("*_o09992_*.TAP"))
    obs = json.load(open(scene.RESULTS / "observation.json"))
    with cf.ProcessPoolExecutor(4) as ex:
        regs = list(ex.map(fit, files))
        good = [r for r in regs if r and not r["at_limit"] and r["r2"] >= 0.2]                  # the rule of Test 3
        usual = float(np.median([r["offset"] for r in good])), float(np.median([r["north_km"] for r in good]))
        jobs = [(f, *((r["offset"], r["north_km"]) if r in good else usual)) for f, r in zip(files, regs)]
        views = list(ex.map(look, jobs + [(real, obs["registration"]["offset"], obs["registration"]["north_km"])]))
    out = dict(registration=[dict(orbit=v["orbit"], own=r in good, offset=j[1], north_km=j[2], r2=r["r2"] if r else None) for v, r, j in zip(views, regs, jobs)], passes=[])
    cloud = obs["patch"]
    us = next(p for p in views[-1]["found"] if thir.distance_bearing(p["lat"], p["lon"], cloud["lat"], cloud["lon"])[0] < 1)
    here = place(us)
    natural = []
    for v in sorted(views, key=lambda v: v["orbit"]):
        mine = [p for p in v["found"] if p is not us]
        natural += [p for p in mine if p["vza"] <= MAX_VIEW]
        close = []
        for p in mine:
            q = place(p)
            if q["km"] <= NEAR:
                close.append({**q, **{k: p[k] for k in ("time", "area_km2", "depth_k", "t_min", "ring_clear", "isolated", "isolated_loose", "vza")},
                              "km_from_the_place_of_the_cloud": float(thir.distance_bearing(q["true_lat"], q["true_lon"], here["true_lat"], here["true_lon"])[0])})
        out["passes"].append(dict(orbit=v["orbit"], label=v["label"], shows_the_site=v["shows"], patches=len(mine), strict=sum(p["isolated"] for p in mine), loose=sum(p["isolated_loose"] for p in mine), near_ground_zero=close))
    # 15 October: the cloud nearest to ground zero in the first pass, the one nearest to the place of the candidate in the second, and the most isolated one
    early, late = ([q for p in out["passes"] if p["label"] == name for q in p["near_ground_zero"]] for name in ("15 October, 04:32", "15 October, 06:15"))
    a, b = min(early, key=lambda q: q["true_km"]), min(late, key=lambda q: q["km_from_the_place_of_the_cloud"])
    d, brg = thir.distance_bearing(a["true_lat"], a["true_lon"], b["true_lat"], b["true_lon"])
    minutes = (int(b["time"][-5:-3]) - int(a["time"][-5:-3])) * 60 + int(b["time"][-2:]) - int(a["time"][-2:])
    out["day_before"] = dict(first=a, second=b, moved_km=float(d), moved_bearing=float(brg) % 360, minutes=minutes, speed_m_s=float(d * 1000 / minutes / 60),
                             most_isolated=max(early + late, key=lambda q: q["ring_clear"]))
    # natural patches per area: this satellite against the second estimate
    area = sum(v["seen_km2"] for v in views)
    s, l = sum(p["isolated"] for p in natural), sum(p["isolated_loose"] for p in natural)
    out["density"] = dict(nimbus_7=dict(passes=len(views), million_km2=area / 1e6, strict=int(s), loose=int(l), strict_per_million_km2=s / area * 1e6, loose_per_million_km2=l / area * 1e6),
                          second_estimate=density(DER / "avhrr_passes", 0), second_estimate_blurred=density(DER / "avhrr_passes", 1))
    # other clouds in the image of 16 October (groups of three samples or more, up to the edge of the disc): how far is the next one?
    o = thir.read(real)
    rows = scene.daytime(o)
    t = o.t115[rows]
    la, lo, vz, _, _ = scene.positions(o, rows, offset=obs["registration"]["offset"], north_km=obs["registration"]["north_km"])
    c = obs["corrected"]
    far, brg = thir.distance_bearing(c["centre_lat"], c["centre_lon"], la, lo)
    out["same_image"] = {}
    for name, limit in (("at_or_below_285", 285), ("at_or_below_270", 270), ("at_or_below_245", 245), ("as_cold_as_the_cloud", obs["as_filed"]["t_min"])):
        lab, _ = label((t <= limit) & (vz < 80) & (far > 90), structure=np.ones((3, 3)))          # the cloud itself ends within 90 km of its centre
        m = np.isin(lab, np.where(np.bincount(lab.ravel()) >= 3)[0][1:])
        k = np.unravel_index(np.where(m, far, 9e9).argmin(), far.shape)
        out["same_image"][name] = dict(km=float(far[k]), kelvin=float(t[k]), lat=float(la[k]), lon=float(lo[k]), view_zenith=float(vz[k]), bearing=float(brg[k]) % 360)
    json.dump(out, open(ROOT / "results" / "other_days.json", "w"), indent=1)
    show = sorted((v for v in views if v["shows"]), key=lambda v: v["orbit"])
    np.savez_compressed(DER / "site_views.npz", lat=LAT, lon=LON, orbit=[v["orbit"] for v in show], label=[v["label"] for v in show], t=np.stack([v["picture"] for v in show]))
    return out


if __name__ == "__main__":
    r = main()
    for q in r["registration"]:
        print("registration", q)
    for p in r["passes"]:
        print(p["orbit"], p["label"], "site shown" if p["shows_the_site"] else "site not shown", "| patches", p["patches"], "strict", p["strict"], "loose", p["loose"])
        for q in p["near_ground_zero"]:
            print("     near ground zero:", {k: (round(v, 2) if isinstance(v, float) else v) for k, v in q.items()})
    print("day before:", {k: (round(v, 1) if isinstance(v, float) else v) for k, v in r.get("day_before", {}).items() if k not in ("first", "second")})
    for k, v in r["density"].items():
        print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in v.items()})
    print("same image:", {k: {a: round(b, 1) for a, b in v.items()} for k, v in r["same_image"].items()})
