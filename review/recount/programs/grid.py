"""Stage 2: the 10 km equal-area grid and the resampling of one pass onto it.
usage: grid.py part nparts [variant]   variant: terrain (main) | limb (no terrain fit of the single pass: roll from the Earth's limb, mean offsets for the rest)"""
import sys, os, json, time; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, geom
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
R0 = 6371.0072; LAT0, LON0 = 41.0, 93.0; CELL = 10.0
SH = float(os.environ.get('GRID_SHIFT', '0')); X0, Y0 = -2100.0 + SH, -1060.0 + SH; NX, NY = 420, 232                 # lower left corner; the core box 33-49 N, 72-114 E plus a margin of at least 150 km


def fwd(lat, lon):
    p, l = np.radians(lat), np.radians(np.asarray(lon) - LON0); p0 = np.radians(LAT0); k = np.sqrt(2 / (1 + np.sin(p0) * np.sin(p) + np.cos(p0) * np.cos(p) * np.cos(l)))
    return R0 * k * np.cos(p) * np.sin(l), R0 * k * (np.cos(p0) * np.sin(p) - np.sin(p0) * np.cos(p) * np.cos(l))


def inv(x, y):
    r = np.hypot(x, y) + 1e-9; c = 2 * np.arcsin(r / 2 / R0); p0 = np.radians(LAT0)
    return np.degrees(np.arcsin(np.cos(c) * np.sin(p0) + y * np.sin(c) * np.cos(p0) / r)), LON0 + np.degrees(np.arctan2(x * np.sin(c), r * np.cos(p0) * np.cos(c) - y * np.sin(p0) * np.sin(c)))


XC, YC = np.meshgrid(X0 + CELL * (np.arange(NX) + .5), Y0 + CELL * (np.arange(NY) + .5)); CLAT, CLON = inv(XC, YC)
CORE = (CLAT >= 33) & (CLAT <= 49) & (CLON >= 72) & (CLON <= 114)
# direction of east in grid axes (rotation of the projection)
_e = fwd(CLAT, CLON + .01); ROT = np.arctan2(_e[1] - YC, _e[0] - XC)
def cell_elev():
    tz = np.load(tape.INP + 'terrain.npz'); la, lo = np.meshgrid(tz['lat'].astype(float), tz['lon'].astype(float), indexing='ij'); x, y = fwd(la, lo); i, j = np.floor((y - Y0) / CELL).astype(int), np.floor((x - X0) / CELL).astype(int); ok = (i >= 0) & (i < NY) & (j >= 0) & (j < NX)
    z = np.maximum(tz['z'].astype(float), -155.)[ok]; n = np.zeros((NY, NX)); s = n.copy(); lk = n.copy(); np.add.at(n, (i[ok], j[ok]), 1); np.add.at(s, (i[ok], j[ok]), z); np.add.at(lk, (i[ok], j[ok]), tz['lake'][ok])
    return s / n / 1000., lk / n
p_ = tape.WORK + ('cache/elev.npz' if SH == 0 else 'cache/elev_%g.npz' % SH)
if not os.path.exists(p_): h_, l_ = cell_elev(); np.savez(p_ + '.tmp.npz', h=h_, lake=l_); os.replace(p_ + '.tmp.npz', p_)
H = np.load(p_)['h']; LAKE = np.load(p_)['lake']


def total(z, variant, mean=None):
    if variant == 'terrain': t = z['th0'].tolist() + [0, 0]; t = np.array(t) + z['tot']
    else: t = np.array(z['th0'].tolist() + [0, 0]) + mean
    return t


def resample(orbit, variant='terrain', mean=None, scale=0.0, zmax=75.0):
    z = np.load(tape.WORK + 'cache/reg/reg_%05d.npz' % orbit); x, tt, A, sc = z['x'], z['tt'], z['A'].astype(float), z['sc']; th = total(z, variant, mean); A = 184 + (A - 184) * (1 + scale)
    c = z['c115']; T = z['tab115'][c].astype('f4'); T[(c < 3) | (c == 255)] = np.nan
    # smooth mapping (time, angle) -> position on the ellipsoid
    si = np.unique(np.append(np.arange(0, len(tt), 5), len(tt) - 1)); tg = tt[si]; ag = np.arange(2., 367., 5.); AG = np.broadcast_to(ag, (len(si), len(ag))); kw = lambda s: dict(roll=(th[0] + th[3] * s)[:, None], pitch=(th[1] + th[4] * s)[:, None], yaw=th[2])
    la, lo, zen, ae, an, rng = geom.pos(x, tg, AG, full=True, **kw(sc[si])); px, py = fwd(la, lo); TG = np.broadcast_to(tg[:, None], la.shape); ok = np.isfinite(la) & (zen < 80) & (np.abs(px) < 2600) & (np.abs(py) < 1700)
    D = Delaunay(np.stack([px[ok], py[ok]], 1)); f1 = LinearNDInterpolator(D, np.stack([np.tan(np.radians(zen))[ok], ae[ok], an[ok]], 1)); f2 = LinearNDInterpolator(D, np.stack([TG[ok], AG[ok], zen[ok]], 1))
    q = f1(XC, YC); shift = H * q[..., 0]; cr, sr = np.cos(ROT), np.sin(ROT); ex, ey = q[..., 1] * cr - q[..., 2] * sr, q[..., 1] * sr + q[..., 2] * cr      # away from the ground track, in grid axes
    r = f2(XC + shift * ex, YC + shift * ey); tf, af, zc = r[..., 0], r[..., 1], r[..., 2]; bad = ~np.isfinite(tf); tf0 = np.where(bad, -1e9, tf)
    i = np.clip(np.searchsorted(tt, tf0), 1, len(tt) - 1); i = np.where(np.abs(tt[i - 1] - tf0) <= np.abs(tt[i] - tf0), i - 1, i); far = np.abs(tt[i] - tf0) > 0.95
    k0 = np.clip(np.round(np.where(bad, 184, af) - (A[i, 184] - 184)).astype(int), 0, 367); best = np.full(k0.shape, 1e9); k = k0.copy()
    for d in range(-3, 4):
        kk = np.clip(k0 + d, 0, 367); e = np.abs(A[i, kk] - np.where(bad, 184, af)); m = e < best; k[m], best[m] = kk[m], e[m]
    out = ~bad & ~far & (best < 1.2) & (zc <= zmax); near = np.where(out, T[i, k], np.nan).astype('f4')
    # average of all samples whose own ground point falls into the cell; empty cells take the nearest sample
    P = geom.pos(x, tt, A, full=True, **kw(sc)); la, lo, zn, ae, an, rng = P; fin = np.isfinite(la) & (zn <= zmax) & np.isfinite(T); lx, ly = fwd(np.where(fin, la, 0), np.where(fin, lo, 0)); rot = np.arctan2(*[a - b for a, b in zip(fwd(np.where(fin, la, 0), np.where(fin, lo, 0) + .01)[::-1], (ly, lx))]); tn = np.tan(np.radians(np.where(fin, zn, 0)))
    ux, uy = ae * np.cos(rot) - an * np.sin(rot), ae * np.sin(rot) + an * np.cos(rot); gi = lambda x_, y_: (np.clip(((y_ - Y0) / CELL).astype(int), 0, NY - 1), np.clip(((x_ - X0) / CELL).astype(int), 0, NX - 1)); lx, ly = np.where(fin, lx, 0), np.where(fin, ly, 0); ux, uy = np.where(fin, ux, 0), np.where(fin, uy, 0); h = H[gi(lx, ly)]
    for _ in range(4): h = .5 * h + .5 * H[gi(lx - h * tn * ux, ly - h * tn * uy)]
    gx, gy = lx - h * tn * ux, ly - h * tn * uy; a, b = np.floor((gy - Y0) / CELL).astype(int), np.floor((gx - X0) / CELL).astype(int); m = fin & (a >= 0) & (a < NY) & (b >= 0) & (b < NX); mm = (np.arange(368)[None] - 0) >= 0
    n = np.zeros((NY, NX)); s = n.copy(); np.add.at(n, (a[m], b[m]), 1); np.add.at(s, (a[m], b[m]), T[m]); mean_ = np.where((n > 0) & out, s / np.maximum(n, 1), near).astype('f4')
    return dict(near=near, mean=mean_, row=np.where(out, i, -1).astype('i2'), zen=np.where(bad, np.nan, zc).astype('f4'), ex=ex.astype('f4'), ey=ey.astype('f4'), t=(tf + (af - 184) * geom.DTH / 360 * 1.25), node_ms=float(z['node_ms']), year=int(z['year']), doy=int(z['doy']))


if __name__ == '__main__':
    part, n = int(sys.argv[1]), int(sys.argv[2]); variant = sys.argv[3] if len(sys.argv) > 3 else 'terrain'; scale = float(sys.argv[4]) if len(sys.argv) > 4 else 0.0; tag = sys.argv[5] if len(sys.argv) > 5 else variant
    mean = np.array(json.load(open(tape.WORK + 'cache/mean_corr.json'))) if variant != 'terrain' else None
    orb = sorted(int(f[4:9]) for f in os.listdir(tape.WORK + 'cache/reg') if f.startswith('reg_') and f.endswith('.npz')); os.makedirs(tape.WORK + 'cache/' + tag, exist_ok=True)
    for o in orb[part::n]:
        t0 = time.time(); g = resample(o, variant, mean, scale); np.savez(tape.WORK + 'cache/%s/g_%05d.npz' % (tag, o), **g); print(o, 'observed core share %.2f' % np.isfinite(g['near'])[CORE].mean(), 'mean T %.1f' % np.nanmean(g['near']), '%.1fs' % (time.time() - t0), flush=True)
