"""Numbers behind single sentences of the report: when the ground under each hit looked normal, nearest other cold group, sample spacing, clouds 9 and 10, years"""
import sys, json, pickle, datetime as dt; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, run as RN, area as AR
from scipy.ndimage import label
res, rows, prow, X = pickle.load(open(tape.WORK + 'cache/main.pkl', 'rb')); s, A = RN.stack('terrain', 'near'); AS = {(a['orbit'], a['site']): set(map(tuple, a['area'].tolist())) for a in A if a['trial'] and a.get('area') is not None}; out = {}
def when(o, c): q = s[o]; t = np.nanmedian(q['t'][c[:, 0], c[:, 1]]); return dt.datetime(q['year'], 1, 1) + dt.timedelta(days=q['doy'] - 1, seconds=q['node'] / 1000 + float(t))
def gc(a, b, c, d): p = np.pi / 180; return 6371.0072 * 2 * np.arcsin(np.sqrt(np.sin((c - a) * p / 2) ** 2 + np.cos(a * p) * np.cos(c * p) * np.sin((d - b) * p / 2) ** 2))
H = sorted([(r, p) for r in rows if r['any'] and r['strict'] is not None for p in prow if p['orbit'] == r['orbit'] and p['strict'] and (p['ry'], p['rx']) in AS[r['orbit'], r['site']]], key=lambda q: q[0]['time']); hit = {}
for n, (r, p) in enumerate(H, 1):
    c = p['cells']; o = p['orbit']; u = X['U'][s[o]['year']]; best = None
    for q in s:
        if q == o or q == 9923 or s[q]['year'] != s[o]['year']: continue
        T = s[q]['T'][c[:, 0], c[:, 1]]
        if np.isfinite(T).sum() < len(T) / 2: continue
        m = float(np.nanmedian(T - u[c[:, 0], c[:, 1]] - X['shift'][q])); d = (when(q, c) - p['time']).total_seconds() / 3600
        if m >= -10 and (best is None or abs(d) < abs(best[0])): best = (round(d, 1), q, round(m, 1))
    own = float(np.nanmedian(s[o]['T'][c[:, 0], c[:, 1]] - u[c[:, 0], c[:, 1]] - X['shift'][o])); dist = np.min([gc(G.CLAT[i, j], G.CLON[i, j], G.CLAT, G.CLON) for i, j in c], 0); L, m = label(s[o]['D'] >= 15, np.ones((3, 3))); sz = np.bincount(L.ravel()); me = L[c[0, 0], c[0, 1]]; near = sorted((round(float(dist[L == z].min())), int(sz[z] * 100)) for z in np.unique(L[(dist < 200) & (L > 0)]) if z != me and sz[z] >= 5)[:3]
    hit[n] = dict(own_median_below_usual_K=round(-own, 1), same_ground_normal=dict(hours_away=best[0], orbit=best[1], median_minus_usual_K=best[2]), nearest_cold_groups_km_and_km2=near); print(n, o, r['site'], hit[n], 'coldest measured %.1f' % p['coldest'])
out['hits'] = hit
import geom
h = 955.; e = np.arcsin(np.sin(np.radians(70)) * 6371 / (6371 + h)); rng = 6371 * np.sin(np.radians(70) - e) / np.sin(e); out['sample_spacing_km'] = dict(at_70_deg=round(float(rng * np.radians(geom.DTH) / np.cos(np.radians(70))), 1), below=round(h * np.radians(geom.DTH), 1)); print(out['sample_spacing_km'])
# clouds 9 and 10: places after taking out the shift by height, and the wind there
a, b = H[8][1], H[9][1]; t = dt.datetime(1979, 10, 28, 5); tab = []
for hh in (5, 6, 7, 8, 9, 10, 11, 12):
    pos = []
    for p in (a, b): q = s[p['orbit']]; y, x = p['ry'], p['rx']; z = np.load(tape.WORK + 'cache/terrain/g_%05d.npz' % p['orbit']); k = (hh - G.H[y, x]) * np.tan(np.radians(p['zen'])); pos.append((G.X0 + 10 * (p['cx'] + .5) - k * z['ex'][y, x], G.Y0 + 10 * (p['cy'] + .5) - k * z['ey'][y, x]))
    sec = (b['time'] - a['time']).total_seconds(); mv = [(pos[1][i] - pos[0][i]) * 1000 / sec for i in (0, 1)]; w = []
    for hour in (t, t + dt.timedelta(hours=1)): F = {v: AR.field(v, hour)[0] for v in 'uvz'}; la, lo = np.array([a['lat']]), np.array([(a['lon'] + b['lon']) / 2]); w.append([float(q[0]) for q in AR.atheight(AR.prof(F['z'], la, lo) / 9.80665, [AR.prof(F['u'], la, lo), AR.prof(F['v'], la, lo)], np.array([hh * 1000.]))])
    w = np.mean(w, 0); tab.append(dict(height_km=hh, cloud_moved_ms=[round(mv[0], 1), round(mv[1], 1)], wind_ms=[round(float(w[0]), 1), round(float(w[1]), 1)])); print(tab[-1])
out['clouds_9_and_10'] = tab
N = np.array([res['years'][y]['main']['trials'] for y in ('1979', '1980', '1981')]); K = np.array([res['years'][y]['main']['hits'] for y in ('1979', '1980', '1981')]); E = N / N.sum() * K.sum(); c0 = ((K - E) ** 2 / E).sum(); S = np.random.default_rng(3).multinomial(K.sum(), N / N.sum(), 200000); out['years_differ_by_chance'] = round(float((((S - E) ** 2 / E).sum(1) >= c0 - 1e-9).mean()), 3); print('chance of years as different as this with one common rate:', out['years_differ_by_chance'])
json.dump(out, open(tape.WORK + 'cache/extra.json', 'w'), indent=1)
