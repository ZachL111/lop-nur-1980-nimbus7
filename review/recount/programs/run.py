"""Stage 5: usual clear temperature, patches, trials, count for one set of choices.  run(cfg) -> results, trial rows, patch rows, details"""
import sys, os, json, pickle, datetime as dt; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, patches as P
from scipy.stats import beta
OUT = {9991, 9992}; DAMAGED = {9923}
BASE = dict(tag='terrain', field='near', upct=85.0, conn=8, centre='mean', nodata='notclear', area='area', wind='any', aside='loose', damaged=False)
_S = {}


def stack(tag, field):
    if (tag, field) in _S: return _S[tag, field]
    _S.clear(); s = {}
    for o in P.orbits(tag):
        z = np.load(tape.WORK + 'cache/%s/g_%05d.npz' % (tag, o)); d = np.load(tape.WORK + 'cache/%s/d_%s_%05d.npz' % (tag, field, o)); s[o] = dict(T=z[field], row=z['row'], zen=z['zen'], t=z['t'], node=float(z['node_ms']), year=int(z['year']), doy=int(z['doy']), D=d['D'], S=d['S'])
    A = [r for p in range(5) for r in pickle.load(open(tape.WORK + 'cache/%s/areas_%d.pkl' % (tag, p), 'rb'))]; _S[tag, field] = (s, A); return s, A


def upper(k, n): return float(beta.ppf(.95, k / 2 + 1, n / 2 - k / 2)) if n > 0 and k < n else 1.0


def stat(rows, key, need='count', B=10000):
    r = [q for q in rows if q[need]]; n = len(r); h = [q[key] for q in r]; k = sum(x is not None for x in h); dep = [x for x in h if x is not None]; days = sorted(set(q['day'] for q in r)); ix = {d: i for i, d in enumerate(days)}; N = np.zeros(len(days)); K = N.copy()
    for q in r: N[ix[q['day']]] += 1; K[ix[q['day']]] += q[key] is not None
    if n == 0: return dict(trials=0, hits=0)
    rng = np.random.default_rng(1); p = rng.integers(0, len(days), (B, len(days))); rate = K[p].sum(1) / np.maximum(N[p].sum(1), 1); b95 = float(np.percentile(rate, 95)); bi = upper(k, n)
    return dict(trials=n, hits=k, rate=k / n, upper95=max(b95, bi), upper_days=b95, upper_binomial_half=bi, deepest=max(dep) if dep else None, hits60=sum(x >= 60 for x in dep), days=len(days), hit_days=int((K > 0).sum()))


def run(cfg=None, detail=False):
    c = dict(BASE); c.update(cfg or {}); s, A = stack(c['tag'], c['field']); s = s if c['damaged'] else {o: s[o] for o in s if o not in DAMAGED}; U = {}; shift = {}; clr = {}
    for y in (1979, 1980, 1981): st = {o: s[o] for o in s if s[o]['year'] == y}; U[y], sh, cl = P.usual(st, {o: st[o]['D'] for o in st}, c['upct']); shift.update(sh); clr.update(cl)
    pat = {}; prow = []
    for o in s:
        q = s[o]; Up = U[q['year']] + shift[o]; pp = P.find(q['T'], q['D'], Up, q['row'], q['zen'], conn=c['conn'], nodata=c['nodata'], centre=c['centre']); pp = [x for x in pp if x['good'] and x['share'] >= .80 - 1e-9]
        for x in pp: x['strict'] = x['share'] >= .95 - 1e-9; x['core'] = bool(G.CORE[x['ry'], x['rx']])
        pp = [x for x in pp if x['core']]; pat[o] = pp
        for x in pp:
            la, lo = G.inv(G.X0 + 10 * (x['cx'] + .5), G.Y0 + 10 * (x['cy'] + .5)); t = q['t'][x['ry'], x['rx']]; t = t if np.isfinite(t) else q['t'][x['jy'], x['jx']]; tim = dt.datetime(q['year'], 1, 1) + dt.timedelta(days=q['doy'] - 1, seconds=q['node'] / 1000 + float(t)); x['lat'], x['lon'], x['time'], x['orbit'] = float(la), float(lo), tim, o; prow.append(x)
    rows = []
    for a in A:
        if not a['trial'] or a['orbit'] not in s: continue
        o = a['orbit']; q = s[o]; r = dict(orbit=o, site=a['site'], time=a['time'], day=a['day'], year=a['time'].year, zen=a['zen'], wind='ok' if all(v == 'ok' for v in a.get('wind', {}).values()) else 'filled', left_out=o in OUT); ar = a.get(c['area'])
        if ar is None: r.update(cells=0, observed=0., clear=0., strict=None, loose=None, count=False, any=False, n_strict=0, n_loose=0, why='no wind'); rows.append(r); continue
        i, j = ar[:, 0], ar[:, 1]; ins = (i >= 0) & (i < G.NY) & (j >= 0) & (j < G.NX); n = len(ar); i, j = i[ins], j[ins]; Up = U[q['year']] + shift[o]; ob = np.isfinite(q['T'][i, j]) & np.isfinite(q['D'][i, j]) & np.isfinite(Up[i, j]); iso = np.zeros((G.NY, G.NX), bool)
        for x in pat[o]:
            if x['strict'] or c['aside'] == 'loose': iso[x['cells'][:, 0], x['cells'][:, 1]] = True
        rest = ob & ~iso[i, j]; cl = (q['T'][i, j] >= Up[i, j] - 12)[rest].mean() if rest.any() else 1.0; inside = set(zip(i.tolist(), j.tolist())); hs = [x for x in pat[o] if (x['ry'], x['rx']) in inside]; st = [x['depth'] for x in hs if x['strict']]; lo_ = [x['depth'] for x in hs]
        r.update(cells=n, observed=float(ob.sum() / n), clear=float(cl), strict=max(st) if st else None, loose=max(lo_) if lo_ else None, n_strict=len(st), n_loose=len(lo_)); use = not r['left_out'] and (c['wind'] == 'any' or r['wind'] == 'ok'); r['any'] = use and r['observed'] >= .90 - 1e-9; r['count'] = r['any'] and r['clear'] >= .80 - 1e-9; r['why'] = '' if r['count'] else ('left out by rule' if r['left_out'] else 'observed below 90 %' if r['observed'] < .90 - 1e-9 else 'clear below 80 %' if use else 'wind files missing'); rows.append(r)
    res = dict(config=c, main=stat(rows, 'strict'), loose=stat(rows, 'loose'), anysky=stat(rows, 'strict', 'any'), anysky_loose=stat(rows, 'loose', 'any'), years={str(y): dict(main=stat([r for r in rows if r['year'] == y], 'strict'), loose=stat([r for r in rows if r['year'] == y], 'loose'), anysky=stat([r for r in rows if r['year'] == y], 'strict', 'any')) for y in (1979, 1980, 1981)}, seen=sum(not r['left_out'] for r in rows), patches=dict(strict=sum(x['strict'] for x in prow), loose=len(prow)))
    return (res, rows, prow, dict(U=U, shift=shift, clear=clr, s=s)) if detail else res
