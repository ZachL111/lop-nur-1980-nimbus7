"""Last numbers for the report: raw levels, displaced scans, ground height under patch 1, and the faint strip north-west of patch 1 in both channels."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import load, scene, hms
from geo import Geo
from dem import Dem
import orbit as O
d, o, G = load(), scene(), Geo(); out = {}; c, w = d['c115'].astype(float), d['c67'].astype(float); fill = d['fill'].astype(int)
b = np.where(np.arange(368)[None] < 2 * fill[:, None], np.nan, c)[:, :4]; a = c[:, 367]; b6 = np.where(np.arange(184)[None] < fill[:, None], np.nan, w)[:, :3]; p = lambda x: [float(v) for v in np.nanpercentile(x, (2.5, 50, 97.5))]
out['space'] = dict(before115=p(b), after115=p(a), before67=p(b6)); print('counts 2.5/50/97.5 %: space before Earth 11.5', p(b), ' last sample after Earth', p(a), ' 6.7 before Earth', p(b6))
disc = o['zen'][None] < 75; T = np.where(disc, o['T11'], np.nan); zen6 = o['zen'][np.minimum(2 * np.arange(184), 367)][None] < 72; W = np.where(zen6, o['T67'], np.nan); out['range'] = dict(t115=[float(np.nanmin(T)), float(np.nanmax(T))], t67=[float(np.nanmin(W)), float(np.nanmax(W))]); print('range inside the disc', out['range'])
sat = G.sat(np.arange(4860.))[1]; alt = np.linalg.norm(sat, axis=1) - 6378.137 * (1 - np.sin(np.radians(np.where(np.isfinite(o['lat'][:, 184]), o['lat'][:, 184], 0))) ** 2 / 298.257); out['altitude'] = [float(alt.min()), float(alt.max())]; print('altitude from the positions: %.0f to %.0f km' % (alt.min(), alt.max()))
bad = [413, 925, 1437, 1949, 2461, 2973, 3485, 3997, 4368]; r = []
for s in bad:
    la, lo = G.pos(np.full(82, s - 1.), G.A_file[s - 1, 8:336:4], mode='file'); e, n = O.enu_km(la, lo, d['glat'][s - 1, 2:84], d['glon'][s - 1, 2:84]); r.append(float(np.nanmedian(np.hypot(e, n))))
out['displaced'] = dict(scans=bad, km=r); print('displaced scans', dict(zip(bad, np.round(r))))
pos = json.load(open(os.path.join(HERE, 'positions.json')))['1']; D = Dem(8, 89, 94, 38, 42); out['ground1'] = {k: float(D(np.array([pos[k]['10'][0]]), np.array([pos[k]['10'][1]]))[0]) for k in ('coldest', 'centre')}; print('ground under patch 1 (10 km position):', out['ground1'])
# faint strip
z = np.load(os.path.join(HERE, 'tmp/expect_1.npz')); i0, k0 = int(z['i0']), int(z['k0']); W67 = o['T67'].astype(float); an = W67 - np.nanmedian(W67[3048 - 70:3048 + 71], 0)[None]; A67 = G.A67(); rows = []
for i in range(3054, 3062):
    r_ = z['dif'][i - i0]; ks = np.arange(23, 31); k = ks[np.argmin(r_[ks - k0])]; j = int(np.argmin(np.abs(A67[i] - G.A_true[i, k]))); side = [an[i, j - 6], an[i, j - 5], an[i, j + 5], an[i, j + 6]]; rows.append((i + 1, k + 1, float(r_[k - k0]), float(z['e'][i - i0, k - k0]), float(z['n'][i - i0, k - k0]), float(an[i, j] - np.mean(side)), float(o['T11'][i, k])))
rows = np.array(rows); out['strip'] = dict(rows=rows.tolist(), t115=[float(rows[:, 2].min()), float(rows[:, 2].max())], t67=[float(rows[:, 5].mean()), float(rows[:, 5].std() / np.sqrt(len(rows)))], end=[float(rows[-1, 3]), float(rows[-1, 4])]); print('strip: scan, sample, 11.5 below expectation, km east, km north, 6.7 um anomaly, T'); print(np.round(rows, 1)); print('6.7 um in the strip: %.2f +- %.2f K' % tuple(out['strip']['t67']))
# same residual pattern elsewhere: how common are 6-12 K negative strips in this scene?
g = np.isfinite(z['dif']) & (z['r'] > 60) & (z['r'] < 300) & (z['z'] < 1500); out['strip']['share_below_6K_nearby'] = float(np.mean(z['dif'][g] < -6)); print('share of low ground 60-300 km away that is more than 6 K below expectation: %.1f %%' % (100 * np.mean(z['dif'][g] < -6)))
json.dump(out, open(os.path.join(HERE, 'extras2.json'), 'w'), indent=1)
