"""Radiative transfer for the 6.7 um channel with my own line list (lines.py).  Fixed pressure grid (every ERA5 layer cut into sublayers), cross-sections tabulated for three temperatures per sublayer,
linear-in-optical-depth emission, slant path on a sphere, surface as a black body.  Water vapour lines only (cut at 25 cm-1), no continuum, no methane."""
import sys, os
W = 'indep2/work/'; sys.path.insert(0, W)
import numpy as np
from scipy.special import wofz
from era import LEV, G as GRAV
from thir import planck_nu, resp_nu, orbit
NA = 6.02214076e23; MW = 18.01528e-3; C2 = 1.438776877; RE = 6371.0
SUB = {p: 3 for p in range(26)}; PG = [2., 10., 25.]
def grid():
    e = [1., 5., 20.] + [50.]
    for a, b in zip(LEV[:-1], LEV[1:]): n = 3 if b > 150 and b - a >= 25 else 2; e += list(np.exp(np.linspace(np.log(a), np.log(b), n + 1)))[1:]
    return np.array(e)
PE = grid(); PM = np.sqrt(PE[:-1] * PE[1:]); NL = len(PM)
TREF = np.interp(np.log(PM), np.log([1, 50, 150, 250, 400, 600, 950]), [240, 214, 214, 224, 244, 264, 284]); DT = 22.
STEP = .01; NU = np.arange(1353., 1612., STEP)
def gamma_n(J): return np.maximum(.025, .1065 - .0062 * np.maximum(J - 1, 0)), np.clip(.80 - .025 * J, .45, .8)
def xsec(p, T, L, nu=NU):
    s = L[:, 1] * (296 / T) ** 1.5 * np.exp(-C2 * L[:, 3] * (1 / T - 1 / 296.)) * (1 - np.exp(-C2 * L[:, 0] / T)) / (1 - np.exp(-C2 * L[:, 0] / 296.)); g0, n = gamma_n(L[:, 2]); g = g0 * p / 1013.25 * (296 / T) ** n; dd = L[:, 0] * 3.581163e-7 * np.sqrt(T / 18.01528) / np.sqrt(np.log(2)); out = np.zeros(len(nu)); st = nu[1] - nu[0]
    for x0, s0, gg, d in zip(L[:, 0], s, g, dd):
        a, b = np.searchsorted(nu, (x0 - 25, x0 + 25))
        if b <= a: continue
        x = nu[a:b] - x0; v = s0 * gg / np.pi / (x * x + gg * gg); u, w = np.searchsorted(x, (-.3, .3))
        if w > u: v[u:w] = s0 * wofz((x[u:w] + 1j * gg) / d).real / (d * np.sqrt(np.pi))
        out[a:b] += v
    return out
def build(total=1.06e-17, hw=1., wscale=1.):
    import lines
    L = lines.make(total, hw); L = L[(L[:, 1] > 2e-27) & (L[:, 0] > 1328) & (L[:, 0] < 1637)]
    tab = np.array([[np.log(xsec(p * wscale, t + d, L)) for d in (-DT, 0, DT)] for p, t in zip(PM, TREF)], 'f4'); return tab, len(L)
class RT:
    def __init__(self, name='xs.npz', thin=5):
        z = np.load(W + name)['tab']; self.nu = NU[::thin]; self.k = z[:, :, ::thin].astype('f8'); self.f = resp_nu(self.nu); self.k2 = (self.k[:, 2] - 2 * self.k[:, 1] + self.k[:, 0]) / 2; self.k1 = (self.k[:, 2] - self.k[:, 0]) / 2; self.k0 = self.k[:, 1]
        tt = np.arange(150., 320.1, .5); self.tt = tt; self.R = np.log([(planck_nu(self.nu, x) * self.f).sum() for x in tt])
    def tb(self, rad): return np.interp(np.log(rad), self.R, self.tt)
    def profile(self, T, q, z=None, zen=0., psurf=950., tsurf=None, weights=False, fac=None):
        """T, q on ERA5 levels (already along the slant path), zen at the ground, psurf in hPa. fac: function of height km -> factor on q. Returns brightness temperature."""
        lp = np.log(LEV); lq = np.log(np.maximum(q, 1e-7)); e = np.log(PE); Te = np.interp(e, lp, T); qe = np.exp(np.interp(e, lp, lq)); m = np.log(PM); Tm = np.interp(m, lp, T); qm = np.exp(np.interp(m, lp, lq)); zz = z if z is not None else 7.5e3 * np.log(1013.25 / LEV); zm = np.interp(m, lp, zz) / 1e3
        bot = np.minimum(PE[1:], psurf); use = bot > PE[:-1]; dp = np.where(use, bot - PE[:-1], 0) * 100
        if fac is not None: qm = qm * fac(zm)
        sec = 1 / np.sqrt(1 - (RE * np.sin(np.radians(zen)) / (RE + np.maximum(zm, 0))) ** 2); u = qm * dp / GRAV / MW * NA * 1e-4 * sec          # molecules per cm2 along the path
        x = ((Tm - TREF) / DT)[:, None]; tau = np.exp(self.k0 + self.k1 * x + self.k2 * x * x) * u[:, None]; t = np.exp(-tau); B = planck_nu(self.nu[None], Te[:, None]); ab = 1 - t; g = np.where(tau > 1e-3, 1 / np.maximum(tau, 1e-3) - t / np.maximum(ab, 1e-12), .5 - tau / 12)
        up = np.vstack([np.ones(len(self.nu)), np.cumprod(t, 0)]); em = up[:-1] * ab * (B[:-1] + (B[1:] - B[:-1]) * g); ts = tsurf if tsurf is not None else np.interp(np.log(psurf), lp, T); r = em.sum(0) + up[-1] * planck_nu(self.nu, ts); I = (r * self.f).sum(); Tb = float(self.tb(I))
        if weights: w = (em * self.f).sum(1) / I; return Tb, zm, w, float((up[-1] * planck_nu(self.nu, ts) * self.f).sum() / I)
        return Tb
if __name__ == '__main__':
    import time; t = time.time(); tab, n = build(); np.savez(W + 'xs.npz', tab=tab); print('sublayers', NL, 'lines used', n, 'table', tab.shape, '%.0f s' % (time.time() - t))
