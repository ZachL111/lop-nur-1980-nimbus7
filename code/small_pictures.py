"""The satellite pictures of the paper in its LaTeX form, drawn from the small files that code/small_files.py makes.

    python code/small_pictures.py DATA FIGURES        reads the folder DATA, writes PNG files into the folder FIGURES

Every picture is a plain map without a frame: longitude to the right, latitude upward, both on an even scale. The LaTeX source puts
axes and marks on it. Between the samples the temperature is interpolated, so that the skewed grid of samples does not hide the shapes.
"""
import pathlib
import sys

import numpy as np
from PIL import Image
from scipy.interpolate import CloughTocher2DInterpolator, LinearNDInterpolator
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree

COLD, WARM = 225.0, 310.0                                             # K, ends of the scale
RAMP = [(0.00, (255, 255, 255)), (0.18, (222, 234, 243)), (0.38, (166, 194, 216)), (0.56, (104, 145, 178)), (0.72, (57, 100, 138)), (0.86, (28, 65, 101)), (1.00, (10, 33, 58))]
FRAMES = {                                                            # west, east, south, north, height in pixels
    "cloud": (86.0, 98.0, 37.4, 42.6, 1100),
    "days": (86.9, 94.1, 38.35, 42.65, 460), "before": (85.4, 95.2, 37.25, 44.45, 900), "like": (4.60, 2.90)}


def colours(kelvin, cold=COLD, warm=WARM):
    q = np.clip((kelvin - cold) / (warm - cold), 0, 1)
    at, rgb = [a for a, _ in RAMP], np.array([c for _, c in RAMP], float)
    out = np.stack([np.interp(q, at, rgb[:, k]) for k in range(3)], -1)
    return np.where(np.isfinite(kelvin)[..., None], np.round(out), 238).astype(np.uint8)


def even_map(lat, lon, t, frame, smooth_km=4.0, reach_km=45.0):
    """Temperature on an even map, interpolated between the samples and smoothed over a few kilometres."""
    west, east, south, north, rows = frame
    k = np.cos(np.radians((south + north) / 2))
    cols = int(round(rows * (east - west) * k / (north - south)))
    glat = north - (np.arange(rows) + 0.5) * (north - south) / rows
    glon = west + (np.arange(cols) + 0.5) * (east - west) / cols
    ok = np.isfinite(lat) & np.isfinite(t) & (lat > south - 1.2) & (lat < north + 1.2) & (lon > west - 1.6) & (lon < east + 1.6)
    p = np.c_[lon[ok] * k, lat[ok]]
    x, y = np.meshgrid(glon * k, glat)
    v = t[ok].astype(float)
    m = CloughTocher2DInterpolator(p, v)(x, y)
    flat = LinearNDInterpolator(p, v)(x, y)
    m = np.clip(m, flat - 4, flat + 4)                                # the smooth surface may not leave the measured values
    far = cKDTree(p).query(np.c_[x.ravel(), y.ravel()], distance_upper_bound=reach_km / 111.2)[0].reshape(x.shape)
    m = np.where(np.isfinite(far), m, np.nan)
    s = smooth_km / 111.2 / ((north - south) / rows)
    w = gaussian_filter(np.isfinite(m).astype(float), s)
    return np.where(np.isfinite(m), gaussian_filter(np.nan_to_num(m), s) / np.maximum(w, 1e-6), np.nan)


def view(f, name):
    no = lambda key, s: np.where(f[f"{name}/{key}"] == np.iinfo(f[f"{name}/{key}"].dtype).min, np.nan, f[f"{name}/{key}"] / s)
    return no("lat", 1e4), no("lon", 1e4), np.where(f[f"{name}/kelvin64"] == 0, np.nan, f[f"{name}/kelvin64"] / 64)


def save(path, m, **limits):
    Image.fromarray(colours(m, **limits)).save(path, optimize=True)
    print(path.name, m.shape[::-1], round(path.stat().st_size / 1e3), "kB")


def main(data, out):
    out.mkdir(parents=True, exist_ok=True)
    f = np.load(data / "nimbus7_images.npz")
    ours = view(f, "1980-10-16_0634")
    save(out / "cloud.png", even_map(*ours, FRAMES["cloud"]))
    for name in ("1980-10-14_0414", "1980-10-14_0556", "1980-10-15_0432", "1980-10-15_0615", "1980-10-16_0634", "1980-10-17_0509"):
        save(out / f"site_{name}.png", even_map(*view(f, name), FRAMES["days"]))
    width, height = FRAMES["like"]
    for label, name, (lat, lon) in (("ours", "1980-10-16_0634", (40.18, 91.71)), ("1979-10-28_0441", "1979-10-28_0441", (38.71, 78.39)), ("1979-10-28_0624", "1979-10-28_0624", (38.68, 79.57))):
        k = np.cos(np.radians(40.18)) / np.cos(np.radians(lat))        # the same width in km for all three
        save(out / f"like_{label}.png", even_map(*view(f, name), (lon - width * k / 2, lon + width * k / 2, lat - height / 2, lat + height / 2, 460)))
    g = np.load(data / "noaa6_images.npz")
    no = lambda key, s: np.where(g[key] == np.iinfo(g[key].dtype).min, np.nan, g[key] / s)
    save(out / "before.png", even_map(no("lat", 1e4), no("lon", 1e4), no("kelvin100", 100), FRAMES["before"], smooth_km=2.0, reach_km=30.0))


if __name__ == "__main__":
    main(pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]))
