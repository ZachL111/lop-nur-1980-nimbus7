"""Positions of any (scan, angle, height) from the recovered orbit, with the file's own attitude or a corrected one; shoreline rasters."""
import os, sys, struct, zipfile
import numpy as np
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, DTH
import orbit as O

class Geo:
    def __init__(self):
        f = np.load(os.path.join(HERE, 'fileorbit.npz')); a = np.load(os.path.join(HERE, 'fileatt.npz')); o = load()
        self.x = f['x']; self.t = f['t']; self.A_file = f['A_file'].astype(float); g = np.load(os.path.join(HERE, 'angles.npz')); self.A_true = g['A_true'].astype(float); self.base = g['base']; self.g67 = g['g67']   # clock model (clock.py)
        self.pitch, self.yaw, self.bad = a['pitch'], a['yaw'], a['bad']; self.o = o
        x = self.x; e = np.hypot(x[1], x[2]); w = np.arctan2(x[2], x[1]); self.kp = (x[0], e, x[3], x[4], w, x[5] - w)
        self.idx = np.arange(4860.)
        # default correction to the pointing (degrees); filled by the coast fit
        self.roll0, self.pitch0, self.yaw0 = 0.0, 0.0, 0.0
    def A67(self, c67=None):
        """angle of every 6.7 um sample in the same units (channel offset c67 from channels3.json)"""
        if c67 is None: import json; c67 = json.load(open(os.path.join(HERE, 'channels3.json')))['c67']
        j = np.arange(184); q = self.o['q'].astype(int); n = (((2 * j[None] - q[:, None] - 1) % 34) - 1) // 2; return 2. * j[None] + self.g67[n] + self.base[:, None] + c67
    def sat(self, scan):
        """scan = fractional 0-based scan index -> time, Earth-fixed position, inertial velocity"""
        t = np.interp(scan, self.idx, self.t); s = np.shape(t); r, v, u = O.kepler(self.kp, np.atleast_1d(t).ravel()); return t, r.reshape(s + (3,)), v.reshape(s + (3,))
    def pos(self, scan, A, h=0.0, mode='file', roll=0.0, pitch=0.0, yaw=0.0, ecef=False):
        """scan, A broadcastable. A in file-sample units (nadir = 184). h km. mode 'file' = the file's own changing attitude, 'level' = no attitude motion.
        roll, pitch, yaw = extra corrections in degrees."""
        scan, A = np.broadcast_arrays(np.asarray(scan, float), np.asarray(A, float)); us = np.unique(scan); inv = np.searchsorted(us, scan)
        _, r, v = self.sat(us); x = self.x
        if mode == 'file': p, y = np.interp(us, self.idx, self.pitch), np.interp(us, self.idx, self.yaw)
        else: p, y = np.zeros(len(us)), np.zeros(len(us))
        R, V, p, y = r[inv], v[inv], p[inv] + np.radians(pitch), y[inv] + np.radians(yaw)
        eta = np.radians((A - 184) * DTH) * (1 + x[7]) + x[6]; dt = (A - 184) * DTH / 360 * 1.25
        R = R + (V - np.cross(np.array([0, 0, O.WE]), R)) * dt[..., None]
        z = -O.geodetic_nadir(R); X = V - (V * z).sum(-1, keepdims=True) * z; X /= np.linalg.norm(X, axis=-1, keepdims=True); Y = np.cross(z, X)
        X1 = X * np.cos(y)[..., None] + Y * np.sin(y)[..., None]; Y1 = -X * np.sin(y)[..., None] + Y * np.cos(y)[..., None]
        e = eta + np.radians(roll); d = -z * np.cos(e)[..., None] + Y1 * np.sin(e)[..., None]; d = d * np.cos(p)[..., None] + X1 * np.sin(p)[..., None]
        P = O.hit(R, d, h if np.isscalar(h) else 0.0) if np.isscalar(h) else hit_var(R, d, h)
        if ecef: return P, R, d
        return O.to_ll(P)

def hit_var(R, d, h):
    a = O.AE + h; b = O.AE * (1 - O.FL) + h; s = np.stack([1 / a, 1 / a, 1 / b], -1); Q, D = R * s, d * s
    A = (D * D).sum(-1); B = (Q * D).sum(-1); C = (Q * Q).sum(-1) - 1; q = B * B - A * C
    return R + d * np.where(q > 0, (-B - np.sqrt(np.maximum(q, 0))) / A, np.nan)[..., None]

class Shore:
    """GSHHG polygons (binary format v2.3.7). mask() returns 1 land, 0 water on a regular grid; level 2 lakes optional."""
    def __init__(self, res='h'):
        z = zipfile.ZipFile(os.path.join(HERE, 'ref/gshhg/gshhg-bin-2.3.7.zip')); n = [k for k in z.namelist() if k.endswith('gshhs_%s.b' % res)][0]; b = z.read(n)
        off = 0; self.p = []
        while off < len(b):
            h = struct.unpack_from('>11i', b, off); off += 44; m = h[1]; lev = h[2] & 255
            self.p.append((lev, h[3] / 1e6, h[4] / 1e6, h[5] / 1e6, h[6] / 1e6, h[7] / 10 ** ((h[2] >> 26) & 63) if (h[2] >> 26) else h[7] / 10., off, m)); off += 8 * m
        self.b = b
        self.box = np.array([q[1:5] for q in self.p]); self.lev = np.array([q[0] for q in self.p]); self.area = np.array([q[5] for q in self.p])
    def xy(self, off, m): return np.frombuffer(self.b, '>i4', 2 * m, off).reshape(-1, 2) / 1e6
    def grid(self, lon0, lon1, lat0, lat1, step=0.01, levels=(1, 2, 3, 4, 5), min_km2=1.0, lonstep=None):
        ls = lonstep or step; nx, ny = int(round((lon1 - lon0) / ls)), int(round((lat1 - lat0) / step)); im = Image.new('L', (nx, ny), 0); dr = ImageDraw.Draw(im)
        for lev in levels:
            for sh in (-360, 0, 360):
                m = (self.lev == lev) & (self.box[:, 3] >= lat0) & (self.box[:, 2] <= lat1) & (self.box[:, 1] + sh >= lon0) & (self.box[:, 0] + sh <= lon1) & (self.area >= min_km2)
                for j in np.where(m)[0]:
                    l, w, e, s_, n, area, off, cnt = self.p[j]; q = self.xy(off, cnt); X = np.where(q[:, 0] > e + 1e-6, q[:, 0] - 360, q[:, 0]) + sh if w < 0 else q[:, 0] + sh
                    if lev == 5:                                  # Antarctic ice front: close the polygon over the pole
                        q = np.vstack([q, [[q[-1, 0], -90.0], [q[0, 0], -90.0]]]); X = q[:, 0] + sh
                    pts = np.stack([(X - lon0) / ls, (lat1 - q[:, 1]) / step], 1); dr.polygon(list(map(tuple, pts)), fill=1 if lev in (1, 3, 5) else 0)
        return Mask(np.asarray(im), lon0, lat1, step, ls)

class Mask:
    def __init__(self, a, lon0, lat1, step, ls): self.a, self.lon0, self.lat1, self.step, self.ls = a, lon0, lat1, step, ls
    def __call__(self, lat, lon):
        lon = (lon - self.lon0) % 360 + self.lon0; i = np.floor((self.lat1 - lat) / self.step); j = np.floor((lon - self.lon0) / self.ls)
        ok = (i >= 0) & (j >= 0) & (i < self.a.shape[0]) & (j < self.a.shape[1]); r = np.full(np.shape(lat), np.nan)
        r[ok] = self.a[i[ok].astype(int), j[ok].astype(int)]; return r

if __name__ == '__main__':
    G = Geo(); o = G.o
    la, lo = G.pos(np.arange(4860.)[:, None], G.A_file[:, 8:360:4], mode='file'); e, n = O.enu_km(la, lo, o['glat'][:, 2:90], o['glon'][:, 2:90])
    print('model of the file positions against the file: median distance %.2f km, 95 %% %.2f km (groups 3-90)' % (np.nanmedian(np.hypot(e, n)), np.nanpercentile(np.hypot(e, n), 95)))
