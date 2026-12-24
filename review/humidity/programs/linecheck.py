import sys; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np, lines
from rt import gamma_n, xsec, NU, NA
from thir import resp_nu
L = lines.make(); C2 = 1.438776877; T = 260.
s = L[:, 1] * (296 / T) ** 1.5 * np.exp(-C2 * L[:, 3] * (1 / T - 1 / 296.)); g0, n = gamma_n(L[:, 2]); g = g0 * (296 / T) ** n; k = 6.02214e23 / 18.01528
RW = {(1350, 1450): (134.4, .230), (1450, 1550): (632.9, .320), (1550, 1650): (331.2, .296), (1650, 1750): (434.1, .452), (1750, 1850): (136.0, .359)}
for (a, b), (r1, r2) in RW.items():
    m = (L[:, 0] >= a) & (L[:, 0] < b); w = b - a; S = (s[m] * k).sum() / w; st = 2 / w * np.sqrt(s[m] * k * g[m]).sum()
    print(a, b, 'mean strength cm2/g: mine %.1f, Rodgers-Walshaw %.1f | strong-line factor: mine %.2f, theirs %.2f | lines %d, >1e-23 %d' % (S, r1, st, np.sqrt(r1 * r2), m.sum(), (L[m, 1] > 1e-23).sum()))
f = resp_nu(NU); Lx = L[(L[:, 1] > 2e-27) & (L[:, 0] > 1328) & (L[:, 0] < 1637)]
for p, u in ((210., .01), (420., .02), (420., .05), (420., .08), (420., .2)):
    x = xsec(p, 250., Lx); t = np.exp(-x * u / 18.01528 * 6.02214e23); r = np.sqrt; gd = lambda a, b: np.exp(-a * u / np.sqrt(1 + a * u / (b * p / 1013.25)))
    print('p %.0f hPa, column %.2f g/cm2: channel transmission %.3f | 1350-1450: mine %.3f band model %.3f | 1450-1550: mine %.3f band model %.3f | 1550-1612: mine %.3f band model %.3f' % (p, u, (t * f).sum() / f.sum(), t[(NU < 1450)].mean(), gd(134.4, .23), t[(NU >= 1450) & (NU < 1550)].mean(), gd(632.9, .32), t[NU >= 1550].mean(), gd(331.2, .296)))
