"""Stage 4a: trials (pass x site) and their predicted areas.  usage: areas.py part nparts tag"""
import sys, os, time, pickle, csv, datetime as dt; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, patches as P, area as AR
part, n, tag = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]; sites = list(csv.DictReader(open(tape.INP + 'sites.csv'))); H = np.arange(5.05, 18, .1); D = np.array([1., 3, 5, 7, 9]) * 60; out = []
for o in P.orbits(tag)[part::n]:
    z = np.load(tape.WORK + 'cache/%s/g_%05d.npz' % (tag, o)); zen, t, near, ex, ey = z['zen'], z['t'], z['near'], z['ex'], z['ey']; day = dt.datetime(int(z['year']), 1, 1) + dt.timedelta(days=int(z['doy']) - 1); t0 = time.time(); m = 0
    for s in sites:
        la, lo = float(s['lat']), float(s['lon']); x, y = G.fwd(la, lo); i, j = int((y - G.Y0) // G.CELL), int((x - G.X0) // G.CELL); r = dict(orbit=o, site=s['site'], zen=float(zen[i, j]), seen=bool(np.isfinite(near[i, j])))
        if not (np.isfinite(zen[i, j]) and zen[i, j] <= 72 and r['seen']): r['trial'] = False; out.append(r); continue
        tim = day + dt.timedelta(seconds=float(z['node_ms']) / 1000 + float(t[i, j])); r.update(trial=True, time=tim, day=tim.strftime('%Y-%m-%d')); end, st = AR.drift(la, lo, tim, H, D); r['wind'] = st
        if end is None: r['area'] = None; out.append(r); continue
        r['area'], r['mean_end'] = AR.region(end, ex, ey, zen); r['area_plain'] = AR.region(end, ex, ey, zen, ground=False)[0]; r['end'] = [np.round(q[::65], 3) for q in end]; out.append(r); m += 1
    print(o, m, 'trials %.1fs' % (time.time() - t0), flush=True)
pickle.dump(out, open(tape.WORK + 'cache/%s/areas_%d.pkl' % (tag, part), 'wb'))
