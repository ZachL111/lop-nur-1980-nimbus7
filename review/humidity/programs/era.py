"""ERA5 helpers for the independent humidity calculation (own code, nothing taken from anyone else)."""
import numpy as np, os, functools, datetime as dt
D = 'indep2/input/era5/'
LEV = np.array([50,70,100,125,150,175,200,225,250,300,350,400,450,500,550,600,650,700,750,775,800,825,850,875,900,925,950.])
LAT = 28 + .25 * np.arange(105); LON = 66 + .25 * np.arange(257)
G = 9.80665; RE = 6371.0; EPS = 18.01528 / 28.9645
UTC = dt.timezone.utc

def key(t): return t.strftime('%Y%m%d%H')
def have(v, t): return os.path.exists(D + '%s_%s.npy' % (v, key(t)))

@functools.lru_cache(maxsize=24)
def _load(v, k): return np.load(D + '%s_%s.npy' % (v, k)).astype('f8')
def load(v, t): return _load(v, key(t))

def psat_ice(T):
    """Murphy and Koop 2005, eq. 7, Pa"""
    return np.exp(9.550426 - 5723.265 / T + 3.53068 * np.log(T) - 0.00728332 * T)
def psat_liq(T):
    """Murphy and Koop 2005, eq. 10, Pa"""
    return np.exp(54.842763 - 6763.22 / T - 4.210 * np.log(T) + 0.000367 * T + np.tanh(0.0415 * (T - 218.8)) *
                  (53.878 - 1331.22 / T - 9.44523 * np.log(T) + 0.014025 * T))
def vap(q, p_hpa): return q * p_hpa * 100 / (EPS + (1 - EPS) * q)

@functools.lru_cache(maxsize=8)
def _rhi(k):
    t = _load('t', k); q = np.maximum(_load('q', k), 0)
    return 100 * vap(q, LEV[:, None, None]) / psat_ice(t)
def rhi(t): return _rhi(key(t))
def height(t): return load('z', t) / G

def nearest_hour(t):
    return (t + dt.timedelta(minutes=30)).replace(minute=0, second=0, microsecond=0)

def dist(lat, lon, la2, lo2):
    a, b = np.radians(lat), np.radians(la2); d = np.radians(np.asarray(lo2) - lon)
    h = np.sin((b - a) / 2) ** 2 + np.cos(a) * np.cos(b) * np.sin(d / 2) ** 2
    return 2 * RE * np.arcsin(np.sqrt(np.clip(h, 0, 1)))

def move(lat, lon, az, km):
    a = np.radians(lat); d = km / RE; z = np.radians(az)
    la = np.arcsin(np.sin(a) * np.cos(d) + np.cos(a) * np.sin(d) * np.cos(z))
    lo = np.radians(lon) + np.arctan2(np.sin(z) * np.sin(d) * np.cos(a), np.cos(d) - np.sin(a) * np.sin(la))
    return np.degrees(la), np.degrees(lo)

def volume(lat, lon, t, radius=75., lo_km=8., hi_km=11., bounds=False):
    """all RHi values (percent) of ERA5 grid points within radius whose level lies between lo_km and hi_km.
    bounds=True adds the values interpolated (linear in height) to the two edges of the layer."""
    i = np.where(np.abs(LAT - lat) * 111.2 <= radius + 30)[0]
    j = np.where(np.abs(LON - lon) * 111.2 * np.cos(np.radians(min(89, abs(lat) + 1))) <= radius + 60)[0]
    if len(i) == 0 or len(j) == 0: return np.array([]), 0
    s = np.s_[:, i[0]:i[-1] + 1, j[0]:j[-1] + 1]
    r = rhi(t)[s]; h = height(t)[s] / 1000.
    dd = dist(lat, lon, LAT[i][:, None], LON[j][None, :]); m = dd <= radius
    r = r[:, m]; h = h[:, m]
    v = r[(h >= lo_km) & (h <= hi_km)]
    if bounds:
        ex = []
        for c in range(r.shape[1]):
            ex += [np.interp(x, h[::-1, c], r[::-1, c]) for x in (lo_km, hi_km)]
        v = np.concatenate([v, ex])
    return v, int(m.sum())

def M(lat, lon, t, radius=75., lo_km=8., hi_km=11., stat='max', bounds=False):
    v, n = volume(lat, lon, t, radius, lo_km, hi_km, bounds)
    if len(v) == 0: return np.nan
    return float(v.max() if stat == 'max' else np.median(v))

def _w(lat, lon):
    y = (lat - 28) / .25; x = (lon - 66) / .25
    y = min(max(y, 0), 103.999999); x = min(max(x, 0), 255.999999)
    i, j = int(y), int(x); return i, j, y - i, x - j
def column(a, lat, lon):
    i, j, fy, fx = _w(lat, lon); b = a[:, i:i + 2, j:j + 2]
    return (b[:, 0, 0] * (1 - fx) + b[:, 0, 1] * fx) * (1 - fy) + (b[:, 1, 0] * (1 - fx) + b[:, 1, 1] * fx) * fy
def at_height(a, zcol, km):
    """a column (27 values) at height km, linear in height"""
    return np.interp(km * 1000, zcol[::-1], a[::-1])

def step(lat, lon, u, v, sec):
    return lat + np.degrees(v * sec / 1000 / RE), lon + np.degrees(u * sec / 1000 / (RE * np.cos(np.radians(lat))))
