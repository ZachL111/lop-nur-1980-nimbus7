"""Stage 3: usual clear temperature, surroundings (80th percentile within 150 km), isolated cold patches."""
import sys, os; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G
from scipy.ndimage import label, distance_transform_edt, find_objects
LAPSE = 6.5; NODE = 'node'


def orbits(tag): return sorted(int(f[2:7]) for f in os.listdir(tape.WORK + 'cache/' + tag) if f.startswith('g_') and f.endswith('.npz') and 'tmp' not in f)


def load_all(tag, field):
    """T[pass, y, x] for every pass that saw anything of the core box"""
    out = {}; 
    for o in orbits(tag):
        z = np.load(tape.WORK + 'cache/%s/g_%05d.npz' % (tag, o)); out[o] = dict(T=z[field], row=z['row'], zen=z['zen'], year=int(z['year']), doy=int(z['doy']))
    return out


def surroundings(Tc, radius=150.0, pct=80.0, minshare=0.30):
    """exact percentile of the observed cells whose centre lies within the radius; NaN where fewer than minshare of the disc was observed"""
    r = int(radius // G.CELL); yy, xx = np.mgrid[-r:r + 1, -r:r + 1]; disc = np.hypot(yy, xx) * G.CELL <= radius + 1e-6; nd = disc.sum(); pad = np.full((G.NY + 2 * r, G.NX + 2 * r), np.nan, 'f4'); pad[r:-r, r:-r] = Tc; out = np.full(Tc.shape, np.nan, 'f4'); cols = np.where(np.isfinite(Tc).any(0))[0]
    if not len(cols): return out
    c0, c1 = max(cols[0] - 2, 0), min(cols[-1] + 3, G.NX); v = np.lib.stride_tricks.sliding_window_view(pad, (2 * r + 1, 2 * r + 1))
    for i in range(G.NY):
        w = v[i, c0:c1][:, disc]; n = np.isfinite(w).sum(1); use = n >= minshare * nd
        if not use.any(): continue
        s = np.sort(w[use], axis=1); m = n[use]; p = pct / 100. * (m - 1); a = np.floor(p).astype(int); f = p - a; q = np.arange(len(m)); val = s[q, a] * (1 - f) + s[q, np.minimum(a + 1, m - 1)] * f; tmp = np.full(c1 - c0, np.nan, 'f4'); tmp[use] = val; out[i, c0:c1] = tmp
    return out


def usual(stack, D, pct=85.0, rounds=4, minpass=6, near=None):
    """usual clear temperature of one October: percentile over the passes after each pass has been shifted by its own overall warmth
    (median of T minus the usual value over its cells with D < 10 K). Returns U[y,x] and the shift of every pass."""
    ks = list(stack); T = np.stack([stack[o]['T'] for o in ks]); C = np.stack([D[o] < 10 for o in ks]); s = np.zeros(len(ks)); n = np.isfinite(T).sum(0)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        for it in range(rounds):
            U = np.nanpercentile(T - s[:, None, None].astype('f4'), pct, axis=0); U[n < minpass] = np.nan; d = T - U[None]; d = np.where(C if near is None else C & (d > s[:, None, None] - near), d, np.nan); ns = np.array([np.nanmedian(x) if np.isfinite(x).sum() > 200 else np.nan for x in d]); 
            ns = np.where(np.isfinite(ns), ns, 0.); s = ns - np.median(ns)
        # level: U is a high percentile, so clear cells lie a little below it; the shift makes the median clear cell of the pass agree with the usual clear value
        U = np.nanpercentile(T - s[:, None, None].astype('f4'), pct, axis=0); U[n < minpass] = np.nan
    return U, dict(zip(ks, s)), dict(zip(ks, [float(np.nanmedian(x)) if np.isfinite(x).sum() > 200 else np.nan for x in np.where(C, T - U[None] - s[:, None, None], np.nan)]))


def find(T, D, Upass, row, zen, conn=8, dmin=15., core=30., amin=500., amax=30000., lines=3, r1=20., r2=60., clear=10., nodata='notclear', centre='mean'):
    """all patches that meet the size and depth conditions, with the clear share of their ring"""
    st = np.ones((3, 3)) if conn == 8 else None; ok = np.isfinite(D); lab, n = label(ok & (D >= dmin), st); out = []; pad = int(r2 / G.CELL) + 2
    for q, sl in enumerate(find_objects(lab), 1):
        m = lab[sl] == q; area = m.sum() * G.CELL ** 2
        if area < amin or area > amax: continue
        d = np.where(m, D[sl], -1e9); j = np.unravel_index(d.argmax(), d.shape); jy, jx = j[0] + sl[0].start, j[1] + sl[1].start; depth = float(D[jy, jx]); du = float(Upass[jy, jx] - T[jy, jx])
        if not depth >= core: continue
        nl = len(np.unique(row[sl][m]))
        y0, y1, x0, x1 = max(sl[0].start - pad, 0), min(sl[0].stop + pad, G.NY), max(sl[1].start - pad, 0), min(sl[1].stop + pad, G.NX); w = lab[y0:y1, x0:x1] == q; dist = distance_transform_edt(~w) * G.CELL; ring = (dist >= r1 - 1e-6) & (dist <= r2 + 1e-6); Dw = D[y0:y1, x0:x1]; seen = np.isfinite(Dw)
        cl = ring & seen & (Dw < clear); share = cl.sum() / max(ring.sum() if nodata == 'notclear' else (ring & seen).sum(), 1); iy, ix = np.where(w); iy = iy + y0; ix = ix + x0
        cy, cx = (iy.mean(), ix.mean()) if centre == 'mean' else (jy, jx); ry, rx = int(round(cy)), int(round(cx))
        out.append(dict(area=float(area), depth=depth, dusual=du, coldest=float(T[jy, jx]), tmin=float(T[iy, ix].min()), nlines=nl, share=float(share), ring_seen=float((ring & seen).sum() / max(ring.sum(), 1)), cy=float(cy), cx=float(cx), ry=ry, rx=rx, jy=int(jy), jx=int(jx), zen=float(zen[ry, rx]) if np.isfinite(zen[ry, rx]) else float(zen[jy, jx]), good=bool(du >= core and nl >= lines), cells=np.stack([iy, ix], 1)))
    return out
