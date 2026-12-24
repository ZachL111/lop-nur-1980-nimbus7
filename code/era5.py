"""ERA5 on pressure levels, read straight from two public copies (no account needed), cut to our region.

Primary: NSF NCAR copy on AWS (bucket nsf-ncar-era5). Fallback: ARCO-ERA5 on Google Cloud.
Contains modified Copernicus Climate Change Service information; see README for the attribution.
"""
import datetime as dt
import json
import pathlib

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "data" / "external" / "era5"
LEVELS = np.array([1, 2, 3, 5, 7, 10, 20, 30, 50, 70, 100, 125, 150, 175, 200, 225, 250, 300, 350, 400, 450, 500,
                   550, 600, 650, 700, 750, 775, 800, 825, 850, 875, 900, 925, 950, 975, 1000])
KEEP = [i for i, p in enumerate(LEVELS) if 50 <= p <= 950]
P = LEVELS[KEEP].astype(float)
LAT = np.arange(28.0, 54.01, 0.25)            # south to north
LON = np.arange(66.0, 130.01, 0.25)
NCAR = {"u": ("131_u", "uv", "U"), "v": ("132_v", "uv", "V"), "w": ("135_w", "sc", "W"), "t": ("130_t", "sc", "T"),
        "q": ("133_q", "sc", "Q"), "z": ("129_z", "sc", "Z"), "cc": ("248_cc", "sc", "CC"), "ciwc": ("247_ciwc", "sc", "CIWC")}
ARCO = {"u": "u_component_of_wind", "v": "v_component_of_wind", "w": "vertical_velocity", "t": "temperature",
        "q": "specific_humidity", "z": "geopotential", "cc": "fraction_of_cloud_cover",
        "ciwc": "specific_cloud_ice_water_content"}
_ILAT = np.round((90 - LAT[::-1]) / 0.25).astype(int)      # files run north to south
_ILON = np.round(LON / 0.25).astype(int)


def _cut(a):
    return a[KEEP][:, _ILAT[0]:_ILAT[-1] + 1][:, :, _ILON[0]:_ILON[-1] + 1][:, ::-1].astype(np.float32)


def from_ncar(var, when):
    import fsspec
    import h5py
    code, grid, name = NCAR[var]
    day = when.strftime("%Y%m%d")
    url = (f"https://nsf-ncar-era5.s3.amazonaws.com/e5.oper.an.pl/{when:%Y%m}/"
           f"e5.oper.an.pl.128_{code}.ll025{grid}.{day}00_{day}23.nc")
    with fsspec.filesystem("https", block_size=2 ** 22).open(url) as f, h5py.File(f, "r") as h:
        return _cut(h[name][when.hour])


def from_arco(var, when):
    import numcodecs
    import requests
    i = int((when - dt.datetime(1900, 1, 1)).total_seconds() // 3600)
    r = requests.get("https://storage.googleapis.com/gcp-public-data-arco-era5/ar/"
                     f"full_37-1h-0p25deg-chunk-1.zarr-v3/{ARCO[var]}/{i}.0.0.0", timeout=180)
    r.raise_for_status()
    a = np.frombuffer(numcodecs.Blosc().decode(r.content), "<f4").reshape(37, 721, 1440)
    return _cut(a)


def field(var, when, cache=True):
    """(level, lat, lon) for one whole hour; levels ordered like P (from high altitude to low)."""
    path = CACHE / f"{var}_{when:%Y%m%d%H}.npy"
    if path.exists():
        return np.load(path)
    err = None
    for source in (from_ncar, from_arco, from_ncar):
        try:
            a = source(var, when)
            break
        except Exception as e:                      # network trouble: try the other copy
            err = e
    else:
        raise err
    if cache:
        CACHE.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp.npy")
        np.save(tmp, a)
        tmp.replace(path)
    return a


def fetch_many(jobs, workers=6):
    """Fill the cache in parallel. jobs: iterable of (var, datetime)."""
    import concurrent.futures as cf
    todo = [j for j in dict.fromkeys(jobs) if not (CACHE / f"{j[0]}_{j[1]:%Y%m%d%H}.npy").exists()]
    with cf.ProcessPoolExecutor(workers) as ex:
        futures = {ex.submit(field, *j): j for j in todo}
        for n, f in enumerate(cf.as_completed(futures), 1):
            f.result()
            if n % 50 == 0 or n == len(todo):
                print(f"  ERA5 {n}/{len(todo)}", flush=True)
    return len(todo)


if __name__ == "__main__":
    print(json.dumps({"levels_hPa": P.tolist(), "lat": [LAT[0], LAT[-1]], "lon": [LON[0], LON[-1]]}))
