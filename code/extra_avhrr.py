"""A second estimate of the look-alike rate of Test 3, from AVHRR on other satellites. Reported beside Test 3, never instead of it.

    python code/extra_avhrr.py fetch      parts of NOAA's PATMOS-x files (no account)   -> data/external/patmosx_parts/
    python code/extra_avhrr.py passes     -> data/derived/avhrr_passes/, avhrr_patches.csv
    python code/extra_avhrr.py winds      ERA5, no account                              -> data/derived/avhrr_endpoints.csv
    python code/extra_avhrr.py trials     uses only the small derived files             -> results/extra_avhrr.json

The rules are those of Test 3 (code/placebo.py). Addendum 4 of PREDICTIONS.md lists the few differences.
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
import test2_before as t2
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
PARTS, DER = ROOT / "data" / "external" / "patmosx_parts", ROOT / "data" / "derived"
URL = "https://www.ncei.noaa.gov/data/avhrr-reflectance-cloud-properties-patmos-extended/access/{}/"
SETS = {"TIROS-N": (1979, ("asc",)), "NOAA-07": (1981, ("asc",)), "NOAA-06": (1980, ("asc", "des"))}      # satellite: October of that year, direction of flight
MAIN = ("TIROS-N", "NOAA-07")            # afternoon passes, the ground is about as warm as at noon
MAX_VZA = 72.0
COLUMNS = ["set", "orbit", "start", "blurred", "isolated", "isolated_loose", "ring_clear", "area_km2", "depth_k", "t_min", "t_around", "lat", "lon", "x", "y", "vza", "scan", "sample", "sec"]


def fetch(only=None):
    import requests
    PARTS.mkdir(parents=True, exist_ok=True)
    todo = []
    for sat, (year, nodes) in SETS.items():
        page = requests.get(URL.format(year), headers={"User-Agent": "Mozilla/5.0"}, timeout=120).text
        names = sorted(set(re.findall(rf"patmosx_v05r03_{sat}_(?:asc|des)_d{year}10\d\d_c\d+\.nc", page)))
        todo += [URL.format(year) + n for n in names if n.split("_")[3] in nodes and "19801016" not in n]
    todo = [u for u in todo if not (PARTS / u.split("/")[-1].replace(".nc", ".npz")).exists()]
    print(len(todo), "files to read", flush=True)
    with cf.ProcessPoolExecutor(6) as ex:
        for n, r in enumerate(ex.map(_part, todo), 1):
            if r or n % 20 == 0:
                print(f"  {n}/{len(todo)} {r or ''}", flush=True)


def _part(url):
    """Download one file, keep the region, drop the rest (a file is about 100 MB, the part we need 0.7 MB)."""
    import requests
    path = PARTS / url.split("/")[-1]
    err = ""
    for attempt in range(3):
        try:
            with requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, stream=True, timeout=60) as r:
                r.raise_for_status()
                with open(path, "wb") as f:
                    for part in r.iter_content(2 ** 20):
                        f.write(part)
            crop(path, path.with_suffix(".npz"))
            path.unlink()
            return None
        except Exception as e:
            err = f"{path.name}: {type(e).__name__} {e}"
    return err


def crop(path, small):
    import netCDF4
    with netCDF4.Dataset(path) as d:
        la, lo = np.array(d["latitude"][:]), np.array(d["longitude"][:])
        j, i = np.where((la >= t2.BOX[0]) & (la <= t2.BOX[1]))[0], np.where((lo >= t2.BOX[2]) & (lo <= t2.BOX[3]))[0]
        cut = lambda v: np.ma.filled(d[v][0, j[0]:j[-1] + 1, i[0]:i[-1] + 1].astype(float), np.nan)
        t, vza, hour = (cut(v) for v in ("temp_11_0um_nom", "sensor_zenith_angle", "scan_line_time"))
        line = np.ma.filled(d["scan_line_number"][0, j[0]:j[-1] + 1, i[0]:i[-1] + 1], -1)
    hour[(hour < 0) | (hour > 24)] = np.nan
    n = lambda a, s: np.where(np.isfinite(a), np.round(np.nan_to_num(a) * s), 65535).astype(np.uint16)
    tmp = small.with_suffix(".tmp.npz")
    np.savez_compressed(tmp, lat=la[j], lon=lo[i], t=n(t, 100), vza=n(vza, 100), hour=n(hour, 2500), line=line.astype(np.int32))
    tmp.replace(small)


def _grid(path):
    f = np.load(path)
    g = lambda k, s: np.where(f[k] == 65535, np.nan, f[k] / s)
    s = dict(lat=f["lat"], lon=f["lon"], t=g("t", 100.0), clear=g("t", 100.0), vza=g("vza", 100.0), hour=g("hour", 2500.0), line=f["line"], cloudy=f["line"])
    return pathlib.Path(path).name, t2.to_grid(s)


def blurred(t):
    """Mean over 14 by 42 km, only where every sample is there."""
    from scipy.ndimage import convolve
    k = np.outer(np.clip([0.2, 1, 0.2], 0, 1), [0.6 + 1e-9, 1, 1, 1, 0.6])
    ok = np.isfinite(t).astype(float)
    n = convolve(ok, k, mode="constant")
    return np.where((n > 0.8 * k.sum()) & (ok > 0), convolve(np.nan_to_num(t), k, mode="constant") / np.maximum(n, 1e-9), np.nan)


def split(name, g):
    """The passes inside one daily file. Each cell counts only for the pass that took it."""
    day = dt.datetime.strptime(re.search(r"_d(\d{8})_", name).group(1), "%Y%m%d")
    h = np.sort(g["sec"][np.isfinite(g["sec"]) & np.isfinite(g["t"])]) / 3600
    for q in np.split(h, np.where(np.diff(h) > t2.SAME_PASS)[0] + 1):
        if len(q) < 3000:
            continue
        own = np.isfinite(g["t"]) & (g["sec"] / 3600 >= q[0] - 1e-6) & (g["sec"] / 3600 <= q[-1] + 1e-6) & (g["vza"] <= MAX_VZA)
        start = day + dt.timedelta(seconds=round(q[0] * 3600) - 60)
        yield start, {k: np.where(own, g[k], np.nan) if k != "scan" else np.where(own, g[k], -1) for k in ("t", "tz", "vza", "az", "sec", "scan")} | {
            "sample": g["sample"], "z": g["z"], "sec": np.where(own, g["sec"] - q[0] * 3600 + 60, np.nan)}


def passes(folder=PARTS, out=DER / "avhrr_passes", table=DER / "avhrr_patches.csv"):
    files = sorted(str(p) for p in folder.glob("*.npz"))
    with cf.ProcessPoolExecutor(8) as ex:
        grids = list(ex.map(_grid, files))
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob("*.npz"):
        old.unlink()
    sets, jobs, k = {}, [], 0
    for name, g in grids:
        sat, node = name.split("_")[2:4]
        sets.setdefault((sat, node), []).append((name, g))
    for key, gs in sorted(sets.items()):
        stack = np.stack([g["t"] for _, g in gs])
        n = np.isfinite(stack).sum(0)
        with np.errstate(all="ignore"):
            ref = np.where(n >= placebo.REF_MIN, np.nanpercentile(stack, placebo.REF_PCT, axis=0), np.nan)
        for name, g in gs:
            for start, p in split(name, g):
                k += 1
                jobs.append((f"{key[0]}_{key[1]}", k, start, p, ref, str(out)))
    with cf.ProcessPoolExecutor(8) as ex:
        found = [r for q in ex.map(_state, jobs, chunksize=1) for r in q]
    with open(table, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(found)
    print(len(files), "files,", k, "passes,", len(found), "patches (sharp and blurred)")


def _state(job):
    label, orbit, start, g, ref, out = job
    low = g["z"] < placebo.MAX_Z_OFFSET
    d = (g["t"] - ref)[low & np.isfinite(g["t"]) & np.isfinite(ref)]
    if len(d) < 1000:
        return []
    warm = float(np.percentile(d, 70))
    rows = []
    for blur in (0, 1):
        q = dict(g)
        if blur:
            q["t"] = blurred(g["t"])
            q["tz"] = q["t"] + patches.LAPSE * np.nan_to_num(g["z"])
        for p in patches.find(q, ref + warm)[0]:
            rows.append(dict(set=label, orbit=orbit, start=start.isoformat(), blurred=blur, **{k: (round(v, 4) if isinstance(v, float) else v) for k, v in p.items()}))
    known = np.isfinite(g["t"]) & np.isfinite(ref)
    state = np.where(~known, 0, np.where(g["t"] - ref - warm < -placebo.CLOUD_BELOW, 2, 1)).astype(np.uint8)
    n = lambda a, s: np.where(np.isfinite(a), np.round(np.nan_to_num(a) * s), 65535).astype(np.uint16)
    np.savez_compressed(pathlib.Path(out) / f"{orbit:05d}.npz", state=state, sec=np.where(np.isfinite(g["sec"]), g["sec"], -1).astype(np.int16), vza=n(g["vza"], 10), az=n(g["az"] % 360, 10),
                        start=np.array(start.isoformat()), orbit=orbit, set=np.array(label))
    return rows


def looks(folder):
    for path in sorted(folder.glob("*.npz")):
        p = placebo.load_pass(path)
        for s, _, lat, lon in placebo.SITES:
            j, i = placebo.site_cell(lat, lon)
            if p["sec"][j, i] >= 0 and p["vza"][j, i] <= MAX_VZA:
                yield p, s, lat, lon, p["start"] + dt.timedelta(seconds=float(p["sec"][j, i]))


def get_winds(folder=DER / "avhrr_passes", table=DER / "avhrr_endpoints.csv"):
    import era5
    todo = [(p["orbit"], s, lat, lon, when, *winds.trial_hours(when)) for p, s, lat, lon, when in looks(folder)]
    need = [f for r in todo for f in (("u", r[5]), ("v", r[5]), ("u", r[6]), ("v", r[6]), ("z", r[5]))]
    print(len(todo), "looks,", len(set(need)), "ERA5 fields", flush=True)
    era5.fetch_many(need)
    by = {}
    for r in todo:
        by.setdefault((r[5], r[6]), []).append(r)
    with cf.ProcessPoolExecutor(8) as ex:
        rows = sorted(r for q in ex.map(_ends, by.items()) for r in q)
    with open(table, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["orbit", "site", "image_time"] + [f"e{h:g}" for h in winds.HEIGHTS] + [f"n{h:g}" for h in winds.HEIGHTS])
        w.writerows(rows)


def _ends(job):
    (a, b), todo = job
    air = winds.Air([a, b], z_hour=a)
    out = []
    for orbit, s, lat, lon, when, _, _ in todo:
        e, n = winds.endpoints(air, lat, lon, when)
        out.append([orbit, s, when.isoformat(timespec="seconds")] + [f"{v:.1f}" for v in e] + [f"{v:.1f}" for v in n])
    return out


def trials(folder=DER / "avhrr_passes", ends_table=DER / "avhrr_endpoints.csv", table=DER / "avhrr_patches.csv", result=ROOT / "results" / "extra_avhrr.json"):
    ends, plist = {}, {0: {}, 1: {}}
    for r in list(csv.reader(open(ends_table)))[1:]:
        ends.setdefault(int(r[0]), {})[r[1]] = [r[2]] + [float(v) for v in r[3:]]
    for r in csv.DictReader(open(table)):
        q = {k: float(r[k]) for k in ("x", "y", "depth_k", "area_km2")}
        q.update(isolated=r["isolated"] == "True", isolated_loose=r["isolated_loose"] == "True")
        plist[int(r["blurred"])].setdefault(int(r["orbit"]), []).append(q)
    files = [f for f in sorted(folder.glob("*.npz")) if int(f.stem) in ends]
    label = {int(f.stem): str(np.load(f)["set"]) for f in files}
    out = {}
    for blur, word in ((0, "sharp"), (1, "blurred")):
        with cf.ProcessPoolExecutor(8) as ex:
            T = [t for r in ex.map(placebo._trials_of_pass, [(str(f), ends[int(f.stem)], plist[blur].get(int(f.stem), [])) for f in files]) for t in r]
        if blur == 0:
            with open(result.with_suffix(".csv"), "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=["set", *T[0]])
                w.writeheader()
                w.writerows({"set": label[t["orbit"]], **t} for t in T)
        A = {k: np.array([t[k] for t in T]) for k in ("day", "seen", "clear", "clear_loose", "strict", "loose")}
        sat = np.array([label[t["orbit"]] for t in T])

        def rate(ok, depth):
            if not ok.any():
                return dict(trials=0)
            hits = ok & (depth >= patches.PEAK)
            return dict(trials=int(ok.sum()), days=int(len(np.unique(A["day"][ok]))), hits=int(hits.sum()), rate=float(hits.sum() / ok.sum()),
                        upper95=placebo.upper_limit(A["day"][ok], hits[ok], ok[ok].astype(int)), deepest=float(depth[ok].max()), hits_60K=int((ok & (depth >= 60)).sum()))

        seen = A["seen"] >= placebo.SEEN
        good, good_loose = seen & (A["clear"] >= placebo.CLEAR), seen & (A["clear_loose"] >= placebo.CLEAR)
        main = np.isin(sat, [f"{s}_asc" for s in MAIN])
        out[word] = dict(afternoon=rate(good & main, A["strict"]), afternoon_loose=rate(good_loose & main, A["loose"]), afternoon_any_sky=rate(seen & main, A["strict"]),
                         by_set={s: rate(good & (sat == s), A["strict"]) for s in sorted(set(sat))}, by_set_loose={s: rate(good_loose & (sat == s), A["loose"]) for s in sorted(set(sat))})
    json.dump(out, open(result, "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"fetch": fetch, "passes": passes, "winds": get_winds, "trials": trials}[sys.argv[1]]()
