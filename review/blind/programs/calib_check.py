"""Question 1: is the count-to-temperature conversion right?  Three independent routes to the same numbers:
(a) the 256-entry tables in this file's header, (b) Table 9-3 of the Nimbus 7 Users' Guide, (c) Planck function x spectral response (Table 9-2)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load
o = load()
r67 = dict(zip(np.round(np.arange(6.20, 7.401, .05), 2), [0, .0071, .0141, .1013, .1884, .5103, .8322, .9135, .9948, .9373, .8799, .9393, .9987, .9993, 1, .9597, .9195, .7165, .5135, .2848, .0562, .0312, .0061, .0031, 0]))
r11 = dict(zip(np.round(np.arange(9.9, 13.101, .1), 1), [.0248, .0295, .0769, .1996, .4333, .5871, .7550, .8355, .8927, .8580, .8844, .9224, .9890, 1, .9928, .9575, .9166, .8888, .9379, .9426, .8985, .8657, .8748, .8288, .7758, .6546, .5303, .4257, .2591, .1071, .0407, .0147, 0]))
T = np.arange(150, 351, 10.); G67 = np.array([.0039, .0094, .0204, .0407, .0755, .1317, .2180, .3446, .5236, .7685, 1.094, 1.516, 2.050, 2.714, 3.524, 4.498, 5.652, 7.002, 8.563, 10.35, 12.38])
G11 = np.array([.2827, .4758, .7536, 1.135, 1.639, 2.281, 3.079, 4.046, 5.194, 6.532, 8.070, 9.813, 11.71, 13.93, 16.31, 18.90, 21.70, 24.71, 27.92, 31.35, 34.96])
def rad(resp, t):
    w = np.array(sorted(resp)); f = np.array([resp[x] for x in w]); ww = np.linspace(w[0], w[-1], 2001); ff = np.interp(ww, w, f)
    B = 1.191043e8 / ww ** 5 / (np.exp(14387.77 / (ww * np.asarray(t)[..., None])) - 1); return np.trapezoid(B * ff, ww, axis=-1)          # W m-2 sr-1
out = {}
for name, tab, sc, G, resp in (('11.5', o['tab115'], 8., G11, r11), ('6.7', o['tab67'], 64., G67, r67)):
    L = np.arange(256) / sc; ok = np.arange(256) >= 1
    tg = np.interp(np.log(L[1:]), np.log(G), T); use = (L[1:] >= G[0]) & (L[1:] <= min(G[-1], L[-2])); d1 = (tab[1:] - tg)[use]
    tt = np.linspace(130, 360, 4601); tp = np.interp(np.log(L[1:]), np.log(rad(resp, tt)), tt); d2 = (tab[1:] - tp)[use]
    d3 = tab[1:-1][use[:-1]] - tg[1:][use[:-1]]                                  # what an off-by-one table index would give
    out[name] = dict(vs_guide=[float(np.median(d1)), float(np.abs(d1).max())], vs_planck=[float(np.median(d2)), float(np.abs(d2).max())], off_by_one=float(np.median(np.abs(d3))))
    print('%s um: header table minus Users Guide table 9-3: median %.2f K, largest %.2f K ; minus Planck x response: median %.2f K, largest %.2f K ; an index shifted by one would miss by %.2f K' % (name, *out[name]['vs_guide'], *out[name]['vs_planck'], out[name]['off_by_one']))
for t in (200, 215, 230, 250, 270, 290, 300): print('  one count at %d K = %.2f K (11.5) , %.2f K (6.7)' % (t, .125 / ((rad(r11, t + .5) - rad(r11, t - .5))), (1 / 64) / (rad(r67, t + .5) - rad(r67, t - .5))))
json.dump(out, open(os.path.join(HERE, 'calib_check.json'), 'w'), indent=1)
h = o['hk']; h = np.where(h == 255, -1, h); g = (h[:, 0] >= 0)
print('housekeeping (C = count x 0.2): housing %.1f %.1f %.1f, scan motor %.1f, electronics %.1f, detectors %.1f %.1f ; space counts %d %d, housing counts %d %d (medians); records with 255: %s' % (*[np.median(h[h[:, j] >= 0, j]) * .2 for j in range(7)], *[np.median(h[:, j]) for j in range(7, 11)], np.where((o['hk'][:, :7] == 255).any(1) | (o['hk'][:, 5] > 200))[0] + 2))
# housing radiance check: space count and housing count are two points of a straight line
