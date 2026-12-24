import sys, csv, json, datetime as dt
sys.path.insert(0, 'indep2/work')
import numpy as np
from era import *
rows = list(csv.DictReader(open('indep2/input/places.csv')))
TOP = 9.5; DRIFT = 7425.

def true_place(lat, lon, view, az, top=TOP): return move(lat, lon, az, top * np.tan(np.radians(view)))

def drift(lat, lon, t, sec=DRIFT, km=TOP, n=33):
    """air that starts at lat, lon at t - sec; horizontal wind at km, linear in time between the two whole hours around the middle of the drift
    (taken at the middle of the drift), heights of the levels from the hour nearest to t (the only hour with z). Midpoint rule, n steps."""
    mid = t - dt.timedelta(seconds=sec / 2); h0 = mid.replace(minute=0, second=0, microsecond=0); h1 = h0 + dt.timedelta(hours=1)
    f = (mid - h0).total_seconds() / 3600.; z = height(nearest_hour(t))
    def w(la, lo):
        zc = column(z, la, lo)
        return [(1 - f) * at_height(column(load(c, h0), la, lo), zc, km) + f * at_height(column(load(c, h1), la, lo), zc, km) for c in 'uv']
    d = sec / n
    for _ in range(n):
        u, v = w(lat, lon); a, b = step(lat, lon, u, v, d / 2); u, v = w(a, b); lat, lon = step(lat, lon, u, v, d)
    return lat, lon

def path(lat, lon, t0, km=TOP, hours=(4, 5, 6, 7), dt_s=60., vertical=True):
    """three-dimensional path of the air that is at km at lat, lon at t0: linear in time between whole hours, bilinear, linear in log p.  Returns {hour: (lat, lon, p, height)}"""
    lp = np.log(LEV)
    def hr(t): h0 = t.replace(minute=0, second=0, microsecond=0); return h0, h0 + dt.timedelta(hours=1), (t - h0).total_seconds() / 3600.
    def col(v, la, lo, t):
        a, b, f = hr(t)
        c = column(load(v, a), la, lo) * (1 - f) if f < 1 else 0
        return c + (column(load(v, b), la, lo) * f if f > 0 else 0)
    def rate(la, lo, p, t):
        x = np.log(p); u, v, w = [np.interp(x, lp, col(c, la, lo, t)) for c in 'uvw']; return u, v, (w if vertical else 0.)
    zc = col('z', lat, lon, t0) / G; p0 = float(np.exp(np.interp(km * 1000, zc[::-1], lp[::-1]))); out = {}
    for sgn in (-1, 1):
        la, lo, p, t = lat, lon, p0, t0
        tg = [t0.replace(hour=h, minute=0, second=0, microsecond=0) for h in hours]; tg = sorted([x for x in tg if (x - t0).total_seconds() * sgn > 0], reverse=sgn < 0)
        for g in tg:
            left = abs((g - t).total_seconds()); n = max(1, int(np.ceil(left / dt_s))); d = left / n * sgn
            for _ in range(n):
                u, v, w = rate(la, lo, p, t); a, b = step(la, lo, u, v, d / 2); tm = t + dt.timedelta(seconds=d / 2)
                u, v, w = rate(a, b, p + w * d / 200., tm); la, lo = step(la, lo, u, v, d); p += w * d / 100.; t += dt.timedelta(seconds=d)
            t = g; zz = col('z', la, lo, g) / G
            out[g.hour] = (float(la), float(lo), float(p), float(np.interp(np.log(p), lp, zz)) / 1000.)
    return p0, out

T0 = dt.datetime(1980, 10, 16, 6, 34, 15); POI = dict(lat=40.214, lon=91.693, view=70.46, az=270.8)

def ratio(mc, mk, lim):
    """clear share / cloud share for dry (below lim) and humid, each (k+.5)/(n+1)"""
    out = {}
    for name, f in (('dry', lambda x: x < lim), ('humid', lambda x: x >= lim)):
        kc, kk = int(f(mc).sum()), int(f(mk).sum()); a = (kc + .5) / (len(mc) + 1); b = (kk + .5) / (len(mk) + 1)
        out[name] = dict(clear_k=kc, clear_n=len(mc), cloud_k=kk, cloud_n=len(mk), clear_share=a, cloud_share=b, ratio=a / b)
    return out

if __name__ == "__main__":
    pts = []
    for r in rows:
        t = dt.datetime.fromisoformat(r['time_utc']); la, lo = float(r['lat']), float(r['lon'])
        if r['kind'] == 'cloud': a, b = true_place(la, lo, float(r['view_angle']), float(r['azimuth_to_satellite']))
        else: a, b = drift(la, lo, t)
        pts.append((r['kind'], int(r['orbit']), r['time_utc'], la, lo, r['view_angle'], float(a), float(b)))
    json.dump(pts, open('indep2/work/places_true.json', 'w'))
    kind = np.array([p[0] for p in pts]); res = {}
    for bounds in (False, True):
        m = np.array([M(p[6], p[7], nearest_hour(dt.datetime.fromisoformat(p[2])), bounds=bounds) for p in pts])
        mk, mc = m[kind == 'cloud'], m[kind == 'clear']; lim = float(np.percentile(mk, 20)); la, lo = true_place(POI['lat'], POI['lon'], POI['view'], POI['az'])
        here = M(la, lo, nearest_hour(T0), bounds=bounds); p0, tr = path(la, lo, T0); al = {h: M(tr[h][0], tr[h][1], T0.replace(hour=h, minute=0, second=0), bounds=bounds) for h in tr}
        res['with_layer_edges' if bounds else 'levels_only'] = dict(limit=lim, nan_cloud=int(np.isnan(mk).sum()), nan_clear=int(np.isnan(mc).sum()), M_cloud_percentiles={str(q): float(np.percentile(mk, q)) for q in (5, 10, 20, 25, 50, 75, 90)},
            M_clear_percentiles={str(q): float(np.percentile(mc, q)) for q in (5, 10, 20, 25, 50, 75, 90)}, ratios=ratio(mc, mk, lim), point_true_place=(float(la), float(lo)), start_pressure_hPa=p0, M_there=here, hour_there=nearest_hour(T0).hour,
            path={h: dict(zip(('lat', 'lon', 'p_hPa', 'height_km'), tr[h])) for h in sorted(tr)}, M_path={h: al[h] for h in sorted(al)}, any_at_or_above=bool(max([here] + list(al.values())) >= lim), highest=max([here] + list(al.values())))
        np.save('indep2/work/M_%s.npy' % ('edges' if bounds else 'levels'), m)
    json.dump(res, open('indep2/work/part1.json', 'w'), indent=1); print(json.dumps(res, indent=1))
