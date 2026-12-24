"""Test 4: is there a trace in the ozone data of the next day?

    python code/test4_ozone.py air       winds for 24 hours (ERA5, no account)              -> data/derived/air_downwind.npz
    python code/test4_ozone.py predict   where the debris was, and how large a signal to expect -> results/test4_prediction.json
    python code/test4_ozone.py fetch     TOMS daily grids for October 1980 (no account)      -> data/derived/toms_october_1980.npz
    python code/test4_ozone.py run       -> results/test4_ozone.json

The prediction was committed before any TOMS file was opened.
"""
import datetime as dt
import json
import pathlib
import sys

import numpy as np

import test1_wind as t1
import scene
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
AIR = ROOT / "data" / "derived" / "air_downwind.npz"
DAY0 = dt.datetime(1980, 10, 16)
IMAGE = DAY0 + dt.timedelta(hours=6, minutes=34, seconds=15)
DU = 2.687e16                                              # molecules per cm2 in one Dobson unit
TLAT, TLON = np.arange(-89.5, 90, 1.0), np.arange(-179.375, 180, 1.25)       # centres of the TOMS cells
AREA_SHARE = 0.68                                          # the predicted area holds this share of the parcels
RING = 4                                                   # cells around it that serve as surroundings

# Expected change of the ozone column that TOMS would report, per megaton, in molecules. Sources in the paper.
NOX = (0.4e32, 0.8e32, 1.5e32)                             # Gilmore 1975, low, middle, high
O3_UV, O3_ION = 0.3e32, 2.0e32                             # ozone made by the fireball's light and by ionisation, Johnston 1976
NO2_SHARE = (0.14, 0.18, 0.25)                             # daytime NO2 / NOx at 16 to 18 km, Johnston 1976, table 1
SIGMA_NO2 = {317.5: (2.314e-19, 2.413e-19), 331.2: (2.940e-19, 3.274e-19)}   # cm2; Vandaele 1998 (220 K), Burrows 1998 (221 K)
SIGMA_O3 = {317.5: (3.224e-20, 3.241e-20), 331.2: (5.355e-21, 5.311e-21)}    # cm2; Malicet 1995 (228 K), Serdyuchenko 2014 (223 K)
YIELD = (0.2, 0.6, 1.0)                                    # megatons, range of the statements


def make_air():
    import era5
    hours = [DAY0 + dt.timedelta(hours=h) for h in range(6, 32)]
    era5.fetch_many([(v, h) for h in hours for v in "uvwtz"])
    lev = [i for i, p in enumerate(era5.P) if 70 <= p <= 500 and p not in (450.0,)]
    la = np.where(np.isclose(era5.LAT % 1, 0))[0]
    lo = np.where(np.isclose(era5.LON % 1, 0) & (era5.LON >= 84))[0]
    out = dict(lat=era5.LAT[la], lon=era5.LON[lo], p=era5.P[lev], hours=np.array([h.isoformat() for h in hours]))
    for v, s in dict(u=100, v=100, w=1000, t=50, z=1 / 98.0665).items():
        a = np.stack([era5.field(v, h)[np.ix_(lev, la, lo)] for h in hours])
        q = np.round(a * s)
        assert np.abs(q).max() < 32000, v
        out[v], out["scale_" + v] = q.astype(np.int16), s
    np.savez_compressed(AIR, **out)
    print(AIR.name, round(AIR.stat().st_size / 1e6, 1), "MB")


def at_noon(h_low, h_high, n=20000, seed=17, wind_sd=winds.SD_WIND):
    """Follow parcels from the cloud's true position until local noon of 17 October, when TOMS passed."""
    obs = json.load(open(scene.RESULTS / "observation.json"))
    air = t1.SmallAir(None, AIR)
    rng = np.random.default_rng(seed)
    h = rng.uniform(h_low, h_high, n)
    la, lo = t1.observed(h, obs)
    e, m = rng.normal(0, np.hypot(25.0, 8.0), n), rng.normal(0, np.hypot(25.0, 5.0), n)
    la, lo = thir.destination(la, lo, np.degrees(np.arctan2(e, m)), np.hypot(e, m))
    _, _, _, track = winds.paths(air, la, lo, h, IMAGE, 24.4 * 3600, step=1800.0, vertical=True,
                                 du=rng.normal(0, 1, n) * wind_sd, dv=rng.normal(0, 1, n) * wind_sd)
    sec = np.array([t[0] for t in track])
    A, O, H = (np.array([t[k] for t in track]) for k in (1, 2, 3))
    late = (IMAGE - DAY0).total_seconds() + sec[:, None] - 86400 - (12 - O / 15) * 3600        # > 0 after local noon on the 17th
    k = np.clip((late < 0).sum(0), 1, len(sec) - 1)
    i = np.arange(n)
    f = -late[k - 1, i] / (late[k, i] - late[k - 1, i])
    mix = lambda a: a[k - 1, i] + f * (a[k, i] - a[k - 1, i])
    return mix(A), mix(O), mix(H) / 1000, float((late[-1] > 0).mean())


def cells(la, lo, share=AREA_SHARE):
    H, _, _ = np.histogram2d(la, lo, bins=[np.append(TLAT - 0.5, 90.0), np.append(TLON - 0.625, 180.0)])
    from scipy.ndimage import gaussian_filter
    H = gaussian_filter(H, 0.7)
    order = np.argsort(H, axis=None)[::-1]
    m = np.zeros(H.size, bool)
    m[order[:np.searchsorted(np.cumsum(H.ravel()[order]) / H.sum(), share) + 1]] = True
    return m.reshape(H.shape)


def km2(mask):
    return float((mask.sum(1) * (111.2 * 1.0) * (111.2 * 1.25 * np.cos(np.radians(TLAT)))).sum())


def signal(area_km2, mt):
    """Range of the change in the reported ozone (DU), averaged over the predicted area, if all the products were in it."""
    factor = [(SIGMA_NO2[317.5][k] - SIGMA_NO2[331.2][k]) / (SIGMA_O3[317.5][k] - SIGMA_O3[331.2][k]) for k in (0, 1)]
    cm2 = area_km2 * 1e10
    low = mt * (NOX[2] * NO2_SHARE[2] * min(factor))
    high = mt * (O3_UV + O3_ION + NOX[0] * NO2_SHARE[0] * max(factor))
    mid = mt * (O3_UV + NOX[1] * NO2_SHARE[1] * np.mean(factor))
    return dict(low=float(AREA_SHARE * low / cm2 / DU), middle=float(AREA_SHARE * mid / cm2 / DU), high=float(AREA_SHARE * high / cm2 / DU),
                ozone_units_per_no2=[round(v, 2) for v in factor])


def predict():
    out = dict(rule="The predicted area is the smallest set of TOMS cells holding 68 % of the parcels; its surroundings are the cells up to 4 cells "
                    "outside it. D = mean ozone inside minus mean ozone in the surroundings (weighted by cell area). Noise = standard deviation of D "
                    "over the other days of October 1980. Found = D on 17 October is more than 3 times the noise away from the mean D of the other "
                    "days, and D on 15 and 16 October is less than half as far from it. Also reported, without deciding: the strongest 3 x 3 cell "
                    "anomaly inside the 95 % area on each day, and the area for debris at 12 to 18 km.")
    for name, a, b in (("cloud_8_12_km", 8.0, 12.0), ("higher_12_18_km", 12.0, 18.0)):
        la, lo, h, done = at_noon(a, b)
        m, m95 = cells(la, lo), cells(la, lo, 0.95)
        c = thir.latlon(thir.unit(la, lo).mean(0))
        j, i = np.where(m)
        out[name] = dict(centre_lat=float(c[0]), centre_lon=float(c[1]), km_from_cloud=float(thir.distance_bearing(40.17, 91.0, *c)[0]),
                         utc_at_centre=round(12 - float(c[1]) / 15, 2), reached_noon=done, area_km2=km2(m), area95_km2=km2(m95), cells=int(m.sum()),
                         lat_range=[float(TLAT[j.min()]), float(TLAT[j.max()])], lon_range=[float(TLON[i.min()]), float(TLON[i.max()])],
                         mask=[[int(y), int(x)] for y, x in zip(j, i)], mask95=[[int(y), int(x)] for y, x in zip(*np.where(m95))],
                         expected_dobson_units={str(y): signal(km2(m), y) for y in YIELD})
        tight = cells(*at_noon(a, b, wind_sd=0.0)[:2])                       # the debris itself, spread by wind shear only
        out[name]["debris_area_km2"] = km2(tight)
        out[name]["expected_inside_debris"] = {str(y): signal(km2(tight), y) for y in YIELD}
        print(name, {k: v for k, v in out[name].items() if not k.startswith("mask")})
    out["expectation"] = ("neutral: averaged over the predicted area the change is below about 1 Dobson unit, and even inside a compact debris "
                          "patch it is a few units, about the size of the weather noise in ozone or less")
    json.dump(out, open(scene.RESULTS / "test4_prediction.json", "w"))


URL = "https://acd-ext.gsfc.nasa.gov/anonftp/toms/nimbus7/data/"
KINDS = {"ozone": "ozone", "reflectivity": "reflc", "aerosol": "aersl"}


def read_grid(text):
    """TOMS level 3 text grid: a header, then for each latitude 288 three-digit numbers, 25 to a line."""
    lines = text.splitlines()
    rows, cur = [], ""
    for l in lines[3:]:
        cur += l[1:76]
        if "lat" in l:
            v = cur[:288 * 3]
            rows.append([int(v[k:k + 3]) for k in range(0, 288 * 3, 3)])
            cur = ""
    a = np.array(rows)
    assert a.shape == (180, 288), a.shape
    return a


def fetch():
    import concurrent.futures as cf

    import requests
    ext = ROOT / "data" / "external" / "toms"
    ext.mkdir(parents=True, exist_ok=True)
    jobs = [(k, d) for k in KINDS for d in range(1, 32)]

    def one(job):
        k, d = job
        name = f"L3_{KINDS[k]}_n7t_198010{d:02d}.txt"
        if not (ext / name).exists():
            r = requests.get(f"{URL}{k}/Y1980/{name}", headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
            r.raise_for_status()
            (ext / name).write_text(r.text)
        return read_grid((ext / name).read_text())
    with cf.ThreadPoolExecutor(8) as ex:
        g = list(ex.map(one, jobs))
    j, i = np.where((TLAT > 15) & (TLAT < 65))[0], np.where((TLON > 60) & (TLON < 160))[0]
    out = {k: np.stack([g[n][np.ix_(j, i)] for n, (q, d) in enumerate(jobs) if q == k]).astype(np.int16) for k in KINDS}
    np.savez_compressed(ROOT / "data" / "derived" / "toms_october_1980.npz", j=j, i=i, days=np.arange(1, 32), **out)
    print("31 days,", {k: v.shape for k, v in out.items()})


def run():
    f = np.load(ROOT / "data" / "derived" / "toms_october_1980.npz")
    pred = json.load(open(scene.RESULTS / "test4_prediction.json"))
    j0, i0 = f["j"][0], f["i"][0]
    oz = np.where(f["ozone"] > 0, f["ozone"], np.nan).astype(float)
    lat = TLAT[f["j"]]
    w = np.cos(np.radians(lat))[:, None] * np.ones(oz.shape[2])
    from scipy.ndimage import binary_dilation
    out = dict(days_with_data=int(np.isfinite(oz).any((1, 2)).sum()))

    def mean(a, m):
        ok = m & np.isfinite(a)
        return (a[ok] * w[ok]).sum() / w[ok].sum() if ok.sum() >= 0.5 * m.sum() else np.nan

    for name in ("cloud_8_12_km", "higher_12_18_km"):
        m = np.zeros(oz.shape[1:], bool)
        for a, b in pred[name]["mask"]:
            m[a - j0, b - i0] = True
        ring = binary_dilation(m, np.ones((3, 3)), RING) & ~m
        D = np.array([mean(a, m) - mean(a, ring) for a in oz])
        other = np.array([d != 17 for d in f["days"]]) & np.isfinite(D)
        noise, usual = D[other].std(ddof=1), D[other].mean()
        z = (D - usual) / noise
        z17 = z[16]
        found = bool(abs(z17) > 3 and abs(z[14]) < abs(z17) / 2 and abs(z[15]) < abs(z17) / 2)
        # strongest 3 x 3 anomaly inside the 95 % area, each day
        m95 = np.zeros(oz.shape[1:], bool)
        for a, b in pred[name]["mask95"]:
            m95[a - j0, b - i0] = True
        best = []
        for a in oz:
            v = []
            for y, x in zip(*np.where(m95)):
                if 5 <= y < a.shape[0] - 5 and 5 <= x < a.shape[1] - 5:
                    box, wide = a[y - 1:y + 2, x - 1:x + 2], a[y - 4:y + 5, x - 4:x + 5].copy()
                    wide[3:6, 3:6] = np.nan
                    if np.isfinite(box).sum() >= 6 and np.isfinite(wide).sum() >= 40:
                        v.append(np.nanmean(box) - np.nanmean(wide))
            v = np.array(v) if v else np.array([np.nan])
            best.append(float(v[np.nanargmax(np.abs(v))]) if np.isfinite(v).any() else np.nan)
        best = np.array(best)
        ok = np.isfinite(best)
        out[name] = dict(difference_17=float(D[16]), usual_difference=float(usual), noise=float(noise), sigma_17=float(z17), sigma_15=float(z[14]), sigma_16=float(z[15]),
                         days=int(other.sum()), share_of_other_days_at_least_as_far=float((np.abs(z[other]) >= abs(z17)).mean()), found=found,
                         local_17=float(best[16]), local_rank=int((np.abs(best[ok]) >= abs(best[16])).sum()), local_days=int(ok.sum()),
                         differences=[None if not np.isfinite(d) else round(float(d), 2) for d in D],
                         largest_expected=max(abs(v) for y in pred[name]["expected_dobson_units"].values() for v in (y["low"], y["high"])),
                         ozone_inside_17=float(mean(oz[16], m)), covered_17=float(np.isfinite(oz[16][m]).mean()))
    r = np.where(f["reflectivity"] < 900, f["reflectivity"], np.nan).astype(float)
    out["reflectivity_17"] = float(np.nanmean(r[16][m])) if np.isfinite(r[16][m]).any() else None
    main_ = out["cloud_8_12_km"]
    out["result"] = "NEUTRAL" if not main_["found"] else "FOUND: TRACE BACK"
    out["ratio"] = 1.0
    json.dump(out, open(scene.RESULTS / "test4_ozone.json", "w"), indent=1)
    for k in ("cloud_8_12_km", "higher_12_18_km"):
        print(k, {a: (round(b, 3) if isinstance(b, float) else b) for a, b in out[k].items() if a != "differences"})
        print("   daily differences:", out[k]["differences"])
    print(out["result"])


if __name__ == "__main__":
    {"air": make_air, "predict": predict, "fetch": fetch, "run": run}[sys.argv[1]]()
