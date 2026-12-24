"""Search the whole orbit for isolated cold patches over land: algorithm_v1.md with the two changes of algorithm_v2.md.

Run:  <venv>/bin/python -I detect.py            real data, writes detect_v2.json
      <venv>/bin/python -I detect.py selftest   artificial scene with planted patches (does not touch the real temperatures)
"""
import json, os, sys
import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, unit, RE, hms

P = dict(dcold=13.0, dcore=30.0, bg_in=60.0, bg_out=200.0, bg_min=40, ring_in=25.0, ring_out=150.0, ring_min=40, ring_km2=13500.0, bg_km2=9000.0,
         min_samples=3, min_scans=2, max_dim=150.0, max_cold=0.10, max_spread=7.5, min_env=240.0, min_land=0.5, max_zen=75.0)


def chord(km):
    return 2 * np.sin(km / RE / 2)


def ring_stats(T, p):
    med = np.median(T); lo, hi = np.percentile(T, [16, 84])
    return med, (hi - lo) / 2, float(np.mean(T <= med - p['dcold']))


def cell_area(lat, lon):
    """ground area (km2) represented by each sample: spacing along the scan times spacing between scans"""
    v = unit(lat, lon) * RE
    dx = np.full(lat.shape, np.nan); dy = dx.copy()
    dx[:, 1:-1] = np.linalg.norm(v[:, 2:] - v[:, :-2], axis=-1) / 2
    dy[2:-2] = np.linalg.norm(v[4:] - v[:-4], axis=-1) / 4
    dy[0:2] = dy[2:3]; dy[-2:] = dy[-3:-2]
    a = dx * dy
    bad = dy > 15; a[bad] = np.nan                       # across the time gap
    row = np.nanmedian(np.where(np.isfinite(a), a, np.nan), axis=0) if np.isfinite(a).any() else a
    return np.where(np.isfinite(a), a, row[None, :])


def run(T, lat, lon, land, zen, c, gap, p=P, log=print):
    valid = np.isfinite(T) & np.isfinite(lat) & (zen[None, :] <= p['max_zen'])
    ns, nk = T.shape
    ii, kk = np.where(valid); v = unit(lat[ii, kk], lon[ii, kk]); Tv = T[ii, kk]; Lv = land[ii, kk]
    area = cell_area(lat, lon); Al = area[ii, kk][Lv]
    tree_l = cKDTree(v[Lv]); Tl = Tv[Lv]; tree_a = cKDTree(v)
    # ---- F1 first-guess background at nodes, and the searched-area test at the same nodes
    ni, nj = np.arange(1, ns, 3), np.arange(2, nk, 4)
    B0 = np.full((len(ni), len(nj)), np.nan); env = np.full((len(ni), len(nj), 5), np.nan)
    NI, NJ = np.meshgrid(ni, nj, indexing='ij'); ok = valid[NI, NJ]
    nodes = np.argwhere(ok); vn = unit(lat[NI, NJ][ok], lon[NI, NJ][ok])
    for s in range(0, len(nodes), 400):
        blk = vn[s:s + 400]
        near = tree_l.query_ball_point(blk, chord(p['bg_out']))
        cnt_all = tree_a.query_ball_point(blk, chord(p['ring_out']), return_length=True) - tree_a.query_ball_point(blk, chord(p['ring_in']), return_length=True)
        for j, idx in enumerate(near):
            if len(idx) < p['bg_min']: continue
            a, b = nodes[s + j]
            idx = np.asarray(idx); d = np.linalg.norm(tree_l.data[idx] - blk[j], axis=1)
            sel = idx[d >= chord(p['bg_in'])]; t = Tl[sel]
            if len(t) >= p['bg_min'] and Al[sel].sum() >= p['bg_km2']: B0[a, b] = np.median(t)
            sel = idx[(d >= chord(p['ring_in'])) & (d <= chord(p['ring_out']))]; r = Tl[sel]
            if len(r) >= p['ring_min'] and Al[sel].sum() >= p['ring_km2']:
                m, sp, fc = ring_stats(r, p); env[a, b] = (m, sp, fc, len(r) / max(cnt_all[j], 1), 1)
    near_i = np.clip(np.round((np.arange(ns) - 1) / 3).astype(int), 0, len(ni) - 1)
    near_k = np.clip(np.round((np.arange(nk) - 2) / 4).astype(int), 0, len(nj) - 1)
    B = B0[near_i][:, near_k]
    # ---- F2, F3 cold samples and candidates
    cold = valid & (T <= B - p['dcold'])
    eight = np.ones((3, 3), int)
    lab = np.zeros(T.shape, int); n1 = 0
    for a, b in ((0, gap), (gap, ns)):
        l, n = ndimage.label(cold[a:b], eight); l[l > 0] += n1; lab[a:b] = l; n1 += n
    core = cold & (T <= B - p['dcore'])
    cand = np.unique(lab[core]); log('cold groups', n1, 'with a sample 30 K below first guess', len(cand))
    copy = np.zeros(T.shape, bool); copy[:, 1:] = c[:, 1:] == c[:, :-1]      # refined below with the repeat phase
    res = {}
    slices = ndimage.find_objects(lab)

    def ring_of(mask_pts):
        near = tree_l.query_ball_point(mask_pts, chord(p['ring_out'])); idx = np.unique(np.concatenate([np.asarray(x, int) for x in near])) if len(near) else np.array([], int)
        if len(idx) == 0: return idx, 0
        d, _ = cKDTree(mask_pts).query(tree_l.data[idx]); idx = idx[(d >= chord(p['ring_in'])) & (d <= chord(p['ring_out']))]
        al = tree_a.query_ball_point(mask_pts, chord(p['ring_out'])); ia = np.unique(np.concatenate([np.asarray(x, int) for x in al]))
        da, _ = cKDTree(mask_pts).query(tree_a.data[ia]); nall = int(((da >= chord(p['ring_in'])) & (da <= chord(p['ring_out']))).sum())
        return idx, nall

    for g in cand:
        sl = slices[g - 1]; sub = np.argwhere(lab[sl] == g) + [sl[0].start, sl[1].start]
        if len(sub) > 60000:                                # continental-size cold area: cannot be compact; measured on a thinned set
            pts = sub[:: len(sub) // 20000]
        else:
            pts = sub
        tt = T[sub[:, 0], sub[:, 1]]; i0, k0 = sub[np.argmin(tt)]
        mask_pts = unit(lat[pts[:, 0], pts[:, 1]], lon[pts[:, 0], pts[:, 1]])
        if len(sub) > 4000:                                 # far larger than 150 km across; skip the expensive ring, record as not compact
            res[(i0, k0)] = dict(scan=i0, sample=k0, tmin=T[i0, k0], n=len(sub), fail=['A3 compact'], big=True, B0=B[i0, k0]); continue
        idx, nall = ring_of(mask_pts)
        if len(idx) < p['ring_min'] or Al[idx].sum() < p['ring_km2']:
            res[(i0, k0)] = dict(scan=i0, sample=k0, tmin=T[i0, k0], n=len(sub), fail=['M1 ring too small'], big=True, B0=B[i0, k0]); continue
        Tenv, Senv, fc = ring_stats(Tl[idx], p)
        # M2 patch redefined around the coldest sample
        a0, a1 = (0, gap) if i0 < gap else (gap, ns)
        w0, w1 = max(a0, i0 - 60), min(a1, i0 + 61); x0, x1 = max(0, k0 - 90), min(nk, k0 + 91)
        l, _ = ndimage.label(valid[w0:w1, x0:x1] & (T[w0:w1, x0:x1] < Tenv - p['dcold']), eight)
        g2 = l[i0 - w0, k0 - x0]
        if g2 == 0:
            continue
        sub = np.argwhere(l == g2) + [w0, x0]; mask_pts = unit(lat[sub[:, 0], sub[:, 1]], lon[sub[:, 0], sub[:, 1]])
        tt = T[sub[:, 0], sub[:, 1]]; i0, k0 = sub[np.argmin(tt)]
        idx, nall = ring_of(mask_pts)
        if len(idx) < p['ring_min'] or Al[idx].sum() < p['ring_km2']:
            res[(i0, k0)] = dict(scan=i0, sample=k0, tmin=T[i0, k0], n=len(sub), fail=['M1 ring too small'], big=True, B0=B[i0, k0]); continue
        Tenv, Senv, fc = ring_stats(Tl[idx], p)
        C = Tenv - T[i0, k0]
        hull = mask_pts if len(mask_pts) < 1500 else mask_pts[np.unique(np.concatenate([np.argsort(mask_pts @ u)[[0, -1]] for u in np.random.default_rng(0).normal(size=(400, 3))]))]
        dmax = np.max(np.linalg.norm(hull[:, None] - hull[None], axis=-1)) if len(hull) > 1 else 0.0
        dim = 2 * np.arcsin(dmax / 2) * RE
        uniq = int(np.sum(~copy[sub[:, 0], sub[:, 1]]))
        land_patch = float(land[sub[:, 0], sub[:, 1]].mean()); land_ring = len(idx) / max(nall, 1)
        fail = []
        if C < p['dcore']: fail.append('A1 contrast')
        if uniq < p['min_samples'] or len(np.unique(sub[:, 0])) < p['min_scans']: fail.append('A2 too few samples')
        if dim > p['max_dim']: fail.append('A3 compact')
        if fc > p['max_cold']: fail.append('A4 isolated')
        if Senv > p['max_spread']: fail.append('A5 uniform')
        if Tenv < p['min_env']: fail.append('A6 warm surface')
        if land_patch < p['min_land'] or land_ring < p['min_land']: fail.append('A7 land')
        res[(i0, k0)] = dict(scan=i0, sample=k0, tmin=T[i0, k0], B0=B[i0, k0], tenv=Tenv, senv=Senv, fcold=fc, contrast=C, n=len(sub), n_unique=uniq,
                             n30=int(np.sum(tt <= Tenv - p['dcore'])), n_scans=len(np.unique(sub[:, 0])), dim=dim, land_patch=land_patch, land_ring=land_ring, n_ring=len(idx), fail=fail,
                             members=sub.tolist() if len(sub) < 3000 else None)
    # ---- searched area
    passed = (env[..., 4] == 1) & (env[..., 0] >= p['min_env']) & (env[..., 1] <= p['max_spread']) & (env[..., 2] <= p['max_cold']) & (env[..., 3] >= p['min_land'])
    ps = passed[near_i][:, near_k] & valid & land
    te = env[..., 0][near_i][:, near_k]
    A = dict(land_viewed=float(np.nansum(area[valid & land])), searched=float(np.nansum(area[ps])), searched_env_ge_250=float(np.nansum(area[ps & (te >= 250)])),
             searched_env_ge_270=float(np.nansum(area[ps & (te >= 270)])), searched_env_ge_285=float(np.nansum(area[ps & (te >= 285)])))
    return list(res.values()), A, dict(B=B, ps=ps, te=te, env=env, area=area)


def true_copies(o):
    """mask of the inserted copies: sample k with (k - q - 1) divisible by 34"""
    k = np.arange(368)[None, :]; return (k - o['q'][:, None] - 1) % 34 == 0


def selftest():
    o = scene(); rng = np.random.default_rng(1)
    T = np.full(o['T11'].shape, 285.0) + rng.normal(0, 2.0, o['T11'].shape)
    land = o['land']; plant = []
    v = unit(o['lat'], o['lon'])
    ok = np.argwhere(land & (o['zen'][None] < 65) & np.isfinite(o['lat'])); ok = ok[(ok[:, 0] > 30) & (ok[:, 0] < 4830) & (abs(ok[:, 0] - 4231) > 30)]
    for n in range(60):
        i, k = ok[rng.integers(len(ok))]; r = rng.uniform(6, 45); depth = rng.uniform(33, 80)
        d = 2 * np.arcsin(np.clip(np.linalg.norm(v - v[i, k], axis=-1) / 2, 0, 1)) * RE
        T = np.where(d < r, 285 - depth, T); plant.append((i, k, r, depth))
    # one large cold deck that must be rejected
    d = 2 * np.arcsin(np.clip(np.linalg.norm(v - v[2700, 150], axis=-1) / 2, 0, 1)) * RE; T = np.where(d < 400, 220, T)
    T[~np.isfinite(o['lat'])] = np.nan
    R, A, _ = run(T, o['lat'], o['lon'], land, o['zen'], np.round(T * 1000), 4231)
    good = [r for r in R if not r['fail']]; hit = 0
    for i, k, r, dep in plant:
        near = [g for g in good if np.linalg.norm(v[g['scan'], g['sample']] - v[i, k]) * RE < r + 15]
        hit += bool(near)
        if not near:
            f = [g for g in R if np.linalg.norm(v[g['scan'], g['sample']] - v[i, k]) * RE < r + 15]
            print('missed plant scan %d sample %d radius %.0f depth %.0f lat %.1f:' % (i, k, r, dep, o['lat'][i, k]), [(x['fail'], round(x.get('dim', -1)), round(x.get('land_ring', -1), 2)) for x in f] or 'not a candidate')
    print('planted', len(plant), 'found and accepted', hit, 'accepted in total', len(good), 'areas (1e6 km2)', {k: round(x / 1e6, 2) for k, x in A.items()})


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'selftest':
        selftest(); sys.exit()
    o = scene(); gap = int(np.where(np.diff(o['tq']) != 5)[0][0]) + 1
    c = o['c115'].astype(float).copy(); cp = true_copies(o)
    c[:] = np.arange(368)[None, :]; c[cp] -= 1                                     # makes run() count exactly the inserted copies as copies
    R, A, dbg = run(o['T11'], o['lat'], o['lon'], o['land'], o['zen'], c, gap)
    for r in R:
        i, k = r['scan'], r['sample']; r['lat'], r['lon'], r['zen'], r['time'] = float(o['lat'][i, k]), float(o['lon'][i, k]), float(o['zen'][k]), hms(o['t_ms'][i])
    js = lambda x: x.item() if isinstance(x, np.generic) else x
    R = sorted(R, key=lambda r: -r.get('contrast', r['B0'] - r['tmin']))
    json.dump(dict(parameters=P, area_km2=A, candidates=[{a: (js(b) if not isinstance(b, list) else b) for a, b in r.items()} for r in R]), open(os.path.join(HERE, 'detect_v2.json'), 'w'), indent=0)
    np.savez_compressed(os.path.join(HERE, 'detect_v2_maps.npz'), B=dbg['B'].astype('f4'), searched=dbg['ps'], area=dbg['area'].astype('f4'))
    print('area 1e6 km2', {k: round(x / 1e6, 3) for k, x in A.items()})
    good = [r for r in R if not r['fail']]
    print('accepted', len(good), 'of', len(R), 'candidates')
    for n, r in enumerate(good[:40], 1):
        print('%2d scan %4d sample %3d %s lat %6.2f lon %6.2f zen %4.1f Tmin %5.1f Tenv %5.1f +- %3.1f C %4.1f n13 %3d (uniq %3d, %d scans) dim %3.0f km cold ring %.2f land %.2f/%.2f' % (
            n, r['scan'] + 1, r['sample'] + 1, r['time'], r['lat'], r['lon'], r['zen'], r['tmin'], r['tenv'], r['senv'], r['contrast'], r['n'], r['n_unique'], r['n_scans'], r['dim'], r['fcold'], r['land_patch'], r['land_ring']))
