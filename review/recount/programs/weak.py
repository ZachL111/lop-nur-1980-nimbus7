import sys, pickle, csv, collections, json; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, run as RN
res, rows, prow, X = pickle.load(open(tape.WORK + 'cache/main.pkl', 'rb')); s, A = RN.stack('terrain', 'near'); n = {}; AR = {(a['orbit'], a['site']): a['area'] for a in A if a['trial'] and a.get('area') is not None}
F = np.zeros((G.NY, G.NX)); N = F.copy()
for o in s:
    if o in (9923,): continue
    T, D = s[o]['T'], s[o]['D']; cl = T >= X['U'][s[o]['year']] + X['shift'][o] - 12; ok = np.isfinite(T) & np.isfinite(D) & cl; N += ok; F += ok & (D >= 10)
sh = F / np.maximum(N, 1); print('share of clear ground (scene rule) that is nevertheless 10 K or more below its surroundings: core %.3f' % (F[G.CORE].sum() / N[G.CORE].sum()))
site = {r['site']: G.fwd(float(r['lat']), float(r['lon'])) for r in csv.DictReader(open(tape.INP + 'sites.csv'))}; o_ = {}
for k, (x, y) in site.items(): m = np.hypot(G.XC - x, G.YC - y) <= 200; o_[k] = round(float(F[m].sum() / N[m].sum()), 3)
print('within 200 km of the site:', o_)
bys = collections.OrderedDict((k, [0, 0, 0]) for k in site)
for r in rows:
    if r['count']: bys[r['site']][0] += 1; bys[r['site']][1] += r['strict'] is not None; bys[r['site']][2] += r['loose'] is not None
print('site: trials, strict hits, loose hits', dict(bys)); t = [r for r in rows if r['count']]; print('counted trials come from passes', len(set(r['orbit'] for r in t)), 'days', len(set(r['day'] for r in t)), 'hits from passes', len(set(r['orbit'] for r in t if r['strict'] is not None)), 'median area', np.median([r['cells'] for r in t]) * 100, 'range', min(r['cells'] for r in t) * 100, max(r['cells'] for r in t) * 100)
b = np.array([r['zen'] for r in t]); h = np.array([r['strict'] is not None for r in t]); print('rate by angle at the site 0-30, 30-50, 50-72:', [(int(((b >= a) & (b < c)).sum()), int(h[(b >= a) & (b < c)].sum())) for a, c in ((0, 30), (30, 50), (50, 73))])
json.dump(dict(clear_but_10K_below_core=float(F[G.CORE].sum() / N[G.CORE].sum()), near_sites=o_, by_site={k: v for k, v in bys.items()}), open(tape.WORK + 'cache/weak.json', 'w'), indent=1)
