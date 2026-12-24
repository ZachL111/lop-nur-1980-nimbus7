"""Elevation from the open 'terrarium' tiles (AWS Terrain Tiles; SRTM, GMTED, ETOPO1 ...). Height = R*256 + G + B/256 - 32768 m.
Tiles are fetched once into ref/dem/z<zoom>/ and sampled bilinearly."""
import os, io, urllib.request, concurrent.futures as cf
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); URL = 'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/%d/%d/%d.png'


def _get(z, x, y):
    p = os.path.join(HERE, 'ref/dem/z%d/%d_%d.png' % (z, x, y))
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        for k in range(4):
            try:
                b = urllib.request.urlopen(urllib.request.Request(URL % (z, x, y), headers={'User-Agent': 'python-urllib'}), timeout=40).read(); break
            except Exception as ex:
                if k == 3: raise
        open(p + '.part', 'wb').write(b); os.replace(p + '.part', p)
    a = np.asarray(Image.open(p).convert('RGB')).astype('f4'); return a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768


class Dem:
    """mosaic of web-mercator tiles for a lon/lat box (lon may exceed 180, wrapped)"""
    def __init__(self, z, lon0, lon1, lat0, lat1):
        n = 2 ** z; self.z = z; self.n = n
        fy = lambda la: (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * n
        self.x0, x1 = int(np.floor((lon0 + 180) / 360 * n)), int(np.floor((lon1 + 180) / 360 * n))
        self.y0, y1 = int(np.floor(fy(lat1))), int(np.floor(fy(lat0)))
        jobs = [(i, j) for i in range(self.x0, x1 + 1) for j in range(self.y0, y1 + 1)]
        self.a = np.zeros(((y1 - self.y0 + 1) * 256, (x1 - self.x0 + 1) * 256), 'f4')
        with cf.ThreadPoolExecutor(16) as ex:
            for (i, j), t in zip(jobs, ex.map(lambda q: _get(z, q[0] % n, q[1]), jobs)):
                self.a[(j - self.y0) * 256:(j - self.y0 + 1) * 256, (i - self.x0) * 256:(i - self.x0 + 1) * 256] = t
        self.lon0 = lon0

    def __call__(self, lat, lon):
        lon = (np.asarray(lon) - self.lon0) % 360 + self.lon0; lat = np.asarray(lat)
        x = ((lon + 180) / 360 * self.n - self.x0) * 256 - 0.5
        y = ((1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * self.n - self.y0) * 256 - 0.5
        ok = (x >= 0) & (y >= 0) & (x < self.a.shape[1] - 1) & (y < self.a.shape[0] - 1)
        xi = np.where(ok, x, 0); yi = np.where(ok, y, 0); i, j = xi.astype(int), yi.astype(int); fx, fy = xi - i, yi - j
        v = (self.a[j, i] * (1 - fx) + self.a[j, i + 1] * fx) * (1 - fy) + (self.a[j + 1, i] * (1 - fx) + self.a[j + 1, i + 1] * fx) * fy
        return np.where(ok, v, np.nan)


if __name__ == '__main__':
    d = Dem(6, 60, 120, 20, 60)
    for n, la, lo in (('Everest area', 27.99, 86.93), ('Turpan depression', 42.65, 89.25), ('Lhasa', 29.65, 91.1), ('Lake Baikal surface', 53.5, 108.2), ('Issyk-Kul', 42.4, 77.3), ('Bay of Bengal', 15., 88.)):
        print(n, np.round(float(d(la, lo))))
