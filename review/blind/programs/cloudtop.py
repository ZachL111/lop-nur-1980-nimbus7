"""Question 4: cloud-top temperature and height from both channels.
The patch may fill only part of a sample and may be partly transparent. If both channels are dimmed by the same share, the ratio
    beta = (loss of 6.7 um radiance) / (loss of 11.5 um radiance), both over the SAME 6.7 um field of view,
depends only on how cold (high) the cloud top is.  beta is fitted over all 6.7 um samples near the patch; the background is a smooth surface.
The expected beta for a top at height h comes from rt67.npz (water vapour above the cloud included; its amount scaled so that the clear value equals the observed one)."""
import os, sys, json
import numpy as np
from scipy.optimize import brentq
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene
from geo import Geo
from footprint import average, R11, R67, Tb11, Tb67
o = scene(); G = Geo(); A = G.A_true; W0 = G.A67(0.0)                 # clock-model angles of both channels
T11, T67 = o['T11'].astype(float), o['T67'].astype(float); D = json.load(open(os.path.join(HERE, 'detect_v2.json'))); RTM = np.load(os.path.join(HERE, 'rt67.npz'))
NAMES = {'m': 'October (mean of b, c)', 'a': 'tropical', 'b': 'mid-latitude summer', 'c': 'mid-latitude winter', 'f': 'US Standard'}


def deficit(mem, scans, samples, thr=3.0, ref=None):
    """radiance missing in 11.5 um (patch only): clear background = plane fitted to samples of the box outside a 2-sample margin around the patch"""
    i0, i1 = scans; k0, k1 = samples; box = T11[i0:i1, k0:k1]; ii, kk = np.mgrid[i0:i1, k0:k1]; core = np.zeros(box.shape, bool)
    for a, b in mem: core |= (np.abs(ii - a) <= 1) & (np.abs(kk - b) <= 1)
    y = R11(box); ok = ~core & np.isfinite(box); X = np.stack([np.ones(box.shape), ii - ii.mean(), kk - kk.mean(), (kk - kk.mean()) ** 2], -1); w = np.ones(ok.sum())
    for _ in range(15):
        c = np.linalg.lstsq(X[ok] * w[:, None], y[ok] * w, rcond=None)[0]; r = y[ok] - X[ok] @ c; s = 1.4826 * np.median(np.abs(r)); w = 1 / np.sqrt(1 + (np.minimum(r, 0) / (1.5 * s)) ** 2)
    bg = X @ c; d = np.where(core, np.maximum(bg - y, 0), 0.0); d[(Tb11(bg) - box) < thr] = 0; full = np.zeros(T11.shape); full[i0:i1, k0:k1] = d; return full, float(np.median(bg[core])), float(Tb11(np.median(bg[core]))), float(s)


def fit_beta(full, i0, i1, j0, j1, c, deg=2, mask=None):
    E = np.array([average(full, A, i, W0[i, j0:j1] + c) for i in range(i0, i1)]); y = R67(T67[i0:i1, j0:j1]); ii, jj = np.mgrid[i0:i1, j0:j1]; u, v = (ii - ii.mean()) / 10., (jj - jj.mean()) / 5.
    cols = [E.ravel(), np.ones(E.size), u.ravel(), v.ravel(), (v ** 2).ravel(), (u * v).ravel(), (u ** 2).ravel()] + ([(v ** 3).ravel()] if deg > 2 else []); X = np.stack(cols, 1); ok = np.isfinite(X).all(1) & np.isfinite(y.ravel())
    if mask is not None: ok &= mask.ravel()
    c_, *_ = np.linalg.lstsq(X[ok], y.ravel()[ok], rcond=None); r = y.ravel()[ok] - X[ok] @ c_; s2 = r @ r / (ok.sum() - X.shape[1]); cov = np.linalg.inv(X[ok].T @ X[ok]) * s2 * 3.0                # factor 3: neighbouring 6.7 um samples overlap
    clear = (X[:, 1:] @ c_[1:]).reshape(E.shape); hit = E > .4 * E.max(); return -c_[0], np.sqrt(cov[0, 0]), float(np.average(clear, weights=np.maximum(E, 0) + 1e-12)), float(np.sqrt(s2)), E, y, clear


def expected(atm, zen, c67, c11, tops):
    """beta for opaque tops, with the water amount scaled so that the clear 6.7 um radiance equals the observed c67"""
    rad = RTM['rad_' + atm]; Z, F = RTM['zen'], RTM['fac']; R = np.array([[np.interp(zen, Z, rad[:, f, h]) for h in range(rad.shape[2])] for f in range(len(F))]); clear = R[:, -1]
    lf = float(np.interp(-c67, -clear, np.log(F))); R_ = np.array([np.interp(lf, np.log(F), R[:, h]) for h in range(R.shape[1] - 1)]); op = np.interp(tops, RTM['tops'], R_); cl = float(np.interp(lf, np.log(F), clear)); tc = np.interp(tops, RTM['z_' + atm], RTM['t_' + atm]); return (cl - op) / (c11 - R11(tc)), tc, float(np.exp(lf)), cl


def solve_height(atm, zen, c67, c11, b):
    tops = np.arange(3, 17.01, .05); be, tc, fac, cl = expected(atm, zen, c67, c11, tops); z, t = RTM['z_' + atm], RTM['t_' + atm]; trop = z[np.argmin(np.where((z > 5) & (z < 19), t, 999))]; ok = tops <= trop + 1e-6; x = np.where((be[ok][:-1] - b) * (be[ok][1:] - b) <= 0)[0]
    return (float(tops[ok][x[0]]), float(tc[ok][x[0]])) if len(x) else (np.nan, np.nan) if b < be[ok].max() else (np.inf, float(tc[ok].min())), fac, cl, float(be[ok].max())


def height_of(atm, t):
    z, T = RTM['z_' + atm], RTM['t_' + atm]; trop = int(np.argmin(np.where((z > 5) & (z < 19), T, 999))); return float(np.interp(-t, -T[:trop + 1], z[:trop + 1])) if t >= T[trop] else np.inf


PAT = {1: dict(cand=0, scans=(3034, 3070), samples=(16, 44), j=(8, 21), i=(3036, 3066)), 2: dict(cand=1, scans=(4328, 4358), samples=(262, 294), j=(131, 150), i=(4328, 4358)), 3: dict(cand=2, scans=(2940, 2962), samples=(246, 266), j=(123, 135), i=(2940, 2962))}
if __name__ == '__main__':
    C2 = json.load(open(os.path.join(HERE, 'channels3.json')))['c67']; out = {}; cands = [c for c in D['candidates'] if not c['fail']]; cands.sort(key=lambda c: -c['contrast'])
    for n, P in PAT.items():
        mem = [tuple(x) for x in cands[P['cand']]['members']]; i, k_ = PATCH = {1: (3048, 22), 2: (4341, 276), 3: (2950, 255)}[n]; zen = float(o['zen'][k_]); full, c11, t11, s11 = deficit(mem, P['scans'], P['samples']); tmin = float(T11[i, k_]); r = dict(tmin=tmin, zenith=zen, clear11=t11, members=len(mem)); B = []
        for c in (C2 - .5, C2 - .25, C2, C2 + .25, C2 + .5):
            for deg in (2, 3):
                for dj in (0, 1):
                    b, e, c67, s, E, y, cl = fit_beta(full, P['i'][0], P['i'][1], P['j'][0] + dj, P['j'][1] - dj, c, deg); B.append((c, deg, dj, b, e, c67, s))
        B = np.array(B); best = B[np.argmin(B[:, 6])]; cen = B[(np.abs(B[:, 0] - C2) < .01)]; b, e, c67 = cen[:, 3].mean(), np.hypot(cen[:, 4].mean(), B[:, 3].std()), cen[:, 5].mean(); r.update(beta=[float(b), float(e)], clear67=float(Tb67(c67)), beta_all=B.tolist(), noise67=float(cen[:, 6].mean()))
        print('patch %d: coldest %.1f K, clear 11.5 %.1f K, clear 6.7 %.1f K, zenith %.1f ; beta %.4f +- %.4f (spread over settings %.4f)' % (n, tmin, t11, r['clear67'], zen, b, e, B[:, 3].std()))
        b_black = lambda t: (c67 - R67(t)) / (c11 - R11(t)); tt = np.arange(190, 270, .25); bb = b_black(tt)
        r['no_water'] = [float(np.interp(-x, -bb, tt)) for x in (b, b - e, b + e)]; print('   if no water vapour lies above the cloud: top temperature %.1f K (%.1f to %.1f)' % tuple(r['no_water'])); r['atm'] = {}
        for a in 'mbcfa':
            h, fac, cl, mx = solve_height(a, zen, c67, c11, b); lo, hi = solve_height(a, zen, c67, c11, b - e)[0], solve_height(a, zen, c67, c11, b + e)[0]; r['atm'][a] = dict(two_channel=[h, lo, hi], water_factor=fac, clear_model=float(Tb67(cl)), max_beta=mx, coldest_sample_height=height_of(a, tmin))
            print('   %-22s coldest sample alone -> at least %.1f km | two channels: top %.1f km, %.1f K (range %.1f to %.1f km) | water x %.2f, largest possible beta %.4f' % (NAMES[a], height_of(a, tmin), h[0], h[1], lo[0], hi[0], fac, mx))
        E = np.array([average(full, A, x, W0[x] + C2) for x in (i,)])[0]; r['fill67'] = float(np.nanmax(E) / (c11 - R11(tmin))); out[n] = r
    json.dump(out, open(os.path.join(HERE, 'cloudtop.json'), 'w'), indent=1)
