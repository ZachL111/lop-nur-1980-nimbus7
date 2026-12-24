"""How far are ERA5's winds from the balloon winds around Lop Nur on 16 October 1980? And how moist was the air by the balloons?

    python code/check_balloons.py fetch     balloon data (IGRA version 2, NOAA NCEI, no account) and ERA5 -> data/derived/balloons.csv
    python code/check_balloons.py humidity  the same balloon data                                         -> data/derived/balloons_humidity.csv
    python code/check_balloons.py run       -> results/check_balloons.json

The balloons went into ERA5, so this shows how well ERA5 follows them, and gives a feeling for the wind error to use.
It is a check on the assumption of 2.5 m/s per component, not one of the five tests.
The humidity was read only after Test 1b had its result (it had to stay closed until then). It is an extra look and enters nothing.
"""
import csv
import datetime as dt
import json
import pathlib
import sys
import zipfile

import numpy as np

import thir

ROOT = pathlib.Path(__file__).resolve().parent.parent
EXT = ROOT / "data" / "external" / "igra"
URL = "https://www.ncei.noaa.gov/data/integrated-global-radiosonde-archive/access/data-por/{}-data.txt.zip"
STATIONS = {"CHM00051656": "Korla", "CHM00051777": "Ruoqiang", "CHM00051644": "Kuqa", "CHM00051463": "Urumqi", "CHM00052203": "Hami",
            "CHM00052418": "Dunhuang", "CHM00052533": "Jiuquan", "CHM00051828": "Hotan"}
TIMES = [dt.datetime(1980, 10, 16, 0), dt.datetime(1980, 10, 16, 12), dt.datetime(1980, 10, 17, 0)]
GZ = (40.719, 89.651)


def soundings(path):
    """Yield (time, lat, lon, rows) for each balloon in October 1980; rows hold pressure (hPa), height, temperature, direction, speed."""
    with zipfile.ZipFile(path) as z, z.open(z.namelist()[0]) as f:
        keep, head = False, None
        for raw in f:
            s = raw.decode("ascii", "replace")
            if s[0] == "#":
                if head and rows:
                    yield (*head, rows)
                head = None
                keep = s[13:17] == "1980" and s[18:20] == "10" and s[24:26] != "99"
                if keep:
                    when = dt.datetime(1980, 10, int(s[21:23]), int(s[24:26]))
                    head, rows = (when, int(s[55:62]) / 1e4, int(s[63:71]) / 1e4), []
            elif keep:
                num = lambda a, b, k=1.0: float(s[a:b]) / k if int(s[a:b]) > -8000 else np.nan
                rows.append((num(9, 15, 100), num(16, 21), num(22, 27, 10), num(40, 45), num(46, 51, 10)))
        if head and rows:
            yield (*head, rows)


def fetch():
    import requests

    import era5
    EXT.mkdir(parents=True, exist_ok=True)
    for s in STATIONS:
        p = EXT / f"{s}.zip"
        if not p.exists():
            r = requests.get(URL.format(s), timeout=120)
            r.raise_for_status()
            p.write_bytes(r.content)
    era5.fetch_many([(v, h) for h in TIMES for v in "uv"])
    out = []
    for s, name in STATIONS.items():
        for when, lat, lon, rows in soundings(EXT / f"{s}.zip"):
            near = min(TIMES, key=lambda t: abs(t - when))
            if abs(near - when) > dt.timedelta(hours=1):
                continue
            j, i = (lat - era5.LAT[0]) / 0.25, (lon - era5.LON[0]) / 0.25
            from scipy.ndimage import map_coordinates
            for p, z, t, d, v in rows:
                if not (np.isfinite(d) and np.isfinite(v)) or p < 100 or p > 700:
                    continue
                k = np.interp(np.log(p), np.log(era5.P), np.arange(len(era5.P)))
                e = [float(map_coordinates(era5.field(q, near), [[k], [j], [i]], order=1)[0]) for q in "uv"]
                out.append(dict(station=name, time=when.isoformat(), lat=lat, lon=lon, hpa=round(p, 1), direction=d, speed=v,
                                u_balloon=round(-v * np.sin(np.radians(d)), 2), v_balloon=round(-v * np.cos(np.radians(d)), 2),
                                u_era5=round(e[0], 2), v_era5=round(e[1], 2), km_from_ground_zero=round(float(thir.distance_bearing(*GZ, lat, lon)[0]))))
    with open(ROOT / "data" / "derived" / "balloons.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "balloon winds")


def humidity():
    """Dew points between 8 and 11 km, all balloons of October 1980 from the same stations."""
    out = []
    for s, name in STATIONS.items():
        with zipfile.ZipFile(EXT / f"{s}.zip") as z, z.open(z.namelist()[0]) as f:
            keep = False
            for raw in f:
                t = raw.decode("ascii", "replace")
                if t[0] == "#":
                    keep = t[13:17] == "1980" and t[18:20] == "10" and t[24:26] != "99"
                    when, lat, lon = (dt.datetime(1980, 10, int(t[21:23]), int(t[24:26])), int(t[55:62]) / 1e4, int(t[63:71]) / 1e4) if keep else (None, 0, 0)
                elif keep:
                    p, height, temp, dew = (int(t[a:b]) for a, b in ((9, 15), (16, 21), (22, 27), (34, 39)))
                    if min(height, temp, dew) > -8000 and 8000 <= height <= 11000:
                        out.append(dict(station=name, time=when.isoformat(), km_from_ground_zero=round(float(thir.distance_bearing(*GZ, lat, lon)[0])),
                                        hpa=p / 100, height_m=height, temperature_k=round(temp / 10 + 273.15, 2), dew_point_depression_k=dew / 10))
    with open(ROOT / "data" / "derived" / "balloons_humidity.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(out)
    print(len(out), "dew points")


def over_ice(temperature, depression):
    """Relative humidity over ice in percent. The dew point is that over water (both formulas from Murphy and Koop 2005)."""
    d = temperature - depression
    water = np.exp(54.842763 - 6763.22 / d - 4.210 * np.log(d) + 0.000367 * d + np.tanh(0.0415 * (d - 218.8)) * (53.878 - 1331.22 / d - 9.44523 * np.log(d) + 0.014025 * d))
    t = temperature
    return 100 * water / np.exp(9.550426 - 5723.265 / t + 3.53068 * np.log(t) - 0.00728332 * t)


def moisture_by_balloon():
    H = list(csv.DictReader(open(ROOT / "data" / "derived" / "balloons_humidity.csv")))
    rh = np.array([over_ice(float(r["temperature_k"]), float(r["dew_point_depression_k"])) for r in H])
    day = np.array([r["time"][:10] == "1980-10-16" for r in H])
    near = {s for s, _ in sorted({(r["station"], int(r["km_from_ground_zero"])) for r in H}, key=lambda q: q[1])[:3]}
    close = np.array([r["station"] in near for r in H])
    q = lambda a: [float(v) for v in np.percentile(a, [5, 50, 95])]
    return dict(values_of_the_month=len(rh), month_percentiles_5_50_95=q(rh), month_share_from_74=float((rh >= 74).mean()), values_of_16_october=int(day.sum()),
                stations_of_16_october=len({r["station"] for r, d in zip(H, day) if d}), highest_of_16_october=float(rh[day].max()), lowest_of_16_october=float(rh[day].min()),
                nearest_stations=sorted(near), highest_at_the_nearest=float(rh[day & close].max()))


def run():
    R = list(csv.DictReader(open(ROOT / "data" / "derived" / "balloons.csv")))
    f = lambda k: np.array([float(r[k]) for r in R])
    du, dv, p, km = f("u_era5") - f("u_balloon"), f("v_era5") - f("v_balloon"), f("hpa"), f("km_from_ground_zero")
    first = np.array([r["time"] < "1980-10-16T06" for r in R])

    def stats(m):
        return dict(winds=int(m.sum()), rms_u=float(np.sqrt((du[m] ** 2).mean())), rms_v=float(np.sqrt((dv[m] ** 2).mean())),
                    mean_u=float(du[m].mean()), mean_v=float(dv[m].mean()), median_vector=float(np.median(np.hypot(du[m], dv[m]))))
    layer = (p >= 190) & (p <= 400)
    out = dict(all_100_400=stats(p <= 400), layer_200_400=stats(layer), layer_before_test=stats(layer & first),
               layer_before_test_within_450km=stats(layer & first & (km < 450)))
    out["before_test"] = [dict(station=r["station"], hpa=float(r["hpa"]), km=float(r["km_from_ground_zero"]), balloon=[float(r["u_balloon"]), float(r["v_balloon"])],
                               era5=[float(r["u_era5"]), float(r["v_era5"])]) for r, a, b in zip(R, layer, first) if a and b]
    out["humidity"] = moisture_by_balloon()
    json.dump(out, open(ROOT / "results" / "check_balloons.json", "w"), indent=1)
    print("humidity over ice, 8 to 11 km", json.dumps(out["humidity"]))
    for k in ("all_100_400", "layer_200_400", "layer_before_test", "layer_before_test_within_450km"):
        print(k, {a: round(b, 2) for a, b in out[k].items()})
    for r in out["before_test"]:
        print(f"  {r['station']:9s} {r['km']:4.0f} km  {r['hpa']:5.0f} hPa  balloon {r['balloon'][0]:6.1f} {r['balloon'][1]:6.1f}   ERA5 {r['era5'][0]:6.1f} {r['era5'][1]:6.1f}")


if __name__ == "__main__":
    {"fetch": fetch, "humidity": humidity, "run": run}[sys.argv[1]]()
