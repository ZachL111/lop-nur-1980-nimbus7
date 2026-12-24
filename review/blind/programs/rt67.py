"""What does the 6.7 um channel read above an opaque cloud whose top is at height h?  Line-by-line water vapour calculation (public line list, main isotope),
AFGL 1986 atmospheres (a tropical, b mid-latitude summer, c mid-latitude winter, d subarctic summer, e subarctic winter, f US Standard), Users' Guide spectral response.
Out: rt67.npz with T67(atmosphere, zenith, cloud top height, water factor) and the clear-sky value."""
import os, sys, json
import numpy as np
from scipy.special import wofz
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from footprint import Tb67
C2 = 1.4387769; NA = 6.02214076e23; MW = 18.0153
resp = dict(zip(np.round(np.arange(6.20, 7.401, .05), 2), [0, .0071, .0141, .1013, .1884, .5103, .8322, .9135, .9948, .9373, .8799, .9393, .9987, .9993, 1, .9597, .9195, .7165, .5135, .2848, .0562, .0312, .0061, .0031, 0]))
L = np.genfromtxt(os.path.join(HERE, 'ref/lines/h2o_1300_1660.txt'), delimiter=','); L = L[np.isfinite(L[:, :5]).all(1) & (L[:, 1] > 3e-26)]
DN = 0.005; nu = np.arange(1352., 1612., DN); wl = 1e4 / nu; f = np.interp(wl, sorted(resp), [resp[x] for x in sorted(resp)])
ZEN = np.array([0., 20., 28., 36.5, 50., 60., 65., 70.2, 74.]); FAC = np.array([.05, .1, .2, .33, .5, 1., 1.5, 2., 3., 4., 8.]); TOPS = np.arange(0, 18.01, 1.)


def planck_w(t): return 1.191043e-8 * nu ** 3 / (np.exp(C2 * nu / t) - 1)                    # W m-2 sr-1 / cm-1


def xsec(p, t):
    """cross-section (cm2 per molecule) at pressure p (hPa), temperature t"""
    Q = (296. / t) ** 1.5; s = L[:, 1] * Q * np.exp(-C2 * L[:, 6] * (1 / t - 1 / 296.)) * (1 - np.exp(-C2 * L[:, 0] / t)) / (1 - np.exp(-C2 * L[:, 0] / 296.)); g = L[:, 2] * p / 1013.25 * (296. / t) ** L[:, 4]; d = L[:, 0] * 3.581163e-7 * np.sqrt(t / MW); sg = d / np.sqrt(np.log(2)); out = np.zeros(len(nu))
    for x0, s0, g0, sg0 in zip(L[:, 0] + L[:, 5] * p / 1013.25, s, g, sg):
        a, b = np.searchsorted(nu, (x0 - 25, x0 + 25))
        if b <= a: continue
        x = nu[a:b] - x0; near = np.abs(x) < 0.6; v = s0 * g0 / np.pi / (x * x + g0 * g0); v[near] = s0 * wofz((x[near] + 1j * g0) / sg0).real / (sg0 * np.sqrt(np.pi)); out[a:b] += v
    return out


if __name__ == '__main__':
    res = {}; 
    def table(a):
        P = np.genfromtxt(os.path.join(HERE, 'ref/atm/table_1%s.csv' % a), delimiter=',', names=True); use = P['z'] <= 25; return [P[c][use] for c in ('z', 'p', 't', 'n', 'H2O')]
    I1 = int(np.where(FAC == 1)[0][0]); Ih, I2 = int(np.where(FAC == .5)[0][0]), int(np.where(FAC == 2)[0][0]); I70, I36, I60 = (int(np.argmin(abs(ZEN - x))) for x in (70.2, 36.5, 60.))
    for a, name in zip('abcfm', ('tropical', 'midlat summer', 'midlat winter', 'US standard', 'October (b+c)/2')):
        if a == 'm': S, V = table('b'), table('c'); z, p, t, n, q = S[0], np.sqrt(S[1] * V[1]), .5 * (S[2] + V[2]), np.sqrt(S[3] * V[3]), np.sqrt(S[4] * V[4])
        else: z, p, t, n, q = table(a)
        lay = [(z[i], z[i + 1], np.sqrt(p[i] * p[i + 1]), .5 * (t[i] + t[i + 1]), (n[i] * n[i + 1]) ** .5 * (q[i] * q[i + 1]) ** .5 * 1e-6 * (z[i + 1] - z[i]) * 1e5, t[i], t[i + 1]) for i in range(len(z) - 1)]
        tau = np.array([xsec(l[2], l[3]) * l[4] for l in lay]); B = np.array([planck_w(l[3]) for l in lay]); out = np.zeros((len(ZEN), len(FAC), len(TOPS) + 1)); w = np.zeros((len(ZEN), len(lay)))
        for zi, ze in enumerate(ZEN):
            for fi, fa in enumerate(FAC):
                # path length factor with a spherical Earth, for each layer
                sec = np.array([1 / np.sqrt(1 - (6371 * np.sin(np.radians(ze)) / (6371 + .5 * (l[0] + l[1]))) ** 2) for l in lay]); tt = np.exp(-tau * (fa * sec)[:, None]); up = np.ones(len(nu)); rad = np.zeros(len(nu)); acc = []
                for i in range(len(lay) - 1, -1, -1):
                    c = B[i] * (1 - tt[i]) * up; rad = rad + c; up = up * tt[i]; acc.append((lay[i][0], rad.copy(), up.copy()))
                    if fa == 1: w[zi, i] = (c * f).sum()
                for hi, h in enumerate(TOPS):
                    r, u = [(x[1], x[2]) for x in acc if abs(x[0] - h) < 1e-6][0]; tc = np.interp(h, z, t); out[zi, fi, hi] = ((r + u * planck_w(tc)) * f).sum() * DN
                out[zi, fi, -1] = ((acc[-1][1] + acc[-1][2] * planck_w(t[0])) * f).sum() * DN
        res[a] = (out, z, t, p, w); T = Tb67(out); pwv = sum(l[4] for l in lay) * MW / NA * 10
        print('%-14s water %.1f mm | clear 6.7 um at zenith 0/36.5/60/70: %.1f %.1f %.1f %.1f K | water x0.5: %.1f, x2: %.1f (zenith 36.5)' % (name, pwv, T[0, I1, -1], T[I36, I1, -1], T[I60, I1, -1], T[I70, I1, -1], T[I36, Ih, -1], T[I36, I2, -1]))
        for ze in (I36, I70): print('    zenith %.0f, opaque top at 4,6,8,9,10,11,12,13,14 km -> T67 ' % ZEN[ze] + ' '.join('%.1f' % T[ze, I1, h] for h in (4, 6, 8, 9, 10, 11, 12, 13, 14)) + '  cloud itself ' + ' '.join('%.1f' % np.interp(h, z, t) for h in (4, 6, 8, 9, 10, 11, 12, 13, 14)) + ' | half of the signal comes from above %.1f km' % np.interp(.5, np.cumsum(w[ze][::-1]) / w[ze].sum(), z[:-1][::-1]))
    np.savez(os.path.join(HERE, 'rt67.npz'), zen=ZEN, fac=FAC, tops=TOPS, **{'rad_' + a: r[0] for a, r in res.items()}, **{'z_' + a: r[1] for a, r in res.items()}, **{'t_' + a: r[2] for a, r in res.items()})
