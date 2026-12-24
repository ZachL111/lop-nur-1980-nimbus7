"""Shared helpers: decoded data, file positions, simple viewing geometry, land mask."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import shapely
from shp import read_polys

RE = 6371.0
DTH = 360.0 / 1062.5        # nominal mirror angle per 11.5 um file sample (deg), Users' Guide fig 9-5


def load():
    z = np.load(os.path.join(HERE, 'decoded.npz'))
    return {k: z[k] for k in z.files}


def unit(lat, lon):
    la, lo = np.radians(lat), np.radians(lon)
    return np.stack([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)], -1)


def ll(v):
    v = v / np.linalg.norm(v, axis=-1, keepdims=True)
    return np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1))), np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360


def file_positions(o, per_block):
    """Position of every sample exactly as the file implies it (README 2.2): the block position is that of the first
    sample of the block, the others follow by straight interpolation towards the next block. No correction."""
    v = unit(o['glat'], o['glon'])
    n = v.shape[1]; out = np.full((v.shape[0], n * per_block, 3), np.nan)
    for j in range(per_block):
        f = j / per_block
        out[:, j:(n - 1) * per_block + j:per_block] = v[:, :-1] * (1 - f) + v[:, 1:] * f if j else v[:, :-1]
        if j == 0:
            out[:, (n - 1) * per_block] = v[:, -1]
    return ll(out)


def zenith(eta_deg, h=955.0):
    s = (RE + h) / RE * np.sin(np.radians(np.abs(eta_deg)))
    return np.where(s < 1, np.degrees(np.arcsin(np.clip(s, -1, 1))), np.nan)


def _inside(polys, lon, lat):
    """even-odd rule over all rings; lon in -180..180"""
    res = np.zeros(lon.shape, bool)
    x, y = lon.ravel(), lat.ravel(); r = res.ravel()
    order = np.argsort(y); ys = y[order]
    for p in polys:
        for ring in p:
            a, b = np.searchsorted(ys, [ring[:, 1].min(), ring[:, 1].max()])
            if a >= b: continue
            idx = order[a:b]; idx = idx[(x[idx] >= ring[:, 0].min()) & (x[idx] <= ring[:, 0].max())]
            if len(idx) == 0: continue
            g = shapely.Polygon(ring); shapely.prepare(g)
            r[idx] ^= shapely.contains_xy(g, x[idx], y[idx])
    return r.reshape(lon.shape)


def land_lake(lat, lon):
    """returns (land, lake) booleans; land excludes lakes"""
    lo = ((lon + 180) % 360) - 180
    ok = np.isfinite(lat) & np.isfinite(lo)
    la = np.where(ok, lat, 0); lo = np.where(ok, lo, 0)
    land = _inside(read_polys(os.path.join(HERE, 'ref/ne_land/ne_10m_land.zip'), 'ne_10m_land.shp'), lo, la)
    lake = _inside(read_polys(os.path.join(HERE, 'ref/ne_lakes/ne_10m_lakes.zip'), 'ne_10m_lakes.shp'), lo, la)
    return land & ~lake & ok, lake & ok


def hms(ms):
    ms = float(ms); return '%02d:%02d:%05.2f' % (ms // 3600000, ms % 3600000 // 60000, ms % 60000 / 1000)


def scene(force=False):
    """decoded arrays plus file positions, angles and land mask for both channels (cached)"""
    o = load(); c = os.path.join(HERE, 'scene.npz')
    if force or not os.path.exists(c):
        la, lo = file_positions(o, 4); la6, lo6 = file_positions(o, 2)
        land, lake = land_lake(la, lo)
        np.savez_compressed(c, lat=la.astype('f4'), lon=lo.astype('f4'), lat6=la6.astype('f4'), lon6=lo6.astype('f4'), land=land, lake=lake)
    z = np.load(c); o.update({k: z[k] for k in z.files})
    o['T11'] = np.where((o['c115'] >= 5) & (o['c115'] < 255), o['tab115'][o['c115']], np.nan)
    o['T67'] = np.where((o['c67'] >= 2) & (o['c67'] < 255), o['tab67'][o['c67']], np.nan)
    o['eta'] = (np.arange(368) - 184) * DTH; o['zen'] = zenith(o['eta'])
    return o


if __name__ == '__main__':
    t = [(51., 42., 'Caspian'), (88., 41., 'Tarim'), (108., 53.5, 'L Baikal'), (85., -80., 'Antarctica'), (77., 11., 'India'), (0., 0., 'Gulf of Guinea'), (-87., 44., 'L Michigan'), (75., 46.3, 'L Balkhash')]
    a, b = land_lake(np.array([x[1] for x in t]), np.array([x[0] for x in t]))
    for x, i, j in zip(t, a, b): print(x[2], 'land', bool(i), 'lake', bool(j))
    o = scene(True)
    m = np.isfinite(o['lat'])
    print('valid positions', m.sum(), 'land fraction', o['land'][m].mean(), 'lake samples', o['lake'].sum())
