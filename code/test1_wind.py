"""Test 1a and 1c: do the winds fit, and can debris explain the strip upwind of ground zero?
Also the NOAA-6 search areas for Test 2.

    python code/test1_wind.py fetch      winds, temperature and height for the day (ERA5, no account) -> data/derived/air_19801016.npz
    python code/test1_wind.py run        uses only the small derived file                             -> results/test1_wind.json
    python code/test1_wind.py areas      search areas for passes between 00:00 and 04:30 UTC          -> results/test2_search_areas.json

A date other than 16 October 1980 can be given as a last argument, to try the program on winds that do not matter.
Humidity is not read here. It belongs to test1_moisture.py.
"""
import datetime as dt
import json
import pathlib
import sys

import numpy as np
from scipy.ndimage import gaussian_filter

import patches
import scene
import thir
import winds

ROOT = pathlib.Path(__file__).resolve().parent.parent
GZ = (40.719, 89.651)
SHOT = dt.datetime(1980, 10, 16, 4, 30, 29, 670000)
SIGMA = (22.6, 21.7)                                   # km east, north, fixed in PREDICTIONS.md
START_AFTER = 300.0                                    # s
BOX = (32.0, 48.0, 78.0, 104.0)                        # region kept in the derived file


def air_file(day):
    return ROOT / "data" / ("derived" if day == "19801016" else "external") / f"air_{day}.npz"


def fetch(day):
    """Hourly wind, vertical velocity, temperature and height, 00 to 07 UTC, cut to a small region."""
    import era5
    hours = [dt.datetime.strptime(day, "%Y%m%d") + dt.timedelta(hours=h) for h in range(8)]
    era5.fetch_many([(v, h) for h in hours for v in "uvwtz"])
    la = np.where((era5.LAT >= BOX[0]) & (era5.LAT <= BOX[1]))[0]
    lo = np.where((era5.LON >= BOX[2]) & (era5.LON <= BOX[3]))[0]
    out = dict(lat=era5.LAT[la], lon=era5.LON[lo], p=era5.P, hours=np.array([h.isoformat() for h in hours]))
    scale = dict(u=(100, np.int16), v=(100, np.int16), w=(1000, np.int16), t=(50, np.int16), z=(1 / 98.0665, np.int16))
    for v, (s, kind) in scale.items():
        a = np.stack([era5.field(v, h)[:, la[0]:la[-1] + 1, lo[0]:lo[-1] + 1] for h in hours])
        q = np.round(a * s)
        assert np.abs(q).max() < 32000, v
        out[v] = q.astype(kind)
        out["scale_" + v] = s
    np.savez_compressed(air_file(day), **out)
    print(air_file(day).name, round(air_file(day).stat().st_size / 1e6, 1), "MB")


class SmallAir(winds.Air):
    """The same interpolation as winds.Air, fed from the small derived file."""

    def __init__(self, day, path=None):
        f = np.load(path or air_file(day))
        self.lat, self.lon, self.p = f["lat"], f["lon"], f["p"][::-1]
        self.hours = [dt.datetime.fromisoformat(str(h)) for h in f["hours"]]
        self.t0 = self.hours[0]
        self.x = np.array([(h - self.t0).total_seconds() for h in self.hours])
        g = lambda v: (f[v] / float(f["scale_" + v]))[:, ::-1].astype(np.float32)
        self.u, self.v, self.t = g("u"), g("v"), g("t")
        self.z4 = g("z") / winds.G
        self.w = -g("w") * 287.05 * self.t / (self.p[None, :, None, None] * 100 * winds.G)     # m/s, upward positive

    def _col(self, a, lat, lon):
        from scipy.ndimage import map_coordinates
        y, x = (lat - self.lat[0]) / (self.lat[1] - self.lat[0]), (lon - self.lon[0]) / (self.lon[1] - self.lon[0])
        n = a.shape[-3]
        k = np.repeat(np.arange(n), len(lat))
        return map_coordinates(a, [k, np.tile(y, n), np.tile(x, n)], order=1, mode="nearest").reshape(n, len(lat))

    def wind(self, lat, lon, h_m, sec, w=False):
        self.z = self.z4[int(np.clip(np.round(sec / 3600), 0, len(self.x) - 1))]
        return super().wind(lat, lon, h_m, sec, w)

    def temperature(self, lat, lon, sec):
        """Heights (m) and temperatures (K) of the column over one point at the nearest whole hour."""
        k = int(np.clip(np.round(sec / 3600), 0, len(self.x) - 1))
        at = np.array([lat]), np.array([lon])
        return self._col(self.z4[k], *at)[:, 0], self._col(self.t[k], *at)[:, 0]


def observed(h, obs):
    """Position of the cloud for a top at h km: the centre in the image moved toward the satellite."""
    c = obs["corrected"]
    return thir.destination(c["centre_lat"], c["centre_lon"], c["bearing_to_satellite"], np.asarray(h) * c["parallax_km_per_km"])


def offset_km(la0, lo0, la, lo):
    d, b = thir.distance_bearing(la0, lo0, la, lo)
    return d * np.sin(np.radians(b)), d * np.cos(np.radians(b))


def drift(air, obs, day, start_after=START_AFTER, vertical=True):
    h = winds.HEIGHTS
    shot = dt.datetime.combine(dt.datetime.strptime(day, "%Y%m%d"), SHOT.time())
    left = obs["as_filed"]["seconds_after"] - start_after
    la, lo, top, _ = winds.paths(air, *GZ, h, shot + dt.timedelta(seconds=start_after), left, step=300.0, vertical=vertical)
    ola, olo = observed(top, obs)
    e, n = offset_km(ola, olo, la, lo)
    d, b = thir.distance_bearing(*GZ, la, lo)
    sig = np.hypot(e / SIGMA[0], n / SIGMA[1])
    return [dict(release_km=float(h[i]), end_km=float(top[i]), lat=float(la[i]), lon=float(lo[i]), km=float(d[i]), bearing=float(b[i]),
                 miss_east=float(e[i]), miss_north=float(n[i]), miss_km=float(np.hypot(e[i], n[i])), sigma=float(sig[i])) for i in range(len(h))]


def strip(air, obs, day, n=20000, seed=1105):
    """Share of low-level parcels that appear upwind of ground zero, for Test 1c."""
    rng = np.random.default_rng(seed)
    terrain = scene.Terrain()
    ground = float(terrain.at(terrain.raw, np.array([GZ[0]]), np.array([GZ[1]]))[0]) / 1000
    h = rng.uniform(ground, 5.0, n)
    shot = dt.datetime.combine(dt.datetime.strptime(day, "%Y%m%d"), SHOT.time())
    grid = np.arange(ground, 5.001, 0.1)
    secs = obs["as_filed"]["seconds_after"] - START_AFTER
    la, lo, _, _ = winds.paths(air, *GZ, grid, shot + dt.timedelta(seconds=START_AFTER), secs, step=300.0)
    e, m = offset_km(*GZ, la, lo)
    c = obs["corrected"]
    par = h * c["parallax_km_per_km"]
    back = np.radians(c["bearing_to_satellite"] + 180)
    x = np.interp(h, grid, e) + par * np.sin(back) + rng.normal(0, SIGMA[0], n)
    y = np.interp(h, grid, m) + par * np.cos(back) + rng.normal(0, SIGMA[1], n)
    up = np.radians(294.0)
    along, across = x * np.sin(up) + y * np.cos(up), x * np.cos(up) - y * np.sin(up)
    flat = np.interp(h, grid, e) + rng.normal(0, SIGMA[0], n), np.interp(h, grid, m) + rng.normal(0, SIGMA[1], n)
    a2, c2 = flat[0] * np.sin(up) + flat[1] * np.cos(up), flat[0] * np.cos(up) - flat[1] * np.sin(up)
    share = float(((along >= 20) & (np.abs(across) <= 25)).mean())
    return dict(ground_km=ground, share_upwind=share, ratio=1.0 if share >= 0.10 else 0.25 if share < 0.025 else 0.6,
                share_without_parallax=float(((a2 >= 20) & (np.abs(c2) <= 25)).mean()),
                low_wind=[dict(height_km=float(g), east_km=float(a), north_km=float(b)) for g, a, b in zip(grid[::5], e[::5], m[::5])])


def run(day):
    obs = json.load(open(scene.RESULTS / "observation.json"))
    air = SmallAir(day)
    rows = drift(air, obs, day)
    s = np.array([r["sigma"] for r in rows])
    h = np.array([r["release_km"] for r in rows])
    near, wide = (h >= 8) & (h <= 11), (h >= 5) & (h <= 18)
    fits, no = bool((s[near] <= 2).any()), bool(not (s[wide] <= 3).any())
    out = dict(day=day, sigma_km=SIGMA, heights=rows, best_height_8_11=float(h[near][s[near].argmin()]), best_sigma_8_11=float(s[near].min()),
               best_height_5_18=float(h[wide][s[wide].argmin()]), best_sigma_5_18=float(s[wide].min()), wind_fits=fits, wind_does_not_fit=no,
               within_1_sigma=[float(v) for v in h[s <= 1]], within_2_sigma=[float(v) for v in h[s <= 2]])
    b = min(rows, key=lambda r: r["sigma"] if 8 <= r["release_km"] <= 11 else 99)
    out["best"] = b
    out["variants"] = {name: min(r["sigma"] for r in drift(air, obs, day, a, v) if 8 <= r["release_km"] <= 11)
                       for name, a, v in (("drift from the shot itself", 0.0, True), ("drift 10 minutes after", 600.0, True), ("no vertical motion", 300.0, False))}
    out["strip"] = strip(air, obs, day)
    # height at which the air over the cloud has the cloud's temperature
    la, lo = observed(9.5, obs)
    z, t = air.temperature(float(la), float(lo), 6.57 * 3600)
    up = z < 16000
    cold = int(np.argmin(np.where(up, t, 999)))
    zz, tt = z[:cold + 1], t[:cold + 1]
    at = lambda k: float(np.interp(-k, -tt, zz) / 1000)
    c = obs["two_channel"]
    out["height_from_temperature"] = dict(kelvin=c["kelvin"], km=at(c["kelvin"]), low_km=at(c["high95"]), high_km=None if c["low95"] is None else at(c["low95"]),
                                          coldest_air_k=float(tt[-1]), coldest_air_km=float(zz[-1] / 1000), one_channel_km=at(obs["as_filed"]["t_min"]))
    if not (scene.FIRST or scene.SECOND):               # the new measurement of the temperature has a wide range; colder than the coldest air is not possible
        out["height_from_temperature"].update(low_km_68=at(c["high"]), high_km_68=at(c["low"]), column=[[float(a / 1000), float(b)] for a, b in zip(z, t) if a < 21000])
    path = scene.RESULTS / "test1_wind.json" if day == "19801016" else ROOT / "data" / "external" / f"try_test1_wind_{day}.json"
    json.dump(out, open(path, "w"), indent=1)
    print("8 to 11 km: best", out["best_height_8_11"], "km,", round(out["best_sigma_8_11"], 2), "sigma; 5 to 18 km: best", out["best_height_5_18"], "km,",
          round(out["best_sigma_5_18"], 2), "sigma; fits:", fits, "does not fit:", no)
    print("best:", {k: round(v, 2) for k, v in b.items()})
    print("sigma by height:", {float(a): round(float(q), 2) for a, q in zip(h, s)})
    print("variants:", {k: round(v, 2) for k, v in out["variants"].items()})
    print("strip:", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out["strip"].items() if k != "low_wind"})
    print("height from temperature:", {k: round(v, 2) for k, v in out["height_from_temperature"].items() if k != "column" and v is not None})


def upwind_cloud(air, obs, n=40000, seed=290, step=900.0):
    """Where a natural cloud would have been earlier: parcels at heights from 7 to 12 km, going back from the cloud's true
    position, with its size, position error and the wind error. Returns a list of (time, lat, lon, height), one every
    15 minutes from 06:30 back to 00:00."""
    rng = np.random.default_rng(seed)
    day = air.t0.replace(hour=0)
    end = day + dt.timedelta(hours=6, minutes=34, seconds=15)
    h = rng.uniform(7.0, 12.0, n)
    la, lo = observed(h, obs)
    e = rng.normal(0, np.hypot(25.0, 8.0), n)
    m = rng.normal(0, np.hypot(25.0, 5.0), n)
    la, lo = thir.destination(la, lo, np.degrees(np.arctan2(e, m)), np.hypot(e, m))
    du, dv = rng.normal(0, winds.SD_WIND, n), rng.normal(0, winds.SD_WIND, n)
    out, now = [], end
    while now > day:
        to = day + dt.timedelta(seconds=step * np.ceil((now - day).total_seconds() / step - 1))
        la, lo, h, _ = winds.paths(air, la, lo, h, now, (to - now).total_seconds(), step=step, vertical=True, du=du, dv=dv)
        now = to
        out.append((now, la, lo, h))
    return out


def area(la, lo, share=0.95):
    """Smallest set of 10 km cells that holds the given share of the parcels."""
    x, y = patches.to_xy(la, lo)
    H, _, _ = np.histogram2d(y, x, bins=[np.append(patches.Y - 5, patches.Y[-1] + 5), np.append(patches.X - 5, patches.X[-1] + 5)])
    H = gaussian_filter(H, 1.0)
    order = np.argsort(H, axis=None)[::-1]
    mask = np.zeros(H.size, bool)
    mask[order[:np.searchsorted(np.cumsum(H.ravel()[order]) / H.sum(), share) + 1]] = True
    return mask.reshape(H.shape)


def areas(day):
    from scipy.spatial import ConvexHull
    obs = json.load(open(scene.RESULTS / "observation.json"))
    air = SmallAir(day)
    out = dict(rule="95 % of 40,000 parcels; heights even from 7 to 12 km; true positions, before the parallax of the other satellite's view",
               code="test1_wind.upwind_cloud and test1_wind.area give the area for any time and view", times=[])
    hs = np.arange(7.0, 12.01, 1.0)
    p = observed(hs, obs)
    end = air.t0.replace(hour=0) + dt.timedelta(hours=6, minutes=34, seconds=15)
    for when, la, lo, _ in upwind_cloud(air, obs)[::-1]:
        if when > air.t0.replace(hour=4, minute=30):
            break
        m = area(la, lo)
        pts = np.c_[patches.GLON[m], patches.GLAT[m]]
        hull = pts[ConvexHull(pts).vertices]
        c = thir.latlon(thir.unit(la, lo).mean(0))
        q = winds.paths(air, np.array(p[0]), np.array(p[1]), hs, end, (when - end).total_seconds(), vertical=True)
        out["times"].append(dict(time=when.isoformat(), centre_lat=round(float(c[0]), 2), centre_lon=round(float(c[1]), 2), area_km2=float(m.sum() * 100),
                                 km_from_ground_zero=round(float(thir.distance_bearing(*GZ, *c)[0])),
                                 by_height=[dict(height_km=float(k), lat=round(float(y), 2), lon=round(float(x), 2)) for k, y, x in zip(hs, q[0], q[1])],
                                 outline=[[round(float(a), 2), round(float(b), 2)] for a, b in hull]))
    path = scene.RESULTS / "test2_search_areas.json" if day == "19801016" else ROOT / "data" / "external" / f"try_areas_{day}.json"
    json.dump(out, open(path, "w"), indent=1)
    for r in out["times"][::4]:
        print(r["time"], "centre", r["centre_lat"], r["centre_lon"], "area", int(r["area_km2"]), "km2,", r["km_from_ground_zero"], "km from ground zero;",
              " ".join(f"{q['height_km']:g} km: {q['lat']} {q['lon']};" for q in r["by_height"]))


if __name__ == "__main__":
    which = sys.argv[2] if len(sys.argv) > 2 else "19801016"
    {"fetch": fetch, "run": run, "areas": areas}[sys.argv[1]](which)
