"""Question 1, further independent checks:
(a) equator crossing time and longitude from the positions, against the header; (b) sea temperatures, against the season; (c) where the odd housekeeping values are;
(d) speed of the ground track and scan spacing against orbital mechanics."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, scene, hms
from geo import Geo
o = scene(); G = Geo(); out = {}
# (a) node from the file's own positions near nadir (block 47 of 92 starts at sample 185 = nadir), quadratic fit over +-40 scans
la, lo, t = o['lat'][:, 184], o['lon'][:, 184], np.asarray(o['t_ms'], float); i = np.where((la[:-1] < 0) & (la[1:] >= 0))[0][0]; s = slice(i - 40, i + 41); ok = np.isfinite(la[s]); tt = (t[s][ok] - t[i]) / 1000; p = np.polyfit(tt, la[s][ok], 2); rt = np.roots(p); rt = rt[np.argmin(np.abs(rt))].real; ln = np.polyval(np.polyfit(tt, lo[s][ok], 2), rt)
print('northward equator crossing from positions: %s at %.2f E ; header: %s at %.1f E' % (hms(t[i] + rt * 1000), ln, hms(o['ascnode_ms']), o['lon_asc'])); out['node'] = [hms(t[i] + rt * 1000), float(ln), hms(o['ascnode_ms']), float(o['lon_asc'])]
_, r, v = G.sat(np.arange(4860.)); R = np.linalg.norm(r, axis=1); print('scan spacing from positions: %.2f km' % (np.nanmedian(np.hypot(*np.array([(np.diff(la) * 111.2), (np.diff(np.unwrap(np.radians(lo)))) * 6371 * np.cos(np.radians(la[1:]))])))))
# (b) sea: warmest tenth of samples per 10 degree latitude belt, within 40 degrees of nadir
T, land, zen = o['T11'], o['land'], o['zen']
sea = (land < .5) & (zen[None] < 40) & np.isfinite(T); rows = []
for a in range(-80, 80, 10):
    m = sea & (o['lat'] >= a) & (o['lat'] < a + 10)
    if m.sum() < 500: continue
    for nm, side in (('day', slice(2430, 3700)), ('night', None)):
        mm = np.zeros_like(m); 
        if side: mm[side] = m[side]
        else: mm[:] = m; mm[2430:3700] = False
        if mm.sum() > 500: q = np.percentile(T[mm], [50, 90, 99]); rows.append([a, a + 10, nm, int(mm.sum()), *map(float, q)]); print('sea %4d to %4d %-5s n %6d  median %.1f  90%% %.1f  99%% %.1f K' % (a, a + 10, nm, mm.sum(), *q))
out['sea'] = rows
hk = np.asarray(o['hk'], int); names = ['housing1', 'housing2', 'housing3', 'motor', 'electronics', 'bolom1', 'bolom2', 'space67', 'space115', 'housing67', 'housing115']
med = np.median(hk, 0)
for j in range(hk.shape[1]):
    odd = np.where(np.abs(hk[:, j] - med[j]) > (12 if j < 7 else 6))[0]; good = np.abs(hk[:, j] - med[j]) <= (12 if j < 7 else 6); print('%-11s median %d range %d-%d ; odd in %d records%s' % (names[j] if j < len(names) else j, med[j], hk[good, j].min(), hk[good, j].max(), len(odd), '' if not len(odd) else ': records ' + ','.join(str(x + 2) for x in odd[:14]) + ' values ' + ','.join(str(x) for x in np.unique(hk[odd, j]))))
json.dump(out, open(os.path.join(HERE, 'nodecheck.json'), 'w'), indent=1)
