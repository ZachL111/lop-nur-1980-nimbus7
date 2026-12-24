"""Extra look, not part of the verdict: is anything cold left where ERA5 carries the cloud by the evening of 16 October 1980?

    python code/extra_evening.py        needs data/derived/air_downwind.npz and noaa6_19801016_asc.npz -> results/extra_evening.json
"""
import datetime as dt
import json

import numpy as np

import patches
import test1_wind as t1
import test2_before as t2
import thir
import winds
from test4_ozone import AIR, IMAGE


def main():
    obs = json.load(open(t2.ROOT / "results" / "observation.json"))
    s = t2.read("19801016", "asc")
    g = t2.to_grid(s)
    air = t1.SmallAir(None, AIR)
    rng = np.random.default_rng(23)
    n = 40000
    h = rng.uniform(7, 12, n)
    la0, lo0 = t1.observed(h, obs)
    e, m = rng.normal(0, np.hypot(25.0, 8.0), n), rng.normal(0, np.hypot(25.0, 5.0), n)
    la0, lo0 = thir.destination(la0, lo0, np.degrees(np.arctan2(e, m)), np.hypot(e, m))
    du, dv = rng.normal(0, 1, n) * winds.SD_WIND, rng.normal(0, 1, n) * winds.SD_WIND
    out = dict(passes=[])
    day = dt.datetime(1980, 10, 16)
    for hour in t2.pass_times(g, lat=(33, 45), lon=(88, 115)):
        when = day + dt.timedelta(hours=hour)
        if when <= IMAGE:
            continue
        la, lo, top, _ = winds.paths(air, la0, lo0, h, IMAGE, (when - IMAGE).total_seconds(), step=900.0, vertical=True, du=du, dv=dv)
        la, lo = t2.seen_from(g, la, lo, top / 1000 if np.nanmedian(top) > 100 else top)
        area = t1.area(la, lo)
        own = np.isfinite(g["t"]) & (np.abs(g["sec"] / 3600 - hour) < t2.SAME_PASS)
        found, con = t2.groups(g, area, own)
        look = area & own
        c = thir.latlon(thir.unit(la, lo).mean(0))
        q = dict(pass_time=when.strftime("%H:%M"), hours_after_image=(when - IMAGE).total_seconds() / 3600, centre_lat=float(c[0]), centre_lon=float(c[1]),
                 area_km2=float(area.sum() * 100), seen=float(own[area].mean()), groups=found)
        if look.any():
            q.update(coldest_k=float(np.nanmin(g["t"][look])), median_k=float(np.nanmedian(g["t"][look])), greatest_contrast=float(np.nanmax(con[look])),
                     cold_15K_km2=float((look & (con >= 15)).sum() * 100), clear_sky_median_k=float(np.nanmedian(g["clear"][look])))
        out["passes"].append(q)
        out.setdefault("cells", {})[q["pass_time"]] = [[int(a), int(b)] for a, b in zip(*np.where(area))]
    json.dump(out, open(t2.ROOT / "results" / "extra_evening.json", "w"))
    print(json.dumps(out["passes"], indent=1))


if __name__ == "__main__":
    main()
