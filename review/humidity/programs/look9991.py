import sys; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np, datetime as dt
from obsmap import *
for n in (9991, 9992):
    o = orbit(n); la, lo = ll(positions(o, 4)); ins = (la > 28.5) & (la < 53.5) & (lo > 66.5) & (lo < 123.5); s = np.where(ins.sum(1) > 20)[0]; print(n, o['t0'], 'scans', len(o['sec']), 'in box', len(s), (o['t0'] + dt.timedelta(seconds=float(o['sec'][s[0]]))).time(), (o['t0'] + dt.timedelta(seconds=float(o['sec'][s[-1]]))).time(), 'runs', len(np.split(s, np.where(np.diff(s) > 200)[0] + 1)))
    P = prepare(n); print('  used scans', P['T67'].shape, P['hour'], 'start', (P['t0'] + dt.timedelta(seconds=float(P['sec'][0]))).time(), 'end', (P['t0'] + dt.timedelta(seconds=float(P['sec'][-1]))).time()); i = P['inside']; print('  inside', i.mean(), 'T67 finite', np.isfinite(P['T67'][i]).mean(), 'D percentiles', np.nanpercentile(P['D'], (1, 10, 25, 50, 75, 90, 99)).round(1), 'dmin ok', (P['dmin'][i] >= -5).mean(), 'zen<75', (P['zen'][i] < 75).mean())
    q = unit(40.214, 91.693); d = np.linalg.norm(unit(P['lat'], P['lon']) - q, axis=-1) * 6371; a, b = np.unravel_index(np.nanargmin(d), d.shape); print('  nearest 6.7 sample to the point', d[a, b].round(1), 'km, zen', P['zen'][a, b].round(1), 'j', b, 'time', (P['t0'] + dt.timedelta(seconds=float(P['sec'][a]))).time(), 'T67', P['T67'][a, b], 'T11', P['T11c'][a, b], 'zt', P['zt'][a, b])
