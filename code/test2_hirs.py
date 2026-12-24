"""Test 2 with the second infrared instrument of NOAA-6, the sounder HIRS/2 (11.1 um), which shows the full width of the pass.

    python code/test2_hirs.py fetch     two orbit files from CEDA (open access, no account) -> data/derived/noaa6_hirs_19801016.npz
    python code/test2_hirs.py run       uses only that small file -> results/test2_hirs.json

The rules are in Addendum 3 of PREDICTIONS.md. A view of HIRS is an ellipse of 17 km below the satellite and about 30 by 55 km here,
so the candidate cloud is first laid, as THIR saw it, on every possible place, to learn how it would have looked to HIRS.
"""
import datetime as dt
import json
import pathlib
import sys

import numpy as np

import patches
import scene
import test1_wind as t1
import test2_before as t2
import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://dap.ceda.ac.uk/neodc/fiduceo/data/fcdr/hirs/v2.00/noaa06/noaa06_hirs_1980/Oct/16/"
FILES = ["NSS.HIRX.NA.D80290.S0036.E0229.B0677173.GC.gz", "NSS.HIRX.NA.D80290.S0225.E0411.B0677374.GC.gz"]
SMALL = ROOT / "data" / "derived" / "noaa6_hirs_19801016.npz"
R = 6371.0
WIDTH = 17.4 / 833.0                    # radian: 17.4 km below the satellite at 833 km
CLOUD_K = 225.25                        # both THIR channels together, results/observation.json
WAVE = 900.64                           # per cm
PATCH, SIMILAR = 30.0 / 73.0, 45.0 / 73.0    # shares of the candidate's contrast that make a cold patch and a similar one, as for AVHRR
MARGIN = 1.5                            # a place counts as seen if the candidate would have shown 1.5 times the patch limit there
NEED = 0.8
U_BEFORE = 27.0                         # K: what the candidate would show, from the November pass, written in Addendum 3 before the data were opened
AGREE = (0.9, 3.0)                      # HIRS is used only if it follows AVHRR where both show this pass: correlation, median difference in K


def planck(t):
    return 1.0 / (np.exp(1.4387752 * WAVE / t) - 1)


def inverse(b):
    return 1.4387752 * WAVE / np.log(1 + 1 / b)


def cut(path, lat=(30, 52), lon=(72, 112)):
    """The part of an orbit around Lop Nur: positions, temperature, time and view number."""
    import hirs
    h = hirs.read(path, (8,))
    box = (h["lat"] > lat[0]) & (h["lat"] < lat[1]) & (h["lon"] > lon[0]) & (h["lon"] < lon[1])
    rows = np.where(box.any(1) & h["earth"])[0]
    hour = np.array([w.hour + w.minute / 60 + (w.second + w.microsecond / 1e6) / 3600 for w in h["when"][rows]])
    return dict(lat=h["lat"][rows].astype(np.float32), lon=h["lon"][rows].astype(np.float32), t=h["t8"][rows].astype(np.float32), hour=hour, edge=h["edge_zenith"][rows], line=h["scan"][rows])


def views(p):
    """Angle, footprint and height of the ground for every view of a pass."""
    n = p["lat"].shape[1]
    scan = np.radians(np.abs(np.arange(n) - (n - 1) / 2) * 1.8)
    ratio = np.sin(np.radians(np.median(p["edge"]))) / np.sin(scan[0])
    zen = np.arcsin(ratio * np.sin(scan))
    reach = R * np.sin(zen - scan) / np.sin(scan)
    inner = np.where(np.arange(n) < n / 2, 1, -1)
    j = np.clip(np.arange(n) + inner, 0, n - 1)
    az = thir.distance_bearing(p["lat"], p["lon"], p["lat"][:, j], p["lon"][:, j])[1]
    q = {k: np.asarray(v, float) for k, v in (("lat", p["lat"]), ("lon", p["lon"]), ("t", p["t"]), ("az", az))}
    q["zenith"] = np.broadcast_to(np.degrees(zen), p["lat"].shape)
    q["half_across"] = np.broadcast_to(WIDTH * reach / 2, p["lat"].shape)
    q["half_along"] = q["half_across"] / np.cos(np.radians(q["zenith"]))
    q["hour"] = np.broadcast_to(p["hour"][:, None], p["lat"].shape)
    x, y = patches.to_xy(q["lat"], q["lon"])
    q["x"], q["y"] = x, y
    terrain = scene.Terrain()
    z = np.zeros(p["lat"].shape)
    pts = [(0, 0)] + [(f * np.cos(a), f * np.sin(a)) for f in (0.45, 0.85) for a in np.linspace(0, 2 * np.pi, 8, endpoint=False)]
    for a, b in pts:
        la, lo = thir.destination(q["lat"], q["lon"], q["az"], a * q["half_along"])
        la, lo = thir.destination(la, lo, q["az"] + 90, b * q["half_across"])
        z += np.nan_to_num(terrain.at(terrain.z, la, lo)) / len(pts)
    q["z"] = z
    q["tz"] = q["t"] + patches.LAPSE * z
    return q


def surroundings(q):
    from scipy.spatial import cKDTree
    ok = np.isfinite(q["tz"])
    xy, tz = np.c_[q["x"][ok], q["y"][ok]], q["tz"][ok]
    out = np.full(q["tz"].shape, np.nan)
    near = cKDTree(xy).query_ball_point(np.c_[q["x"].ravel(), q["y"].ravel()], patches.BG_RADIUS)
    v = np.array([np.percentile(tz[i], patches.BG_PCT) if len(i) >= 8 else np.nan for i in near])
    return v.reshape(out.shape)


def pattern():
    """The candidate as THIR saw it: cells of 10 km with the share covered by cloud at 225 K. East and north km from its centre."""
    o = thir.read(ROOT / "data" / "raw" / "Nimbus7-THIRCLDT_1980m1016t053044_o09992_DR6306.TAP")
    obs = json.load(open(ROOT / "results" / "observation.json"))
    g = patches.to_grid(o, obs["registration"]["offset"], obs["registration"]["north_km"])
    found, con, bg = patches.find(g)
    c = next(f for f in found if f["isolated"])
    x, y = np.meshgrid(patches.X, patches.Y)
    m = (np.hypot(x - c["x"], y - c["y"]) < 110) & (con >= 5)
    ground = bg[m]
    share = (planck(ground) - planck(ground - con[m])) / (planck(ground) - planck(CLOUD_K))
    return x[m] - c["x"], y[m] - c["y"], np.clip(share, 0, 1)


def shown(q, surr, cx, cy, pat):
    """Largest contrast (K) that the candidate, centred at each place, would add to any view."""
    dx, dy, share = pat
    out = np.zeros(len(cx))
    ok = np.isfinite(q["tz"]) & np.isfinite(surr)
    x, y, az = q["x"][ok], q["y"][ok], np.radians(q["az"][ok])
    a, b, z, s = q["half_along"][ok], q["half_across"][ok], q["z"][ok], surr[ok]
    t = s - patches.LAPSE * z                                                   # clear ground
    size = np.pi * a * b
    for k in range(len(cx)):
        near = np.where(np.hypot(x - cx[k], y - cy[k]) < 130)[0]
        if not len(near):
            continue
        ex, ny = cx[k] + dx[None] - x[near][:, None], cy[k] + dy[None] - y[near][:, None]
        u = ex * np.sin(az[near])[:, None] + ny * np.cos(az[near])[:, None]
        w = ex * np.cos(az[near])[:, None] - ny * np.sin(az[near])[:, None]
        inside = (u / a[near][:, None]) ** 2 + (w / b[near][:, None]) ** 2 <= 1
        f = np.clip((inside * share[None]).sum(1) * patches.CELL ** 2 / size[near], 0, 1)
        ts = inverse((1 - f) * planck(t[near]) + f * planck(CLOUD_K))
        out[k] = np.max(s[near] - ts - patches.LAPSE * z[near])
    return out


def judge(q, steps, hour, pat, clear=None, n=3000):
    """The search area at the time of the pass, the views in it, and how the candidate would have looked."""
    when, la, lo, h = min(steps, key=lambda s: abs((s[0] - s[0].replace(hour=0, minute=0, second=0)).total_seconds() / 3600 - hour))
    # parallax of this view: nearest view to each parcel
    from scipy.spatial import cKDTree
    x, y = patches.to_xy(la, lo)
    ok = np.isfinite(q["lat"])
    d, i = cKDTree(np.c_[q["x"][ok], q["y"][ok]]).query(np.c_[x, y])
    zen, az = q["zenith"][ok][i], q["az"][ok][i]
    la, lo = thir.destination(la, lo, az + 180, h * np.tan(np.radians(zen)))
    area = t1.area(la, lo)
    surr = surroundings(q)
    con = surr - q["tz"]
    j, k = t2.cell(q["lat"], q["lon"])
    inside = area[j, k] & (np.abs(q["x"]) < 1690) & (np.abs(q["y"]) < 840)
    x, y = patches.to_xy(la, lo)
    pick = np.where(area[t2.cell(la, lo)])[0][:n]
    s = shown(q, surr, x[pick], y[pick], pat)
    # a view 15 K or more colder than the clear-sky temperature of the record is hidden: no place that depends on it counts
    hidden = clear is not None and np.isfinite(clear) & (clear - q["t"] >= t2.HIDDEN)
    usual = float(np.median(s))
    if np.any(hidden & inside):
        s = shown(dict(q, tz=np.where(hidden, np.nan, q["tz"])), surr, x[pick], y[pick], pat)
    look = inside & np.isfinite(con)
    rules = {}
    for name, u in (("as_written", usual), ("corrected", U_BEFORE)):
        cold = [dict(lat=float(q["lat"][a, b]), lon=float(q["lon"][a, b]), t=float(q["t"][a, b]), contrast_k=float(con[a, b]), similar=bool(con[a, b] >= SIMILAR * u))
                for a, b in zip(*np.where(look & (con >= PATCH * u)))]
        rules[name] = dict(signal_k=u, patch_from_k=PATCH * u, similar_from_k=SIMILAR * u, seen=float((s >= MARGIN * PATCH * u).mean()), cold_views=cold)
    out = dict(pass_time=f"{int(hour)}:{int(hour % 1 * 60):02d}".zfill(5), minutes_before_test=(t2.LAST - hour) * 60, area_km2=float(area.sum() * 100), views_in_area=int(look.sum()),
               candidate_would_show_k=[float(v) for v in np.percentile(s, [5, 50, 95])], hidden_views=int(np.sum(hidden & look)),
               coldest_k=float(q["t"][look].min()) if look.any() else None, warmest_k=float(q["t"][look].max()) if look.any() else None,
               median_k=float(np.median(q["t"][look])) if look.any() else None, greatest_contrast=float(con[look].max()) if look.any() else None,
               rules=rules, views=[[float(a), float(b), float(c)] for a, b, c in zip(q["lat"][look], q["lon"][look], q["t"][look])], cells=[[int(a), int(b)] for a, b in zip(*np.where(area))])
    return out, x[pick], y[pick], s


def avhrr_shows(s, hour, cx, cy, pat):
    """For every place: would AVHRR's own cells of this pass have shown at least 500 km2 of the candidate, and its cold core?"""
    g = t2.to_grid(s)
    own = np.isfinite(g["t"]) & (np.abs(g["sec"] / 3600 - hour) < t2.SAME_PASS)
    dx, dy, share = pat
    m = share >= 0.3
    core = share >= 0.6
    j = np.clip(np.round((cy[:, None] + dy[None] - patches.Y[0]) / patches.CELL).astype(int), 0, len(patches.Y) - 1)
    i = np.clip(np.round((cx[:, None] + dx[None] - patches.X[0]) / patches.CELL).astype(int), 0, len(patches.X) - 1)
    o = own[j, i]
    return ((o & m[None]).sum(1) * patches.CELL ** 2 >= t2.LEAST) & (o & core[None]).any(1)


def compare(q, s, hour):
    """HIRS against the mean of the AVHRR cells inside each view, where both show the same pass."""
    LA, LO = s["lat"], s["lon"]
    a, b = [], []
    ok = np.isfinite(q["t"]) & (q["lat"] > 33) & (q["lat"] < 49) & (q["lon"] > 74) & (q["lon"] < 104)
    for j, i in list(zip(*np.where(ok)))[::2]:
        m, n = np.abs(LA - q["lat"][j, i]) < 0.35, np.abs(LO - q["lon"][j, i]) < 0.5
        la, lo = np.meshgrid(LA[m], LO[n], indexing="ij")
        d, be = thir.distance_bearing(q["lat"][j, i], q["lon"][j, i], la, lo)
        w = np.radians(be - q["az"][j, i])
        e = (d * np.cos(w) / q["half_along"][j, i]) ** 2 + (d * np.sin(w) / q["half_across"][j, i]) ** 2 <= 1
        e &= np.abs(s["hour"][np.ix_(m, n)] - hour) < t2.SAME_PASS
        if e.sum() >= 4:
            a.append(np.nanmean(s["t"][np.ix_(m, n)][e]))
            b.append(q["t"][j, i])
    a, b = np.array(a), np.array(b)
    g = np.isfinite(a) & np.isfinite(b)
    return dict(views=int(g.sum()), correlation=float(np.corrcoef(a[g], b[g])[0, 1]), median_difference_k=float(np.median(b[g] - a[g])), sd_k=float(np.std(b[g] - a[g])))


def fetch():
    import hashlib

    import requests
    ext = ROOT / "data" / "external" / "hirs"
    ext.mkdir(parents=True, exist_ok=True)
    out = {}
    for k, name in enumerate(FILES):
        if not (ext / name).exists():
            r = requests.get(BASE + name, headers={"User-Agent": "Mozilla/5.0"}, timeout=120)
            r.raise_for_status()
            (ext / name).write_bytes(r.content)
        print(name, hashlib.sha256((ext / name).read_bytes()).hexdigest())
        for key, v in cut(ext / name).items():
            out[f"{key}_{k}"] = v
    np.savez_compressed(SMALL, files=np.array(FILES), **out)
    print(SMALL.name, SMALL.stat().st_size)


def run():
    obs = json.load(open(ROOT / "results" / "observation.json"))
    air = t1.SmallAir("19801016")
    steps = t1.upwind_cloud(air, obs)
    s = t2.read("19801016", "des")
    pat = pattern()
    f = np.load(SMALL)
    out = dict(files=[str(v) for v in f["files"]], passes=[])
    for k in range(len(f["files"])):
        p = {key: f[f"{key}_{k}"] for key in ("lat", "lon", "t", "hour", "edge", "line")}
        near = np.nanmin(thir.distance_bearing(41.3, 89.2, p["lat"], p["lon"])[0], axis=1)
        hour = float(p["hour"][near.argmin()])
        keep = np.abs(p["hour"] - hour) < 0.12
        q = views({key: (v[keep] if key != "edge" else v[keep]) for key, v in p.items()})
        j = np.clip(np.round((q["lat"] - s["lat"][0]) / (s["lat"][1] - s["lat"][0])).astype(int), 0, len(s["lat"]) - 1)
        i = np.clip(np.round((q["lon"] - s["lon"][0]) / (s["lon"][1] - s["lon"][0])).astype(int), 0, len(s["lon"]) - 1)
        r, cx, cy, sig = judge(q, steps, hour, pat, clear=s["clear"][j, i])
        a = avhrr_shows(s, hour, cx, cy, pat)
        h = sig >= MARGIN * PATCH * U_BEFORE
        r["places"] = dict(hirs=float(h.mean()), avhrr=float(a.mean()), either=float((h | a).mean()))
        r["against_avhrr"] = compare(q, s, hour)
        out["passes"].append(r)
    works = all(p["against_avhrr"]["correlation"] >= AGREE[0] and abs(p["against_avhrr"]["median_difference_k"]) <= AGREE[1] for p in out["passes"])
    out["agrees_with_avhrr"] = bool(works)
    for name in ("as_written", "corrected"):
        found = [c for p in out["passes"] for c in p["rules"][name]["cold_views"]]
        seen = out["passes"][-1]["rules"][name]["seen"]
        out[f"result_{name}"] = "NOT USED" if not works else "FAIL" if any(c["similar"] for c in found) else "PASS" if seen >= NEED and not found else "UNCLEAR"
    json.dump(out, open(ROOT / "results" / "test2_hirs.json", "w"))
    print(json.dumps({**out, "passes": [{k: v for k, v in p.items() if k not in ("cells", "views")} for p in out["passes"]]}, indent=1))


if __name__ == "__main__":
    {"fetch": fetch, "run": run}[sys.argv[1]]()
