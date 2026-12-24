"""Size and orientation of the three highest ranked patches on the ground, from the second moments of the missing 11.5 um radiance, with the blur of the 7 mrad field of view taken out.
The patch is treated as flat at the given height; for a view of 70 degrees part of the east-west size can instead be vertical extent (10 km of height looks like 28 km of width)."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cloudtop as CT, orbit as O
from footprint import dist
o, G, A = CT.o, CT.G, CT.A; PRI = json.load(open(os.path.join(HERE, 'pointing_prior.json'))); D = json.load(open(os.path.join(HERE, 'detect_v2.json'))); cands = [c for c in D['candidates'] if not c['fail']]; cands.sort(key=lambda c: -c['contrast']); out = {}
for n, h in ((1, 10.), (2, 10.), (3, 6.)):
    c = cands[n - 1]; P = PRI[str(n)]; rpy = {x: P[x][0] for x in ('roll', 'pitch', 'yaw')}; full, c11, t11, s = CT.deficit([tuple(x) for x in c['members']], CT.PAT[n]['scans'], CT.PAT[n]['samples'], thr=5.); I, K = np.where(full > 0); w = full[I, K]; a = A[I, K]; copy = (K - o['q'][I] - 1) % 34 == 0; w = np.where(copy, 0, w)
    la, lo = G.pos(I.astype(float), a, h=h, mode='file', **rpy); la0, lo0 = np.average(la, weights=w), np.average(lo, weights=w); e, nn = O.enu_km(la, lo, la0, lo0); C = np.cov(np.stack([e, nn]), aweights=w, bias=True)
    # blur: circle of 7 mrad at slant range d, stretched by 1/cos(zenith) along the scan line on the ground; plus one sample step along the scan and one scan step along the track (uniform)
    i0, a0 = np.average(I, weights=w), np.average(a, weights=w); d = float(dist(a0)); z = np.radians(float(o['zen'][int(round(np.average(K, weights=w)))])); u = np.array(O.enu_km(*G.pos(i0, a0 + .5, h=h, mode='file', **rpy), *G.pos(i0, a0 - .5, h=h, mode='file', **rpy)), float); v = np.array(O.enu_km(*G.pos(i0 + .5, a0, h=h, mode='file', **rpy), *G.pos(i0 - .5, a0, h=h, mode='file', **rpy)), float)
    uh, vh = u / np.linalg.norm(u), v / np.linalg.norm(v); f = .007 * d; B = np.outer(uh, uh) * ((f / np.cos(z)) ** 2 / 16 + np.dot(u, u) / 12) + np.outer(vh, vh) * (f ** 2 / 16 + np.dot(v, v) / 12); ev, V = np.linalg.eigh(C - B); raw, _ = np.linalg.eigh(C); ax = 4 * np.sqrt(np.maximum(ev, 0)); bearing = float(np.degrees(np.arctan2(V[0, 1], V[1, 1])) % 180)
    # bootstrap over samples for the error
    rng = np.random.default_rng(0); bs = []
    for _ in range(400):
        p = rng.integers(0, len(w), len(w)); Cb = np.cov(np.stack([e[p], nn[p]]), aweights=w[p] + 1e-9, bias=True); eb, Vb = np.linalg.eigh(Cb - B); bs.append([*(4 * np.sqrt(np.maximum(eb, 0))), np.degrees(np.arctan2(Vb[0, 1], Vb[1, 1])) % 180])
    bs = np.array(bs); q = dict(height=h, long_km=float(ax[1]), long_err=float(bs[:, 1].std()), short_km=float(ax[0]), short_err=float(bs[:, 0].std()), bearing=bearing, raw_long=float(4 * np.sqrt(raw[1])), raw_short=float(4 * np.sqrt(raw[0])), footprint_along=float(f / np.cos(z)), footprint_across=float(f), sample_step=float(np.linalg.norm(u)), scan_step=float(np.linalg.norm(v)), centre=[float(la0), float((lo0 + 180) % 360 - 180)], ns_extent=float(np.ptp(nn)), ew_extent=float(np.ptp(e))); out[n] = q
    # fraction of the missing radiance if the cloud were opaque at the two-channel temperature gives an area
    print('patch %d at %.0f km: long axis %.0f+-%.0f km towards bearing %.0f, short axis %.0f+-%.0f km (before removing blur %.0f x %.0f) ; one field of view covers %.0f x %.0f km, one sample step %.0f km, one scan step %.1f km' % (n, h, q['long_km'], q['long_err'], bearing, q['short_km'], q['short_err'], q['raw_long'], q['raw_short'], q['footprint_along'], q['footprint_across'], q['sample_step'], q['scan_step']))
    cell = np.linalg.norm(np.cross(np.append(u, 0), np.append(v, 0))); q['opaque_area'] = {str(t): float((w / (c11 - CT.R11(t))).sum() * cell) for t in ((224, 230, 216) if n < 3 else (263, 255, 245))}; print('    area if opaque with a top at', ', '.join('%s K: %.0f km2' % x for x in q['opaque_area'].items()))
json.dump(out, open(os.path.join(HERE, 'shape.json'), 'w'), indent=1)
