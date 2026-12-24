"""Ground height and lakes on a grid of 0.04 degree -> data/derived/terrain.npz

    python code/make_terrain.py            download (no account) and write the file
    python code/make_terrain.py --check    download and compare with the file in the repository

Height: Terrain Tiles, a public data set on AWS (https://registry.opendata.aws/terrain-tiles/), zoom 7.
Lakes: Natural Earth, 1:10 million, public domain (https://www.naturalearthdata.com).
"""
import concurrent.futures as cf
import io
import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT, EXT = ROOT / "data" / "derived" / "terrain.npz", ROOT / "data" / "external" / "terrain"
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{}/{}/{}.png"
LAKES = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_10m_lakes.geojson"
Z = 7
WEST, EAST, SOUTH, NORTH = 62, 124, 24, 58


def fetch(url, name):
    import requests
    path = EXT / name
    if not path.exists():
        EXT.mkdir(parents=True, exist_ok=True)
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=60)
        r.raise_for_status()
        path.write_bytes(r.content)
    return path.read_bytes()


def tile(job):
    from PIL import Image
    x, y = job
    p = np.asarray(Image.open(io.BytesIO(fetch(TILES.format(Z, x, y), f"{Z}_{x}_{y}.png"))).convert("RGB")).astype(np.float32)
    return x, y, p[..., 0] * 256 + p[..., 1] + p[..., 2] / 256 - 32768


def height():
    """Tiles joined, averaged over 3 by 3 pixels, read at every 0.02 degree, then averaged to 0.04 degree."""
    from scipy.ndimage import map_coordinates, uniform_filter
    n = 2 ** Z
    row = lambda lat: (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    xs, ys = range(int((WEST + 180) / 360 * n), int((EAST + 180) / 360 * n) + 1), range(int(row(NORTH)), int(row(SOUTH)) + 1)
    full = np.full((len(ys) * 256, len(xs) * 256), np.nan, np.float32)
    with cf.ThreadPoolExecutor(12) as ex:
        for x, y, z in ex.map(tile, [(x, y) for x in xs for y in ys]):
            full[(y - ys[0]) * 256:(y - ys[0] + 1) * 256, (x - xs[0]) * 256:(x - xs[0] + 1) * 256] = z
    lat, lon = np.arange(SOUTH, NORTH + 1e-9, 0.02), np.arange(WEST, EAST + 1e-9, 0.02)
    yy, xx = np.array([(row(a) - ys[0]) * 256 - 0.5 for a in lat]), ((lon + 180) / 360 * n - xs[0]) * 256 - 0.5
    g = map_coordinates(uniform_filter(full, 3), np.meshgrid(yy, xx, indexing="ij"), order=1).round().astype(np.int16)
    lat, lon = lat.astype(np.float32), lon.astype(np.float32)
    h = (g[:-1:2, :-1:2].astype(float) + g[1::2, :-1:2] + g[:-1:2, 1::2] + g[1::2, 1::2]) / 4
    return lat[::2][:h.shape[0]] + 0.01, lon[::2][:h.shape[1]] + 0.01, h


def lakes(la, lo):
    from PIL import Image, ImageDraw
    im = Image.new("L", (len(lo), len(la)), 0)
    draw = ImageDraw.Draw(im)
    pixel = lambda ring: [tuple(q) for q in np.c_[(ring[:, 0] - lo[0]) / 0.04, (ring[:, 1] - la[0]) / 0.04]]
    for f in json.loads(fetch(LAKES, "ne_10m_lakes.geojson"))["features"]:
        g = f["geometry"]
        for poly in g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]:
            r = np.array(poly[0], float)[:, :2]
            if r[:, 0].max() < lo[0] or r[:, 0].min() > lo[-1] or r[:, 1].max() < la[0] or r[:, 1].min() > la[-1]:
                continue
            draw.polygon(pixel(r), fill=1)
            for hole in poly[1:]:
                draw.polygon(pixel(np.array(hole, float)[:, :2]), fill=0)
    return np.asarray(im).copy()


def main():
    la, lo, h = height()
    new = dict(lat=la.astype(np.float32), lon=lo.astype(np.float32), z=h.round().astype(np.int16), lake=lakes(la, lo).astype(np.uint8))
    if "--check" in sys.argv:
        old = np.load(OUT)
        for k in new:
            print(k, new[k].shape, "identical" if new[k].shape == old[k].shape and np.array_equal(new[k], old[k]) else f"differs, largest difference {np.abs(new[k].astype(float) - old[k]).max():g}")
    else:
        np.savez_compressed(OUT, **new)
        print("wrote", OUT.relative_to(ROOT), h.shape)


if __name__ == "__main__":
    main()
