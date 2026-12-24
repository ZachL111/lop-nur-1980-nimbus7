"""Small pictures of patches: 600 x 600 km of the 11.5 micron image on a 4 km grid, patch outlined in red, predicted area in blue."""
import sys, pickle; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, geom, grid as G
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import Delaunay
from scipy.ndimage import map_coordinates
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt


def fine(orbit, xc, yc, half=300., step=4., chan=115):
    z = np.load(tape.WORK + 'cache/reg/reg_%05d.npz' % orbit); x, tt, A, sc = z['x'], z['tt'], z['A'].astype(float), z['sc']; th = G.total(z, 'terrain'); c = z['c115']; T = z['tab115'][c].astype('f4'); T[(c < 3) | (c == 255)] = np.nan
    gx, gy = np.meshgrid(np.arange(xc - half, xc + half, step) + step / 2, np.arange(yc - half, yc + half, step) + step / 2); fi, fj = (gy - G.Y0) / 10 - .5, (gx - G.X0) / 10 - .5; H = map_coordinates(G.H, [fi, fj], order=1, mode='nearest'); R = map_coordinates(G.ROT, [fi, fj], order=1, mode='nearest')
    si = np.unique(np.append(np.arange(0, len(tt), 5), len(tt) - 1)); tg = tt[si]; ag = np.arange(2., 367., 5.); AG = np.broadcast_to(ag, (len(si), len(ag))); s = sc[si]; la, lo, zen, ae, an, rng = geom.pos(x, tg, AG, full=True, roll=(th[0] + th[3] * s)[:, None], pitch=(th[1] + th[4] * s)[:, None], yaw=th[2]); px, py = G.fwd(la, lo); TG = np.broadcast_to(tg[:, None], la.shape); ok = np.isfinite(la) & (zen < 81) & (np.abs(px - xc) < 1500) & (np.abs(py - yc) < 1500)
    D = Delaunay(np.stack([px[ok], py[ok]], 1)); q = LinearNDInterpolator(D, np.stack([np.tan(np.radians(zen))[ok], ae[ok], an[ok]], 1))(gx, gy); cr, sr = np.cos(R), np.sin(R); ex, ey = q[..., 1] * cr - q[..., 2] * sr, q[..., 1] * sr + q[..., 2] * cr; r = LinearNDInterpolator(D, np.stack([TG[ok], AG[ok]], 1))(gx + H * q[..., 0] * ex, gy + H * q[..., 0] * ey); tf, af = r[..., 0], r[..., 1]; bad = ~np.isfinite(tf); tf = np.where(bad, -1e9, tf); af = np.where(bad, 184, af)
    i = np.clip(np.searchsorted(tt, tf), 1, len(tt) - 1); i = np.where(np.abs(tt[i - 1] - tf) <= np.abs(tt[i] - tf), i - 1, i); bad |= np.abs(tt[i] - tf) > .95; k0 = np.clip(np.round(af - (A[i, 184] - 184)).astype(int), 0, 367); best = np.full(k0.shape, 1e9); k = k0.copy()
    for d in range(-3, 4): kk = np.clip(k0 + d, 0, 367); e = np.abs(A[i, kk] - af); m = e < best; k[m], best[m] = kk[m], e[m]
    return np.where(bad, np.nan, T[i, k]), (xc - half, xc + half, yc - half, yc + half)


def outline(ax, cells, **kw):
    """edges of a set of cells"""
    S = set(map(tuple, np.asarray(cells).tolist())); seg = []
    for i, j in S:
        x, y = G.X0 + 10 * j, G.Y0 + 10 * i
        if (i - 1, j) not in S: seg.append([(x, y), (x + 10, y)])
        if (i + 1, j) not in S: seg.append([(x, y + 10), (x + 10, y + 10)])
        if (i, j - 1) not in S: seg.append([(x, y), (x, y + 10)])
        if (i, j + 1) not in S: seg.append([(x + 10, y), (x + 10, y + 10)])
    from matplotlib.collections import LineCollection; ax.add_collection(LineCollection(seg, **kw))


def panel(ax, p, area=None, title='', others=(), vmin=215, vmax=308):
    xc, yc = G.X0 + 10 * (p['cx'] + .5), G.Y0 + 10 * (p['cy'] + .5); T, ext = fine(p['orbit'], xc, yc); ax.imshow(T, origin='lower', extent=ext, cmap='gray_r', vmin=vmin, vmax=vmax, interpolation='nearest'); ax.contour(G.XC, G.YC, G.H, [2.0, 3.5], colors=['orange', 'gold'], linewidths=.6); ax.contour(G.XC, G.YC, G.LAKE, [.4], colors='lime', linewidths=.8)
    if area is not None: outline(ax, area, colors='deepskyblue', linewidths=1.3)
    for q in others: outline(ax, q['cells'], colors='magenta', linewidths=.8)
    outline(ax, p['cells'], colors='red', linewidths=1.3); ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3]); ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=9)


if __name__ == '__main__':
    res, rows, prow, X = pickle.load(open(tape.WORK + 'cache/main.pkl', 'rb')); A = {(a['orbit'], a['site']): a for q in range(5) for a in pickle.load(open(tape.WORK + 'cache/terrain/areas_%d.pkl' % q, 'rb')) if a['trial']}
    H = []
    for r in rows:
        if r['any'] and r['strict'] is not None:
            S = set(map(tuple, A[r['orbit'], r['site']]['area'].tolist()))
            for p in prow:
                if p['orbit'] == r['orbit'] and p['strict'] and (p['ry'], p['rx']) in S: H.append((r, p))
    H.sort(key=lambda q: (q[0]['time'], q[0]['site'])); print(len(H), 'strict patches in areas')
    for n, (r, p) in enumerate(H): print(n + 1, r['orbit'], r['site'], r['time'].strftime('%Y-%m-%d %H:%M:%S'), 'counted' if r['count'] else 'any sky only', 'clear %.2f obs %.2f' % (r['clear'], r['observed']), '| %.2f N %.2f E' % (p['lat'], p['lon']), 'area %d depth %.1f below usual %.1f coldest %.1f K lines %d ring %.3f zen %.0f' % (p['area'], p['depth'], p['dusual'], p['coldest'], p['nlines'], p['share'], p['zen']))
    for s in range(0, len(H), 4):
        fig, ax = plt.subplots(2, 2, figsize=(14, 14.8)); [a.axis('off') for a in ax.ravel()]
        for a, n in zip(ax.ravel(), range(s, min(s + 4, len(H)))):
            r, p = H[n]; a.axis('on'); panel(a, p, A[r['orbit'], r['site']]['area'], '#%d %s %s UTC orbit %d %s%s\n%.2f N %.2f E  %d km2  depth %.0f K  coldest %.0f K  zen %.0f' % (n + 1, r['site'], r['time'].strftime('%Y-%m-%d %H:%M'), r['orbit'], 'clear %.2f' % r['clear'], '' if r['count'] else ' (any sky only)', p['lat'], p['lon'], p['area'], p['depth'], p['coldest'], p['zen']), [q for q in prow if q['orbit'] == p['orbit'] and q is not p])
        plt.tight_layout(); plt.savefig(tape.WORK + 'hits_sheet%d.png' % (s // 4 + 1), dpi=80); plt.close()
