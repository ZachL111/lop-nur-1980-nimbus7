"""Question 3b near each top patch, pooled estimate.
Every window within 1000 km gives a surface R2(dk, di).  Its log-likelihood is -n_eff/2 ln(1-R2), n_eff = samples/8.  All windows share one roll and pitch error
(yaw held near the whole-orbit value, 0.19 +- 0.10 deg), and each window may be worthless (cloud) with a mixture weight fitted from the data.
Settings fixed before the first run and the same for all three patches.   Run: stack_offsets.py <1..3> [max distance km]  -> stack_<n>.json"""
import os, sys, json
import numpy as np
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, unit, RE
from geo import Geo, Shore
from dem import Dem
import orbit as O, terrain as TR
PATCH = {1: (3048, 22), 2: (4341, 276), 3: (2950, 255)}; NS, NK = 36, 28; DK, DI = np.arange(-4, 4.01, .25), np.arange(-3, 3.01, .25)


def window_surface(o, G, sh, dem, i0, k0, mode):
    w = slice(i0, i0 + NS), slice(k0, k0 + NK); lat, lon = o['lat'][w], o['lon'][w]
    if not np.isfinite(lat).all(): return None
    c = np.median(lon); lr = (lon - c + 180) % 360 - 180; la0, la1 = lat.min() - 1.5, lat.max() + 1.5; cs = np.cos(np.radians(max(abs(la0), abs(la1))))
    lo0, lo1 = c + lr.min() - 2. / cs, c + lr.max() + 2. / cs; cc = (lo0 + 180) % 360 - 180; lo1 += cc - lo0; lo0 = cc; z = np.nan_to_num(dem(lat, lon)); land = o['land'][w].mean()
    M = sh.grid(lo0, lo1, la0, la1, .01, lonstep=.01 / cs); ms = o['t_ms'][i0 + NS // 2]; lam, la = np.radians(np.median(lon)), np.radians(np.median(lat)); s = TR.sun_vector(ms); day = (np.cos(la) * np.cos(lam) * s[0] + np.cos(la) * np.sin(lam) * s[1] + np.sin(la) * s[2]) > .1
    F, a0, b0 = TR.predictors(G, dem, M, i0, i0 + NS, k0, k0 + NK, 'file', ms, max(.3, float(np.nanmax(dem.a)) / 1000 + .05), day=day)
    use = [f for f in range(len(F)) if np.std(F[f]) > (0.02 if f == 0 else 0.04 if f == 1 else 1e-3)]      # enough shoreline, relief (km) or slope inside the window
    if not use or use == [2]: return None
    sun = use.index(2) if 2 in use else None; F = [F[f] for f in use]; T = o['T11'][w]; A = (G.A_file if mode == 'file' else G.A_true)[w]; ok = np.isfinite(T)
    for _ in range(3):
        S, C = TR.surface(T, A, F, a0, b0, i0, DK, DI, ok, sun); a, b = np.unravel_index(np.argmax(S), S.shape); ii, kk = np.mgrid[0:NS, 0:NK]
        P = np.stack([map_coordinates(f, [(ii + i0 - a0 + DI[a]) * TR.FS, (A - b0 + DK[b]) * TR.FS], order=1, mode='nearest') for f in F], -1); X = np.concatenate([np.stack([np.ones(T.shape), ii, kk], -1), P], -1)
        co, *_ = np.linalg.lstsq(X[ok], T[ok], rcond=None); r = T - X @ co; s_ = 1.4826 * np.nanmedian(np.abs(r[ok] - np.median(r[ok]))); new = np.isfinite(T) & (r > -3 * s_) & (r < 4 * s_)
        if new.sum() < .6 * T.size: break
        ok = new
    S, C = TR.surface(T, A, F, a0, b0, i0, DK, DI, ok, sun)
    return S, int(ok.sum()), float(np.std(z)), float(land), day


def partial(G, scan, A):
    P = lambda ds=0., da=0., **k: np.array(G.pos(scan + ds, A + da, mode='file', **k)); b = P(); en = lambda q: np.stack(O.enu_km(q[0], q[1], b[0], b[1]), -1)
    M = np.stack([en(P(da=.5)) / .5, en(P(ds=.5)) / .5], -1); I = np.linalg.inv(M); return np.stack([I @ (en(P(**{k: .05})) / .05) for k in ('roll', 'pitch', 'yaw')], -1), M          # d(dk,di)/d(angle) ; km east,north per sample, scan


if __name__ == '__main__':
    n = int(sys.argv[1]); far = float(sys.argv[2]) if len(sys.argv) > 2 else 1000.; i, k = PATCH[n]; o = scene(); G = Geo(); sh = Shore('f' if n == 2 else 'h'); la, lo = float(o['lat'][i, k]), float(o['lon'][i, k])
    ln = (lo + 180) % 360 - 180; dem = Dem(7, ln - 27, ln + 27, la - 15, la + 15); c = unit(la, lo); W = []
    span = int(far / 8) + 10
    for i0 in range(max(0, i - span - NS // 2), min(4860 - NS, i + span - NS // 2) + 1, 12):
        if i0 < 4231 < i0 + NS: continue
        for k0 in range(9, 357 - NK, 10):
            a, b = float(o['lat'][i0 + NS // 2, k0 + NK // 2]), float(o['lon'][i0 + NS // 2, k0 + NK // 2])
            if not np.isfinite(a) or 2 * np.arcsin(np.linalg.norm(unit(a, b) - c) / 2) * RE > far: continue
            q = {m: window_surface(o, G, sh, dem, i0, k0, m) for m in ('true', 'file')}
            if q['true'] is None or q['file'] is None: continue
            W.append(dict(i0=i0, k0=k0, lat=a, lon=b, q=q))
    J = np.stack([partial(G, w['i0'] + NS / 2, w['k0'] + NK / 2.)[0] for w in W]); Jp, Mp = partial(G, float(i), float(G.A_true[i, k])); Jp, Mp = np.squeeze(Jp), np.squeeze(Mp)
    rr, pp, yy = np.arange(-1.2, 1.201, .03), np.arange(-.9, .901, .03), np.arange(-.05, .431, .06); R, P, Y = np.meshgrid(rr, pp, yy, indexing='ij'); out = dict(patch=n, windows=len(W), max_km=far)
    for m in ('true', 'file'):
        LL = np.zeros(R.shape); terms = []
        for w, j in zip(W, J):
            S, ns, *_ = w['q'][m]; L = -(ns / 8.) / 2 * np.log(1 - np.clip(S, 0, .999)); L = L - L.max(); p = np.exp(L); p = p / p.sum() * p.size              # relative to 'no information' = 1
            dk = j[0, 0] * R + j[0, 1] * P + j[0, 2] * Y; di = j[1, 0] * R + j[1, 1] * P + j[1, 2] * Y
            terms.append(np.maximum(map_coordinates(p, [(di - DI[0]) / .25, (dk - DK[0]) / .25], order=1, mode='constant', cval=0.), 0))
        terms = np.array(terms); best = None
        for eps in (.1, .2, .3, .4, .5, .6, .7, .8, .9):                          # share of worthless windows
            # overlap: neighbouring windows share data; divide the summed log-likelihood by the overlap factor
            LLe = np.log(eps + (1 - eps) * terms).sum(0) / (NS / 12 * NK / 10) - .5 * ((Y - .19) / .10) ** 2
            if best is None or LLe.max() > best[0]: best = (LLe.max(), eps, LLe)
        _, eps, LLe = best; p = np.exp(LLe - LLe.max()); p /= p.sum(); mean = lambda q: float((p * q).sum()); sd = lambda q: float(np.sqrt((p * (q - mean(q)) ** 2).sum()))
        dkp = Jp[0, 0] * R + Jp[0, 1] * P + Jp[0, 2] * Y; dip = Jp[1, 0] * R + Jp[1, 1] * P + Jp[1, 2] * Y; e, nn = Mp[0, 0] * dkp + Mp[0, 1] * dip, Mp[1, 0] * dkp + Mp[1, 1] * dip
        out[m] = dict(worthless=eps, evidence=float(LLe.max()), roll=[mean(R), sd(R)], pitch=[mean(P), sd(P)], yaw=[mean(Y), sd(Y)], dk=[mean(dkp), sd(dkp)], di=[mean(dip), sd(dip)], east=[mean(e), sd(e)], north=[mean(nn), sd(nn)], peak=[float(R.flat[p.argmax()]), float(P.flat[p.argmax()])],
                      km_per_sample=[float(np.hypot(Mp[0, 0], Mp[1, 0])), float(np.hypot(Mp[0, 1], Mp[1, 1]))])
        print('patch %d %s: windows %d, worthless share %.1f, log-evidence over chance %.1f' % (n, m, len(W), eps, LLe.max()), '| roll %.3f+-%.3f pitch %.3f+-%.3f yaw %.2f+-%.2f' % (*out[m]['roll'], *out[m]['pitch'], *out[m]['yaw']), '| at the patch dk %.2f+-%.2f di %.2f+-%.2f -> move the position %.1f+-%.1f km east, %.1f+-%.1f km north (1 sample = %.1f km, 1 scan = %.1f km)' % (*out[m]['dk'], *out[m]['di'], *out[m]['east'], *out[m]['north'], *out[m]['km_per_sample']))
    json.dump(out, open(os.path.join(HERE, 'stack_%d%s.json' % (n, '' if far == 1000 else '_%d' % far)), 'w'), indent=1)
