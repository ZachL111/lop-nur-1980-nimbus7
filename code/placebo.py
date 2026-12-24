"""Test 3: how often would nature put an isolated cold patch where a test cloud should be?

    python code/placebo.py passes      needs the THIR orbit files (code/fetch_thir.py)     -> data/derived/passes/, patches.csv
    python code/placebo.py winds       needs the internet (ERA5, no account)                -> data/derived/endpoints.csv
    python code/placebo.py trials      uses only the small derived files                    -> results/test3_placebo.json
    python code/placebo.py realwinds   needs the internet (ERA5, no account)                -> data/derived/real_endpoints.csv
    python code/placebo.py real        would the real cloud count as a hit by the same rules? -> results/real_case.json
"""
import csv
import datetime as dt
import json
import pathlib
import sys

import numpy as np

import patches
import scene
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "data" / "external" / "thir"
DER = ROOT / "data" / "derived"
SITES = [(r["site"], r["name"], float(r["lat"]), float(r["lon"])) for r in csv.DictReader(open(ROOT / "data" / "manifest" / "sites.csv"))]
TEST_ORBIT = 9992
TEST_DAY = "1980-10-16"
CLOUD_BELOW = 12.0             # K below the usual clear value: the cell counts as cloudy
REF_PCT, REF_MIN = 85, 8       # percentile and least number of passes for the usual clear temperature
SEEN, CLEAR = 0.90, 0.80       # a trial counts if this share of its area is observed / clear outside patches
MAX_Z_OFFSET = 3000.0          # m, higher ground is not used to set a pass's overall warmth


def one_pass(path):
    o = thir.read(path)
    rows = scene.daytime(o)
    if len(rows) < 100:
        return None
    terrain = scene.Terrain()
    reg = scene.register(o, rows, terrain)
    return o, reg


def _grid(job):
    path, offset, north = job
    o = thir.read(path)
    g = patches.to_grid(o, offset, north, scene.Terrain())
    return o.orbit, o.start, {k: g[k] for k in ("t", "tz", "vza", "az", "sec", "scan", "sample", "z")}


def _reg(path):
    try:
        r = one_pass(path)
    except Exception as e:
        return path, None, repr(e)
    return path, (r[1] if r else None), ""


def passes():
    import concurrent.futures as cf
    files = sorted(EXT.glob("Nimbus7-THIRCLDT_*.TAP"))
    with cf.ProcessPoolExecutor(8) as ex:
        regs = list(ex.map(_reg, map(str, files)))
    good = [r[1] for r in regs if r[1] and not r[1]["at_limit"] and r[1]["r2"] >= 0.2]
    med = float(np.median([g["offset"] for g in good])), float(np.median([g["north_km"] for g in good]))
    jobs, note = [], []
    for path, r, err in regs:
        own = bool(r and not r["at_limit"] and r["r2"] >= 0.2)
        jobs.append((path, r["offset"] if own else med[0], r["north_km"] if own else med[1]))
        note.append((pathlib.Path(path).name, own, err))
    with cf.ProcessPoolExecutor(8) as ex:
        grids = [g for g in ex.map(_safe_grid, jobs) if g]
    out, rows = DER / "passes", []
    out.mkdir(parents=True, exist_ok=True)
    for year in sorted({g[1].year for g in grids}):
        gs = [g for g in grids if g[1].year == year]
        stack = np.stack([g[2]["t"] for g in gs])
        n = np.isfinite(stack).sum(0)
        with np.errstate(all="ignore"):
            ref = np.where(n >= REF_MIN, np.nanpercentile(stack, REF_PCT, axis=0), np.nan)
        for orbit, start, g in gs:
            low = g["z"] < MAX_Z_OFFSET
            d = (g["t"] - ref)[low & np.isfinite(g["t"]) & np.isfinite(ref)]
            if len(d) < 2000:
                continue
            warm = float(np.percentile(d, 70))                     # how warm this pass is as a whole
            known = np.isfinite(g["t"]) & np.isfinite(ref)
            state = np.where(~known, 0, np.where(g["t"] - ref - warm < -CLOUD_BELOW, 2, 1)).astype(np.uint8)
            found, _, _ = patches.find(g, ref + warm)
            sec = np.where(np.isfinite(g["sec"]), g["sec"], -1).astype(np.int16)
            q = lambda a, s: np.where(np.isfinite(a), np.round(np.nan_to_num(a) * s), 65535).astype(np.uint16)
            np.savez_compressed(out / f"{orbit:05d}.npz", state=state, sec=sec, vza=q(g["vza"], 10), az=q(g["az"], 10),
                                start=np.array(start.isoformat()), orbit=orbit)
            for p in found:
                rows.append(dict(orbit=orbit, start=start.isoformat(), **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items()}))
    with open(DER / "patches.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    json.dump(dict(files=len(files), passes=len(grids), own_registration=len(good), median_offset=med[0], median_north_km=med[1],
                   unreadable=[n for n in note if n[2]]), open(DER / "passes.json", "w"), indent=1)
    print(len(files), "files,", len(grids), "passes,", len(rows), "patches; median registration", med)


def _safe_grid(job):
    try:
        g = _grid(job)
        return g if np.isfinite(g[2]["t"]).sum() > 3000 else None
    except Exception as e:
        print("  skipped", pathlib.Path(job[0]).name, repr(e)[:100])
        return None


def load_pass(path):
    z = np.load(path)
    f = lambda a, s: np.where(a == 65535, np.nan, a / s)
    return dict(orbit=int(z["orbit"]), start=dt.datetime.fromisoformat(str(z["start"])), state=z["state"], sec=z["sec"],
                vza=f(z["vza"], 10.0), az=f(z["az"], 10.0))


def site_cell(lat, lon):
    x, y = patches.to_xy(lat, lon)
    return int(round((y - patches.Y[0]) / patches.CELL)), int(round((x - patches.X[0]) / patches.CELL))


def looks():
    """Every (pass, site) in which the site itself was seen at up to 72 degrees from vertical."""
    for path in sorted((DER / "passes").glob("*.npz")):
        p = load_pass(path)
        for s, name, lat, lon in SITES:
            j, i = site_cell(lat, lon)
            if p["sec"][j, i] >= 0 and p["vza"][j, i] <= 72.0:
                yield p, s, lat, lon, p["start"] + dt.timedelta(seconds=float(p["sec"][j, i]))


def get_winds():
    import era5
    need, todo = [], []
    for p, s, lat, lon, when in looks():
        a, b = winds.trial_hours(when)
        need += [("u", a), ("v", a), ("u", b), ("v", b), ("z", a)]
        todo.append((p["orbit"], s, lat, lon, when, a, b))
    print(len(todo), "looks,", len(set(need)), "ERA5 fields")
    era5.fetch_many(need)
    todo.sort(key=lambda r: (r[5], r[0]))
    rows, air, key = [], None, None
    for orbit, s, lat, lon, when, a, b in todo:
        if key != (a, b):
            air, key = winds.Air([a, b], z_hour=a), (a, b)
        e, n = winds.endpoints(air, lat, lon, when)
        rows.append([orbit, s, when.isoformat(timespec="seconds")] + [f"{v:.1f}" for v in e] + [f"{v:.1f}" for v in n])
    with open(DER / "endpoints.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["orbit", "site", "image_time"] + [f"e{h:g}" for h in winds.HEIGHTS] + [f"n{h:g}" for h in winds.HEIGHTS])
        w.writerows(rows)


def _trials_of_pass(job):
    path, ends, plist = job
    p = load_pass(path)
    out = []
    n = len(winds.HEIGHTS)
    x, y = np.array([q["x"] for q in plist]), np.array([q["y"] for q in plist])
    for s, _, lat, lon in SITES:
        if s not in ends:
            continue
        row = ends[s]
        mask, _ = winds.predicted_area(np.array(row[1:1 + n]), np.array(row[1 + n:]), lat, lon, p["vza"], p["az"])
        st = p["state"][mask]
        area = float(mask.sum() * patches.CELL ** 2)
        inside = []
        if len(plist):
            j, i = np.round((y - patches.Y[0]) / patches.CELL).astype(int), np.round((x - patches.X[0]) / patches.CELL).astype(int)
            inside = [q for q, a, b in zip(plist, j, i) if mask[a, b]]
        # cells of patches are not held against the clearness of the scene
        cloud, seen = float((st == 2).sum()), float((st > 0).mean())

        def clear(kind):
            own = sum(q["area_km2"] for q in inside if q[kind]) / patches.CELL ** 2
            return round(min(float((st == 1).sum()) / max((st > 0).sum() - min(own, cloud), 1), 1.0), 3)
        out.append(dict(orbit=p["orbit"], day=p["start"].strftime("%Y-%m-%d"), site=s, time=row[0], area_km2=area, seen=round(seen, 3),
                        clear=clear("isolated"), clear_loose=clear("isolated_loose"), strict=max([q["depth_k"] for q in inside if q["isolated"]], default=0.0),
                        loose=max([q["depth_k"] for q in inside if q["isolated_loose"]], default=0.0)))
    return out


def upper_limit(days, hits, trials, seed=3, draws=10000):
    """Larger of (a) the 95th percentile of the hit rate when whole days are resampled and (b) the exact binomial 95%
    limit with half the number of trials."""
    from scipy.stats import beta
    rng = np.random.default_rng(seed)
    u = np.unique(days)
    h = np.array([hits[days == d].sum() for d in u])
    n = np.array([trials[days == d].sum() for d in u])
    pick = rng.integers(0, len(u), (draws, len(u)))
    boot = np.percentile(h[pick].sum(1) / np.maximum(n[pick].sum(1), 1), 95)
    k, m = h.sum() / 2, n.sum() / 2
    return float(max(boot, beta.ppf(0.95, k + 1, m - k)))


def trials():
    import concurrent.futures as cf
    ends = {}
    for r in list(csv.reader(open(DER / "endpoints.csv")))[1:]:
        ends.setdefault(int(r[0]), {})[r[1]] = [r[2]] + [float(v) for v in r[3:]]
    plist = {}
    for r in csv.DictReader(open(DER / "patches.csv")):
        q = {k: float(r[k]) for k in ("x", "y", "depth_k", "area_km2")}
        q.update(isolated=r["isolated"] == "True", isolated_loose=r["isolated_loose"] == "True")
        plist.setdefault(int(r["orbit"]), []).append(q)
    jobs = [(str(f), ends[int(f.stem)], plist.get(int(f.stem), [])) for f in sorted((DER / "passes").glob("*.npz")) if int(f.stem) in ends]
    with cf.ProcessPoolExecutor(8) as ex:
        T = [t for r in ex.map(_trials_of_pass, jobs) for t in r]
    with open(ROOT / "results" / "test3_trials.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(T[0]))
        w.writeheader()
        w.writerows(T)
    real = [t for t in T if t["orbit"] == TEST_ORBIT and t["site"] == "S00"]
    T = [t for t in T if t["day"] != TEST_DAY]
    A = {k: np.array([t[k] for t in T]) for k in ("day", "seen", "clear", "clear_loose", "strict", "loose", "area_km2", "site")}

    def rate(ok, depth, label):
        hits = ok & (depth >= patches.PEAK)
        return dict(label=label, trials=int(ok.sum()), days=int(len(np.unique(A["day"][ok]))), hits=int(hits.sum()),
                    rate=float(hits.sum() / ok.sum()), upper95=upper_limit(A["day"][ok], hits[ok], ok[ok].astype(int)),
                    deepest=float(depth[ok].max()), hits_60K=int((ok & (depth >= 60)).sum()))

    seen = A["seen"] >= SEEN
    main = seen & (A["clear"] >= CLEAR)
    out = dict(primary=rate(main, A["strict"], "strict isolation, clear scene"),
               loose=rate(seen & (A["clear_loose"] >= CLEAR), A["loose"], "loose isolation, clear scene"),
               any_sky=rate(seen, A["strict"], "strict isolation, any sky"),
               any_sky_loose=rate(seen, A["loose"], "loose isolation, any sky"),
               by_year={y: rate(main & np.char.startswith(A["day"], y), A["strict"], y) for y in sorted({d[:4] for d in A["day"]})},
               median_area_km2=float(np.median(A["area_km2"][main])), sites=len(set(A["site"][main])), real=real)
    r = out["primary"]
    out["result"] = "FAIL" if r["rate"] >= 0.10 else "PASS" if r["rate"] <= 0.03 and r["hits_60K"] == 0 else "UNCLEAR"
    json.dump(out, open(ROOT / "results" / "test3_placebo.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


def _real_view():
    """The real pass on the grid, and the moment at which ground zero was seen."""
    path = next((ROOT / "data" / "raw").glob(f"*_o{TEST_ORBIT:05d}_*.TAP"))
    o, reg = thir.read(path), json.load(open(scene.RESULTS / "observation.json"))["registration"]
    g = patches.to_grid(o, reg["offset"], reg["north_km"], scene.Terrain())
    s, _, lat, lon = SITES[0]
    j, i = site_cell(lat, lon)
    return g, s, lat, lon, o.start + dt.timedelta(seconds=float(g["sec"][j, i]))


def real_winds():
    import era5
    g, s, lat, lon, when = _real_view()
    a, b = winds.trial_hours(when)
    era5.fetch_many([("u", a), ("v", a), ("u", b), ("v", b), ("z", a)])
    e, n = winds.endpoints(winds.Air([a, b], z_hour=a), lat, lon, when)
    with open(DER / "real_endpoints.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["orbit", "site", "image_time"] + [f"e{h:g}" for h in winds.HEIGHTS] + [f"n{h:g}" for h in winds.HEIGHTS])
        w.writerow([TEST_ORBIT, s, when.isoformat(timespec="seconds")] + [f"{v:.1f}" for v in e] + [f"{v:.1f}" for v in n])


def real():
    """The rule for a hit, applied to the real cloud: an isolated patch with its centre inside the predicted area."""
    g, s, lat, lon, when = _real_view()
    row = [float(v) for v in list(csv.reader(open(DER / "real_endpoints.csv")))[1][3:]]
    n = len(winds.HEIGHTS)
    p = json.load(open(scene.RESULTS / "observation.json"))["patch"]
    j, i = int(round((p["y"] - patches.Y[0]) / patches.CELL)), int(round((p["x"] - patches.X[0]) / patches.CELL))
    out = dict(orbit=TEST_ORBIT, site=s, time=when.isoformat(timespec="seconds"), depth_k=p["depth_k"], areas=[])
    for share in (0.5, 0.68, 0.8, 0.9, 0.95, 0.99):
        mask, _ = winds.predicted_area(np.array(row[:n]), np.array(row[n:]), lat, lon, g["vza"], g["az"], share=share)
        out["areas"].append(dict(share=share, area_km2=float(mask.sum() * patches.CELL ** 2), seen=float(np.isfinite(g["t"][mask]).mean()), inside=bool(mask[j, i])))
    q = next(a for a in out["areas"] if a["share"] == winds.SHARE)
    out["hit"] = bool(q["inside"] and q["seen"] >= SEEN and p["isolated"] and p["depth_k"] >= patches.PEAK)
    out["smallest_share_that_holds_it"] = min((a["share"] for a in out["areas"] if a["inside"]), default=None)
    json.dump(out, open(scene.RESULTS / "real_case.json", "w"), indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    {"passes": passes, "winds": get_winds, "trials": trials, "realwinds": real_winds, "real": real}[sys.argv[1]]()
