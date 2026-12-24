import sys; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np, lines
from rt import gamma_n
C2 = 1.438776877; T = 260.; k = 6.02214e23 / 18.01528
RW = {(1200, 1350): (12.65, .089), (1350, 1450): (134.4, .230), (1450, 1550): (632.9, .320), (1550, 1650): (331.2, .296), (1650, 1750): (434.1, .452), (1750, 1850): (136.0, .359), (1850, 1950): (35.65, .165)}
for hw in (0, 1.):
    L = lines.make(hw=hw); s = L[:, 1] * (296 / T) ** 1.5 * np.exp(-C2 * L[:, 3] * (1 / T - 1 / 296.)); g0, n = gamma_n(L[:, 2]); g = g0 * (296 / T) ** n
    print('hw', hw, 'total %.2e' % L[:, 1].sum(), ' '.join('%d-%d: %.2f/%.2f=%.2f' % (a, b, 2 / (b - a) * np.sqrt(s[m] * k * g[m]).sum(), np.sqrt(r1 * r2), 2 / (b - a) * np.sqrt(s[m] * k * g[m]).sum() / np.sqrt(r1 * r2)) for (a, b), (r1, r2) in RW.items() for m in [(L[:, 0] >= a) & (L[:, 0] < b)]))
