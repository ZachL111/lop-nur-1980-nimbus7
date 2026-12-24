import sys; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import dist
z = np.load(W + 'cells_09992.npz'); c = {k: z[k] for k in z.files}; d = c['T67'] - c['sim'][:, 0]; r = dist(40.214, 91.693, c['lat'], c['lon'])
print('all cells of 9992 by view angle:'); 
for a, b in ((0, 20), (20, 35), (35, 50), (50, 60), (60, 65), (65, 70), (70, 74), (74, 75)):
    m = (c['zen'] >= a) & (c['zen'] < b); print('  %2d-%2d n %4d  obs %.1f calc %.1f  d median %+.2f  sd %.2f' % (a, b, m.sum(), np.median(c['T67'][m]), np.median(c['sim'][m, 0]), np.median(d[m]), d[m].std()))
for lab, m in (('100-300 km, 65-74', (r >= 100) & (r <= 300) & (c['zen'] >= 65) & (c['zen'] <= 74)), ('0-100', (r < 100) & (c['zen'] >= 65)), ('300-600, 65-74', (r > 300) & (r < 600) & (c['zen'] >= 65) & (c['zen'] <= 74)), ('600+, 65-74', (r > 600) & (c['zen'] >= 65) & (c['zen'] <= 74))):
    J = (c['sim'][m, 1:] - c['sim'][m, :1]) / np.log(1.2); print(lab, 'n', m.sum(), 'lat', c['lat'][m].min().round(1), c['lat'][m].max().round(1), 'lon', c['lon'][m].min().round(1), c['lon'][m].max().round(1), 'obs %.2f calc %.2f d mean %+.2f median %+.2f sd %.2f' % (c['T67'][m].mean(), c['sim'][m, 0].mean(), d[m].mean(), np.median(d[m]), d[m].std()), 'J all %.1f, 7-11 %.1f' % tuple(J.mean(0)), 'RHi 7-11 mean %.0f max8-11 %.0f, 4-7 %.0f' % tuple(c['rh'][m].mean(0)), 'n scans', c['n'][m].sum())
m = (r <= 300) & (c['zen'] >= 64) & (c['zen'] <= 75); i = np.argsort(c['lat'][m]);
print('  lat   lon   zen   T67   calc    d   dist T11  dmean dmin zt RH')
for k in np.where(m)[0][i][::3]: print('%6.2f %6.2f %5.1f %6.1f %6.1f %+5.1f %4.0f %5.1f %5.1f %5.1f %5.0f %4.0f' % (c['lat'][k], c['lon'][k], c['zen'][k], c['T67'][k], c['sim'][k, 0], d[k], r[k], c['T11'][k], c['dmean'][k], c['dmin'][k], c['zt'][k], c['rh'][k, 0]))
