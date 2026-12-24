"""Measured and computed 6.7 um temperature for all clear cells of a pass.  usage: obsmap.py part nparts   -> cells_<orbit>.npz"""
import sys, os, time, datetime as dt; W = 'indep2/work/'; sys.path.insert(0, W)
import numpy as np
from scipy.ndimage import map_coordinates, minimum_filter, maximum_filter, uniform_filter
import era as E; from thir import *; from rt import RT
Z = np.load('indep2/input/terrain.npz'); TZ = Z['z'].astype('f4'); TLA, TLO = float(Z['lat'][0]), float(Z['lon'][0]); DLA, DLO = float(Z['lat'][1] - Z['lat'][0]), float(Z['lon'][1] - Z['lon'][0])
OFFJ = np.interp(np.arange(184), [25, 52, 79, 106, 133, 160], [-2.30, -2.33, -2.29, -2.17, -1.96, -1.63]); KJ = 2 * np.arange(184) + OFFJ
def ll(v): return np.degrees(np.arcsin(np.clip(v[..., 2], -1, 1))), np.degrees(np.arctan2(v[..., 1], v[..., 0])) % 360
def terr(la, lo): return map_coordinates(TZ, [(la - TLA) / DLA, (lo - TLO) / DLO], order=1, mode='nearest')
TS = uniform_filter(TZ, 5)
def hour_for(t):
    h = E.nearest_hour(t); o = h + dt.timedelta(hours=1 if t > h else -1)
    return h if E.have('q', h) and E.have('t', h) and E.have('z', h) else (o if E.have('q', o) and E.have('t', o) and E.have('z', o) else None)
def azim(la, lo, la2, lo2):
    a, b, d = np.radians(la), np.radians(la2), np.radians(lo2 - lo); return np.degrees(np.arctan2(np.sin(d) * np.cos(b), np.cos(a) * np.sin(b) - np.sin(a) * np.cos(b) * np.cos(d))) % 360
def slant(field, la, lo, zen, az, hkm):
    """field (27, ny, nx) at the points where the line of sight crosses the heights hkm (n, 27)"""
    s = np.sin(np.radians(zen))[:, None]; zh = np.arcsin(E.RE / (E.RE + np.maximum(hkm, 0)) * s); g = (np.radians(zen)[:, None] - zh) * E.RE
    a, b = E.move(la[:, None], lo[:, None], az[:, None], g); y = np.clip((a - 28) / .25, 0, 103.9999); x = np.clip((b - 66) / .25, 0, 255.9999); i, j = y.astype(int), x.astype(int); fy, fx = y - i, x - j; k = np.arange(27)[None]
    return (field[k, i, j] * (1 - fx) + field[k, i, j + 1] * fx) * (1 - fy) + (field[k, i + 1, j] * (1 - fx) + field[k, i + 1, j + 1] * fx) * fy
HG = np.arange(-500., 7001., 250.)
_ta = {}
def tair_grid(h):
    if h not in _ta:
        T, z = E.load('t', h), E.height(h); out = np.empty((len(HG), 105, 257), 'f4')
        for a in range(105):
            for b in range(257): out[:, a, b] = np.interp(HG, z[::-1, a, b], T[::-1, a, b])
        _ta.clear(); _ta[h] = out
    return _ta[h]
def prepare(n):
    """clear flags and geometry for all 6.7 um samples of one pass"""
    o = orbit(n); p4 = positions(o, 4); la, lo = ll(p4); inside = (la > 28.5) & (la < 53.5) & (lo > 66.5) & (lo < 123.5); s = np.where(inside.sum(1) > 20)[0]
    # ascending daytime part only: keep the longest run of scans in the box
    if len(s) == 0: return None
    cut = np.where(np.diff(s) > 200)[0]; runs = np.split(s, cut + 1); s = max(runs, key=len); i0, i1 = s[0], s[-1] + 1; la, lo, ins, p4 = la[i0:i1], lo[i0:i1], inside[i0:i1], p4[i0:i1]; T11, T67, sec = o['T11'][i0:i1], o['T67'][i0:i1], o['sec'][i0:i1]
    t_mid = o['t0'] + dt.timedelta(seconds=float(np.median(sec))); h = hour_for(t_mid)
    if h is None: return None
    zt = terr(np.where(ins, la, 40.), np.where(ins, lo, 90.)); Ta = map_coordinates(tair_grid(h), [(np.clip(zt, -400, 6900) + 500) / 250., (np.where(ins, la, 40.) - 28) / .25, (np.where(ins, lo, 90.) - 66) / .25], order=1, mode='nearest')
    D = np.where(ins, T11 - Ta, np.nan); bad = ~np.isfinite(D); lo_ = minimum_filter(np.where(bad, -999, D), (7, 5), mode='constant', cval=-999); hi_ = maximum_filter(np.where(bad, 999, D), (7, 5), mode='constant', cval=999); mean = uniform_filter(np.where(bad, 0, D), (7, 5)); m11 = uniform_filter(np.where(bad, 0, T11), (7, 5))
    k = np.clip(np.rint(KJ).astype(int), 0, 367); f = np.clip(KJ, 0, 366.999); a = f.astype(int); w = (f - a)[None, :, None]; v = p4[:, a] * (1 - w) + p4[:, a + 1] * w; v /= np.linalg.norm(v, axis=-1, keepdims=True); A, B = ll(v); g = 2 * np.arcsin(np.linalg.norm(v - p4[:, 184][:, None], axis=-1) / 2); zen = zen_of_gamma(g); sa, sb = la[:, 184], lo[:, 184]
    return dict(n=n, i0=i0, hour=h, t0=o['t0'], sec=sec, lat=A, lon=B, zen=zen, az=azim(A, B, sa[:, None], sb[:, None]), T67=T67, dmin=lo_[:, k], dmax=hi_[:, k], dmean=mean[:, k], T11=m11[:, k], T11c=T11[:, k], zt=zt[:, k], inside=ins[:, k], KJ=KJ, D=D, la11=la, lo11=lo, T11full=T11, Tafull=Ta, zfull=zt)
def cells(P, dlim=-5., dspread=10., nav=6, need=4, step=None):
    clear = P['inside'] & (P['dmin'] >= dlim) & (P['dmax'] - P['dmin'] <= dspread) & np.isfinite(P['T67']) & (P['zen'] < 75); N = P['T67'].shape[0] // nav; C = lambda x: x[:N * nav].reshape(N, nav, -1); c = C(clear); cnt = c.sum(1); mean = lambda x: np.where(cnt > 0, (np.where(c, C(x), 0)).sum(1) / np.maximum(cnt, 1), np.nan)
    j = np.arange(184); zm = np.nanmedian(P['zen'], 0); keep = (zm > 55) | ((zm > 30) & (j % 2 == 0)) | (j % 4 == 0); ok = (cnt >= need) & keep[None]; I, J = np.where(ok); q = lambda x: mean(x)[I, J]
    return dict(scan=I * nav + nav / 2. + P['i0'], j=J, lat=q(P['lat']), lon=q(P['lon']), zen=q(P['zen']), az=q(P['az']), T67=q(P['T67']), n=cnt[I, J], dmean=q(P['dmean']), dmin=np.where(c, C(P['dmin']), 999).min(1)[I, J], T11=q(P['T11']), zt=q(P['zt']), sec=np.repeat(P['sec'][:N * nav].reshape(N, nav).mean(1)[:, None], 184, 1)[I, J])
def simulate(c, h, rt, fields=None, jac=True):
    T, q, z = (E.load('t', h), np.maximum(E.load('q', h), 1e-7), E.height(h)) if fields is None else fields; n = len(c['lat']); out = np.full((n, 3), np.nan); rh = np.full((n, 3), np.nan)
    if n == 0: return out, rh
    y = np.clip(((c['lat'] - 28) / .25), 0, 103.99).astype(int); x = np.clip(((c['lon'] - 66) / .25), 0, 255.99).astype(int); hk = z[:, y, x].T / 1e3; Ts, lq, zs = slant(T, c['lat'], c['lon'], c['zen'], c['az'], hk), slant(np.log(q), c['lat'], c['lon'], c['zen'], c['az'], hk), slant(z, c['lat'], c['lon'], c['zen'], c['az'], hk); qs = np.exp(lq); R = 100 * E.vap(qs, E.LEV[None]) / E.psat_ice(Ts); up = lambda x: np.where((x >= 7) & (x <= 11), 1.2, 1.); al = lambda x: 1.2
    for a in range(n):
        ps = float(np.exp(np.interp(max(c['zt'][a], zs[a, -1]), zs[a, ::-1], np.log(E.LEV[::-1])))); kw = dict(z=zs[a], zen=c['zen'][a], psurf=ps, tsurf=c['T11'][a]); out[a, 0] = rt.profile(Ts[a], qs[a], **kw)
        if jac: out[a, 1] = rt.profile(Ts[a], qs[a], fac=al, **kw); out[a, 2] = rt.profile(Ts[a], qs[a], fac=up, **kw)
        g = (zs[a] >= 7000) & (zs[a] <= 11000); g2 = (zs[a] >= 8000) & (zs[a] <= 11000); rh[a] = R[a][g].mean(), R[a][g2].max(), R[a][(zs[a] >= 4000) & (zs[a] < 7000)].mean()
    return out, rh
if __name__ == '__main__':
    part, npart = int(sys.argv[1]), int(sys.argv[2]); rt = RT(thin=20); L = [n for n in sorted(FILES)][part::npart]
    if part == 0: L = [9992, 9991] + [n for n in L if n not in (9991, 9992)]
    dl = float(sys.argv[3]) if len(sys.argv) > 3 else -5.; OUT = W + (sys.argv[4] + '/' if len(sys.argv) > 4 else '')
    for n in L:
        t = time.time(); P = prepare(n)
        if P is None: print(n, 'nothing usable', flush=True); continue
        c = cells(P, dl, 10. if dl >= -5 else 15.); s, rh = simulate(c, P['hour'], rt); np.savez(OUT + 'cells_%05d.npz' % n, hour=P['hour'].strftime('%Y%m%d%H'), t0=str(P['t0']), sim=s, rh=rh, **c); d = c['T67'] - s[:, 0]
        print('%5d %s cells %5d  measured - computed: median %+.2f  spread %.2f K  %.0f s' % (n, P['hour'], len(d), np.nanmedian(d) if len(d) else np.nan, np.nanstd(d) if len(d) else np.nan, time.time() - t), flush=True)
