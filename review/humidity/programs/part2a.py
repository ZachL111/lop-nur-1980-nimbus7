import sys, json, datetime as dt
W = 'indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import *
from part1 import path, true_place, ratio, POI, T0
pts = json.load(open(W + 'places_true.json')); kind = np.array([p[0] for p in pts]); tm = [dt.datetime.fromisoformat(p[2]) for p in pts]
K, C = kind == 'cloud', kind == 'clear'
def allM(shift=0, **kw):
    out = np.full(len(pts), np.nan)
    for i, p in enumerate(pts):
        h = nearest_hour(tm[i]) + dt.timedelta(hours=shift)
        if have('q', h) and have('t', h) and have('z', h): out[i] = M(p[6], p[7], h, **kw)
    return out
def five(top=9.5, shift=0, **kw):
    la, lo = true_place(POI['lat'], POI['lon'], POI['view'], POI['az'], top); p0, tr = path(la, lo, T0, km=top)
    def m(a, b, h): h = h + dt.timedelta(hours=shift); return M(a, b, h, **kw) if have('q', h) else np.nan
    v = {'there': m(la, lo, nearest_hour(T0))}
    for h in (4, 5, 6, 7): v['%02d' % h] = m(tr[h][0], tr[h][1], T0.replace(hour=h, minute=0, second=0))
    return v, {h: tr[h] for h in tr}
rows = []
def add(name, m, v, pct=20, lim=None):
    mk, mc = m[K], m[C]; lim = float(np.percentile(mk, pct)) if lim is None else lim; r = ratio(mc, mk, lim); hi = float(np.nanmax(list(v.values()))); cl = 'dry' if hi < lim else 'not dry'
    d = dict(name=name, limit=lim, highest=hi, five=v, cls=cl, dry_ratio=r['dry']['ratio'], humid_ratio=r['humid']['ratio'], ratio=r['dry' if cl == 'dry' else 'humid']['ratio'], class_by_place_alone='dry' if v['there'] < lim else 'not dry'); rows.append(d)
    print('%-28s limit %6.1f  highest %6.1f  %-8s ratio %.2f  (dry %.2f humid %.2f)  five %s' % (name, lim, hi, cl, d['ratio'], d['dry_ratio'], d['humid_ratio'], ' '.join('%.1f' % x for x in v.values())), flush=True)
b = allM(); v0, tr0 = five(); add('base', b, v0)
for q in (10, 15, 25, 30): add('percentile %d' % q, b, v0, pct=q)
for r in (50., 100., 150.): add('radius %d km' % r, allM(radius=r), five(radius=r)[0])
for lo, hi in ((7., 12.), (9., 12.)): add('layer %g-%g km' % (lo, hi), allM(lo_km=lo, hi_km=hi), five(lo_km=lo, hi_km=hi)[0])
for t in (8., 10.5, 12.): add('top %g km (point only)' % t, b, five(top=t)[0])
lim0 = rows[0]['limit']
for s in (-1, 1):
    m = allM(shift=s); n = np.isfinite(m); same = np.isfinite(m) & np.isfinite(b)
    v = five(shift=s)[0]; hi = float(np.nanmax(list(v.values())))
    rows.append(dict(name='hour %+d (point only)' % s, limit=lim0, highest=hi, five=v, cls='dry' if hi < lim0 else 'not dry', dry_ratio=rows[0]['dry_ratio'], humid_ratio=rows[0]['humid_ratio'], ratio=rows[0]['dry_ratio' if hi < lim0 else 'humid_ratio'], clouds_with_that_hour=int((n & K).sum()), clear_with_that_hour=int((n & C).sum()), median_change_clouds=float(np.nanmedian((m - b)[K])), spread_change_clouds=float(np.nanstd((m - b)[K])), changed_side_clouds=int((((m < lim0) != (b < lim0)) & n & K).sum())))
    print(rows[-1])
add('median instead of highest', allM(stat='median'), five(stat='median')[0])
json.dump(dict(rows=rows, path=tr0), open(W + 'part2a.json', 'w'), indent=1)
# 2c
mk = b[K]; orb = np.array([p[1] for p in pts])[K]; th, hi = v0['there'], max(v0.values()); rng = np.random.default_rng(0); u = np.unique(orb); idx = {o: np.where(orb == o)[0] for o in u}; bs = []
for _ in range(4000):
    s = np.concatenate([idx[o] for o in rng.choice(u, len(u))]); bs.append([(mk[s] <= th).mean(), (mk[s] <= hi).mean()])
bs = np.percentile(bs, [2.5, 97.5], axis=0); c = dict(M_there=th, highest=hi, n=len(mk), k_there=int((mk <= th).sum()), k_highest=int((mk <= hi).sum()), share_there=float((mk <= th).mean()), share_highest=float((mk <= hi).mean()), ci_there=bs[:, 0].tolist(), ci_highest=bs[:, 1].tolist(), passes_there=int(len(np.unique(orb[mk <= th]))), clear_share_there=float((b[C] <= th).mean()), clear_share_highest=float((b[C] <= hi).mean()))
json.dump(c, open(W + 'part2c.json', 'w'), indent=1); print(c)
