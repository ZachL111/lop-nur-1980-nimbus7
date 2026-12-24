"""Was a natural cloud already there one orbit earlier? A check of the one half in the ratio of Test 2. Rule: Addendum 8 of PREDICTIONS.md.

    python code/earlier_pass.py look     needs the THIR orbit files (code/fetch_thir.py) and ERA5 (no account) -> data/derived/earlier_pass.csv
    python code/earlier_pass.py          uses only that small file -> results/earlier_pass.json

The ratio of Test 2 supposes that nature passes the test in one case of two. Nobody had measured that. On many days two passes of Nimbus 7
show the region, about 104 minutes apart. So for a natural cloud in the second image one can ask what Test 2 asks for our cloud: was the
area from which the wind could have brought it clear in the image before? The answer enters neither the test nor the odds.
"""
import concurrent.futures as cf
import csv
import datetime as dt
import json
import pathlib
import re
import sys

import numpy as np

import patches
import placebo
import scene
import scorecard
import test1_moisture as moisture
import test1_wind as t1
import test2_before as t2
import thir
import verdict
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
DER, RES = ROOT / "data" / "derived", ROOT / "results"
REVIEWER = (0.55, 0.65)                              # the same share after the gap of Test 2, counted by a separate session on images of NOAA-6 (review/verdict/report_science.md)
NEED = 0.80                                          # share of the area that must be seen, and seen clear
GAP = (90.0, 120.0)                                  # minutes between the two passes


def natural():
    """The natural clouds of the moisture test, with the place where the image shows them."""
    terrain = scene.Terrain()
    ground = terrain.at(terrain.z, patches.GLAT, patches.GLON)
    out = []
    for r in csv.DictReader(open(DER / "patches.csv")):
        lat, lon = float(r["lat"]), float(r["lon"])
        if r["isolated_loose"] != "True" or r["start"][:10] == placebo.TEST_DAY or not (moisture.BOX[0] <= lat <= moisture.BOX[1] and moisture.BOX[2] <= lon <= moisture.BOX[3]):
            continue
        if ground[placebo.site_cell(lat, lon)] < moisture.MAX_GROUND:
            out.append(dict(orbit=int(r["orbit"]), when=dt.datetime.fromisoformat(r["start"]) + dt.timedelta(seconds=float(r["sec"])), lat=lat, lon=lon, vza=float(r["vza"]),
                            depth=float(r["depth_k"]), strict=r["isolated"] == "True"))
    if len(out) != len(list(moisture.natural_patches())):
        raise SystemExit("not the natural clouds of the moisture test")
    return out


def time_there(g, start, lat, lon):
    """When this pass scanned the latitude of the cloud."""
    j, _ = placebo.site_cell(lat, lon)
    s = g["sec"][max(j - 10, 0):j + 11]
    return start + dt.timedelta(seconds=float(np.nanmedian(s))) if np.isfinite(s).any() else None


def upwind(air, q, az, then, n=20000, seed=290):
    """Parcels at the time of the earlier pass, as test1_wind.upwind_cloud makes them for our cloud."""
    rng = np.random.default_rng(seed)
    h = rng.uniform(7.0, 12.0, n)
    la, lo = thir.destination(np.full(n, q["lat"]), np.full(n, q["lon"]), az, h * np.tan(np.radians(q["vza"])))
    e, m = rng.normal(0, np.hypot(25.0, winds.SD_IMAGE[0]), n), rng.normal(0, np.hypot(25.0, winds.SD_IMAGE[1]), n)
    la, lo = thir.destination(la, lo, np.degrees(np.arctan2(e, m)), np.hypot(e, m))
    du, dv = rng.normal(0, winds.SD_WIND, n), rng.normal(0, winds.SD_WIND, n)
    la, lo, h, _ = winds.paths(air, la, lo, h, q["when"], (then - q["when"]).total_seconds(), step=900.0, du=du, dv=dv)
    return la, lo, h


def hours_of(a, b):
    first = a.replace(minute=0, second=0, microsecond=0)
    return [first + dt.timedelta(hours=k) for k in range(int((b - first).total_seconds() // 3600) + 2)]


def one_year(job):
    files, cases, blind = job
    grids = {g[0]: g for g in map(placebo._safe_grid, files) if g}
    stack = np.stack([g[2]["t"] for g in grids.values()])
    seen = np.isfinite(stack).sum(0)
    with np.errstate(all="ignore"):
        ref = np.where(seen >= placebo.REF_MIN, np.nanpercentile(stack, placebo.REF_PCT, axis=0), np.nan)
    out = []
    for q in cases:
        if q["orbit"] - 1 not in grids or q["orbit"] not in grids:
            continue
        (_, start, g), now = grids[q["orbit"] - 1], grids[q["orbit"]][2]
        then = time_there(g, start, q["lat"], q["lon"])
        if then is None or not GAP[0] <= (q["when"] - then).total_seconds() / 60 <= GAP[1]:
            continue
        d = (g["t"] - ref)[(g["z"] < placebo.MAX_Z_OFFSET) & np.isfinite(g["t"]) & np.isfinite(ref)]
        if len(d) < 2000:
            continue
        g = {**g, "clear": ref + float(np.percentile(d, 70))}
        air = winds.Air(hours_of(then, q["when"]), z_hour=hours_of(then, q["when"])[1])
        la, lo, h = upwind(air, q, float(now["az"][placebo.site_cell(q["lat"], q["lon"])]), then)
        area, own = t1.area(*t2.seen_from(g, la, lo, h)), np.isfinite(g["t"])
        row = dict(orbit=q["orbit"], day=q["when"].strftime("%Y-%m-%d"), lat=round(q["lat"], 2), lon=round(q["lon"], 2), depth_k=round(q["depth"], 1), strict=q["strict"],
                   minutes=round((q["when"] - then).total_seconds() / 60, 1), area_km2=float(area.sum() * patches.CELL ** 2), seen=round(float(own[area].mean()), 3))
        if not blind:
            found, con = t2.groups(g, area, own)
            hidden = own & ((con >= t2.HIDDEN) | (g["clear"] - g["t"] >= t2.HIDDEN))
            row.update(clear=round(float((own & ~hidden)[area].mean()), 3), cold_patches=len(found), deepest_k=round(found[0]["depth_k"], 1) if found else 0.0)
        out.append(row)
    return out


def look(blind=False, only=None, year=""):
    import era5
    cases = natural() if only is None else only
    files = sorted(map(str, placebo.EXT.glob(f"Nimbus7-THIRCLDT_{year}*.TAP")))
    there = {int(re.search(r"_o(\d+)_", f)[1]) for f in files}
    with cf.ProcessPoolExecutor(6) as ex:
        regs = list(ex.map(placebo._reg, files))                                    # the fit to the terrain, as in Test 3
        fits = {f: r for f, r, _ in regs if r and not r["at_limit"] and r["r2"] >= 0.2}
        middle = float(np.median([r["offset"] for r in fits.values()])), float(np.median([r["north_km"] for r in fits.values()]))
        need, jobs = [], {}
        for q in cases:
            if q["orbit"] - 1 not in there:
                continue
            hours = hours_of(q["when"] - dt.timedelta(minutes=105), q["when"])
            need += [(v, k) for v in ("u", "v", "z") for k in hours]
        era5.fetch_many(sorted(set(need)))
        for f in files:
            r = fits.get(f)
            jobs.setdefault(pathlib.Path(f).name.split("_")[1][:4], []).append((f, r["offset"], r["north_km"]) if r else (f, *middle))
        rows = [q for part in ex.map(one_year, [(v, [q for q in cases if str(q["when"].year) == y], blind) for y, v in jobs.items()]) for q in part]
    print(len(cases), "natural clouds,", len(rows), "with the pass before at hand,", sum(r["seen"] >= NEED for r in rows), "where it shows enough of the area")
    if not blind:
        with open(DER / "earlier_pass.csv", "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
    return rows


def share(rows, draws=10000, seed=8):
    """How often nature passes: no cold patch, and enough of the area seen clear. Range: whole days resampled."""
    good = np.array([float(r["clear"]) >= NEED and int(r["cold_patches"]) == 0 for r in rows])
    days = np.array([r["day"] for r in rows])
    u = np.unique(days)
    h, n = np.array([good[days == d].sum() for d in u]), np.array([(days == d).sum() for d in u])
    pick = np.random.default_rng(seed).integers(0, len(u), (draws, len(u)))
    low, high = np.percentile(h[pick].sum(1) / n[pick].sum(1), [2.5, 97.5])
    return dict(clouds=len(rows), days=len(u), passed=int(good.sum()), cold_patch_there=int(sum(int(r["cold_patches"]) > 0 for r in rows)), share=float(good.mean()), low=float(low), high=float(high))


def main():
    rows = [r for r in csv.DictReader(open(DER / "earlier_pass.csv")) if float(r["seen"]) >= NEED]
    v, noaa = json.load(open(RES / "verdict.json")), json.load(open(RES / "summary.json"))["noaa6_second"]["hours_before_our_image"]
    used = v["factors"]["image before the test (Test 2)"]
    between = float(np.mean([float(r["minutes"]) for r in rows]) / 60)
    out = dict(natural_clouds=len(natural()), hours_between=between, hours_in_test_2=noaa, assumed=0.95 / used, all=share(rows), strict=share([r for r in rows if r["strict"] == "True"]))
    chance = lambda odds: odds / (1 + odds)
    for name in ("all", "strict"):
        q = out[name]
        for key in ("share", "low", "high"):
            q[f"{key}_after_the_gap_of_test_2"] = 1 - (1 - q[key]) ** (noaa / between)          # clouds come and go at a steady rate
        ratio = 0.95 / q["share_after_the_gap_of_test_2"]
        q.update(ratio=ratio, central=chance(v["central_odds"] / used * ratio), least=chance(v["least_odds"] / verdict.careful(used) * verdict.careful(ratio)))
        q["central_if_seen_less"] = scorecard.with_seen_less(q["central"])
    ratio = 0.95 / REVIEWER[1]
    q = out["counted_by_a_reviewer"] = dict(low=REVIEWER[0], high=REVIEWER[1], central=chance(v["central_odds"] / used * ratio), least=chance(v["least_odds"] / verdict.careful(used) * verdict.careful(ratio)))
    q["central_if_seen_less"] = scorecard.with_seen_less(q["central"])
    json.dump(out, open(RES / "earlier_pass.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    look() if sys.argv[1:] == ["look"] else main()
