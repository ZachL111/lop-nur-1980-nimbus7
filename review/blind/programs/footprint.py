"""11.5 um radiance averaged over the larger field of view of a 6.7 um sample (20 mrad circle against 7 mrad), using the true sample angles."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, zenith, RE, DTH
T_ = np.arange(150, 351, 10.); G67 = np.array([.0039, .0094, .0204, .0407, .0755, .1317, .2180, .3446, .5236, .7685, 1.094, 1.516, 2.050, 2.714, 3.524, 4.498, 5.652, 7.002, 8.563, 10.35, 12.38]); G11 = np.array([.2827, .4758, .7536, 1.135, 1.639, 2.281, 3.079, 4.046, 5.194, 6.532, 8.070, 9.813, 11.71, 13.93, 16.31, 18.90, 21.70, 24.71, 27.92, 31.35, 34.96])
from scipy.interpolate import CubicSpline
_s67, _s11 = CubicSpline(1 / T_[::-1], np.log(G67[::-1])), CubicSpline(1 / T_[::-1], np.log(G11[::-1])); _t = np.linspace(150, 350, 8001)
R67 = lambda t: np.exp(_s67(1 / np.asarray(t, float))); R11 = lambda t: np.exp(_s11(1 / np.asarray(t, float)))
Tb67 = lambda r: np.interp(np.log(np.maximum(r, 1e-9)), np.log(R67(_t)), _t); Tb11 = lambda r: np.interp(np.log(np.maximum(r, 1e-9)), np.log(R11(_t)), _t)
DR = np.radians(DTH)


def dist(A):
    """slant range (km) at angle A (file samples, nadir 184)"""
    e = np.abs(np.asarray(A, float) - 184) * DTH; z = zenith(e); return RE * np.sin(np.radians(z - e)) / np.sin(np.radians(np.maximum(e, .3)))


def average(img, Atrue, i, a, r=0.0100, step=8.02, fov2=True):
    """mean of img (scan x sample) over the circular 6.7 um field centred on scan i, angle a (array). img must be linear (radiance)."""
    a = np.atleast_1d(np.asarray(a, float)); num, den = np.zeros(a.shape), np.zeros(a.shape); D = dist(a)
    for d in range(-6, 7):
        if not 0 <= i + d < img.shape[0]: continue
        y = d * step / D; hw = np.sqrt(np.maximum(r ** 2 - y ** 2, 0)) / DR                     # half chord in samples
        use = hw > 0.05
        if not use.any(): continue
        A = Atrue[i + d]; f = img[i + d]; ok = np.isfinite(f) & np.isfinite(A)
        if ok.sum() < 10: continue
        x = np.linspace(-1, 1, 9)[None] * np.where(use, hw, 0)[:, None] + a[:, None]; v = np.interp(x, A[ok], f[ok], left=np.nan, right=np.nan).mean(1); w = np.where(use, hw, 0); g = np.isfinite(v) & use
        num[g] += (v * w)[g]; den[g] += w[g]
    return np.where(den > 0, num / np.maximum(den, 1e-12), np.nan)
