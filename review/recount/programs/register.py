"""Stage 1: decode one orbit, compute positions, fit the image to the terrain, save the regional samples.
usage: register.py part nparts   -> cache/reg_<orbit>.npz and a line per orbit in the log"""
import sys, time, os, json; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, geom, orbit as O
from scipy.ndimage import gaussian_filter, map_coordinates
BOX = (30.5, 51.5, 69.0, 117.0)
SCALE = -0.0017                                              # angle step 0.17 % smaller than nominal: found from the left-over errors of round 1 as a function of the scan angle (resid.py)
tz = np.load(tape.INP + 'terrain.npz'); TLA, TLO = tz['lat'].astype(float), tz['lon'].astype(float); Z0 = np.maximum(tz['z'].astype('f4'), -155.); LK = tz['lake'].astype('f4')
SIG = (2.2, 3.5, 5.5)                                        # km, across-scan smoothing of the terrain for near, middle and far slant ranges
def sm(a, s): return gaussian_filter(a, (s / 4.45, s / 3.4)).astype('f4')
ZS = [sm(Z0, s) / 1000. for s in SIG]; LS = [sm(LK, s) for s in SIG]


def samp(stack, lev, la, lo):
    fi, fj = (la - TLA[0]) / 0.04, (lo - TLO[0]) / 0.04; out = np.zeros(la.shape, 'f4')
    for l in range(3):
        m = lev == l
        if m.any(): out[m] = map_coordinates(stack[l], [fi[m], fj[m]], order=1, mode='nearest')
    return out


def ground(g, th):
    """ground position (lat, lon, height km) of every sample for a small extra roll, pitch, yaw (linear); parallax solved by iteration"""
    la = g['la'] + g['dla'][0] * th[0] + g['dla'][1] * th[1] + g['dla'][2] * th[2]; lo = g['lo'] + g['dlo'][0] * th[0] + g['dlo'][1] * th[1] + g['dlo'][2] * th[2]
    if len(th) > 3: s = g['s']; la = la + g['dla'][0] * th[3] * s + g['dla'][1] * th[4] * s; lo = lo + g['dlo'][0] * th[3] * s + g['dlo'][1] * th[4] * s
    tn = np.tan(np.radians(np.minimum(g['zen'], 78.))); ky, kx = tn * g['an'] / 111.195, tn * g['ae'] / (111.195 * np.cos(np.radians(la)))
    h = samp(ZS, g['lev'], la, lo)
    for _ in range(4): h = 0.5 * h + 0.5 * samp(ZS, g['lev'], la - h * ky, lo - h * kx)
    return la - h * ky, lo - h * kx, h


def along(f): r = f.copy(); r[:, 1:-1] = .25 * f[:, :-2] + .5 * f[:, 1:-1] + .25 * f[:, 2:]; return r


def windows(ns, nk, hs=40, hk=28):
    return ns // hs, nk // hk, hs, hk


def blk(a, sh):
    a_, b_, hs, hk = sh; return a[:a_ * hs, :b_ * hk].reshape(a_, hs, b_, hk).transpose(0, 2, 1, 3).reshape(a_ * b_, hs * hk)


def regress(g, th, w, sh, need=False):
    la, lo, h = ground(g, th); zp = along(h); lk = along(samp(LS, g['lev'], la, lo)); X = [g['X1'], g['Xi'], g['Xk'], blk(zp, sh).astype(float), blk(lk, sh).astype(float)]; X = np.stack(X, -1); y = g['y']
    N = np.einsum('wni,wn,wnj->wij', X, w, X); N += np.eye(5)[None] * np.array([1e-6, 1e-6, 1e-6, .3, 1.0]); v = np.einsum('wni,wn,wn->wi', X, w, y)
    # weak prior for the height coefficient: -6 K/km, lake -3 K
    v[:, 3] += .3 * -6; v[:, 4] += 1.0 * -3; c = np.linalg.solve(N, v[..., None])[..., 0]; r = y - np.einsum('wni,wi->wn', X, c)
    return (r, c, X, N) if need else r


def fit_terrain(g, T, sh, first=True):
    use = np.isfinite(T) & (g['zen'] < 70) & g['in']; y = np.where(use, T, 0.); g['y'] = blk(y, sh).astype(float); ub = blk(use, sh)
    ns, nk = T.shape; i, k = np.mgrid[0:ns, 0:nk]; g['Xi'] = blk((i % sh[2]) / sh[2] - .5, sh); g['Xk'] = blk((k % sh[3]) / sh[3] - .5, sh); g['X1'] = np.ones_like(g['Xi'])
    h0 = blk(along(ground(g, np.zeros(3))[2]), sh); a = np.where(ub, g['y'] + 6.5 * h0, np.nan)
    with np.errstate(all='ignore'):
        import warnings; warnings.simplefilter('ignore'); p = np.nanpercentile(a, 80, axis=1)
    w0 = (ub & (a > p[:, None] - 14)).astype(float); good = w0.sum(1) > 250; w0[~good] = 0; relief = np.std(h0, 1); w = w0.copy()
    def score(th, w): r = regress(g, th, w, sh); return float(np.sum(w * np.minimum(r * r, 36.)))
    # coarse search in roll and pitch
    R, P = (np.arange(-.85, .86, .17), np.arange(-1.0, 1.01, .2)) if first else (np.arange(-.17, .18, .17), np.arange(-.2, .21, .2)); S = np.array([[score((a_, b_, 0.), w) for b_ in P] for a_ in R]); ia, ib = np.unravel_index(S.argmin(), S.shape); th = np.array([R[ia], P[ib], 0., 0., 0.]); s0 = S.min(); med = float(np.median(S)); coarse = th[:2].copy(); edge = ia in (0, len(R) - 1) or ib in (0, len(P) - 1)
    def step(th, w, free):
        r, c, X, N = regress(g, th, w, sh, True); J = []
        for j in range(5):
            if not free[j]: J.append(np.zeros_like(r)); continue
            d = np.zeros(5); d[j] = .06; la, lo, h = ground(g, th + d); la2, lo2, h2 = ground(g, th - d); dz = blk((along(h) - along(h2)) / .12, sh); dl = blk((along(samp(LS, g['lev'], la, lo)) - along(samp(LS, g['lev'], la2, lo2))) / .12, sh); f = c[:, 3:4] * dz + c[:, 4:5] * dl
            b = np.linalg.solve(N, np.einsum('wni,wn,wn->wi', X, w, f)[..., None])[..., 0]; J.append(f - np.einsum('wni,wi->wn', X, b))
        J = np.stack(J, -1); s = 1.4826 * np.median(np.abs(r[w > 0])) + .3; wr = w / (1 + (r / (2.5 * s)) ** 2); A = np.einsum('wni,wn,wnj->wij', J, wr, J) / s ** 2 / 6; B = np.einsum('wni,wn,wn->wi', J, wr, r) / s ** 2 / 6
        return A, B, r, s
    pri = np.array([0, 0, 1 / .5 ** 2, 1 / .15 ** 2, 1 / .15 ** 2])
    for it in (range(9) if first else range(4, 9)):
        free = [1, 1, it > 1, it > 3, it > 3]; A, B, r, s = step(th, w, free); H = A.sum(0) + np.diag(pri) + np.diag(1e-3 + 1e6 * (1 - np.array(free, float))); d = np.linalg.solve(H, B.sum(0) - pri * th); th = th + np.clip(d, -.25, .25)
        if it in (2, 4): w = w0 * (r > -9) * (np.abs(r) < 14)
    A, B, r, s = step(th, w, [1] * 5); cov = np.linalg.inv(A.sum(0) + np.diag(pri))
    # jackknife over groups of windows
    nw = len(A); grp = np.arange(nw) % 8; jk = []
    for q in range(8):
        m = grp != q; jk.append(np.linalg.solve(A[m].sum(0) + np.diag(pri), B[m].sum(0) - pri * th))
    err = np.sqrt(7 / 8 * np.sum((np.array(jk) - np.mean(jk, 0)) ** 2, 0))
    y = g['y']; 
    # share of variance explained by height+lake beyond the trend
    X0 = np.stack([g['X1'], g['Xi'], g['Xk']], -1); N0 = np.einsum('wni,wn,wnj->wij', X0, w, X0) + 1e-6 * np.eye(3); c0 = np.linalg.solve(N0, np.einsum('wni,wn,wn->wi', X0, w, y)[..., None])[..., 0]; r0 = y - np.einsum('wni,wi->wn', X0, c0); r2 = 1 - np.sum(w * r * r) / max(np.sum(w * r0 * r0), 1e-9)
    return th, err, dict(coarse=coarse.tolist(), edge=bool(edge), s0=s0, smed=med, r2=float(r2), resid=float(s), nwin=int((w.sum(1) > 200).sum()), used=float((w > 0).sum() / max(ub.sum(), 1)))


def limb(o, s, A):
    """angle (file samples, true-time scale) where the 11.5 um count falls through 12 at both ends of each scan"""
    c = o['c115'][s].astype(float); c[c == 255] = 0; L, R = np.full(len(s), np.nan), np.full(len(s), np.nan)
    for i in range(len(s)):
        a = c[i]; j = np.where((a[:40] < 12) & (a[1:41] >= 12))[0]
        if len(j): j = j[0]; f = (12 - a[j]) / (a[j + 1] - a[j]); L[i] = A[i, j] * (1 - f) + A[i, j + 1] * f
        j = np.where((a[327:367] >= 12) & (a[328:368] < 12))[0]
        if len(j): j = j[-1] + 327; f = (a[j] - 12) / (a[j] - a[j + 1]); R[i] = A[i, j] * (1 - f) + A[i, j + 1] * f
    return L, R


def region_scans(o):
    la, lo = o['glat'], o['glon']; ins = ((la > BOX[0]) & (la < BOX[1]) & (lo > BOX[2]) & (lo < BOX[3])).any(1); mid = np.nan_to_num(la[:, 46]); n = len(mid)
    up = np.zeros(n, bool); up[3:-3] = (mid[6:] - mid[:-6]) > 0; dt = np.append(1, np.diff(o['tq'])); s = np.where(ins & up & (np.isfinite(la[:, 46])))[0]
    if len(s) < 40: return s[:0]
    # keep the longest run (the pass), allow gaps
    cut = np.where(np.diff(s) > 200)[0]; parts = np.split(s, cut + 1); s = max(parts, key=len); return np.arange(s[0], s[-1] + 1)


def process(f, save=True):
    o = tape.read(f); s = region_scans(o)
    if len(s) < 40: return dict(orbit=o['orbit'], file=o['path'], status='no daylight scans over the region', nscan=len(s))
    q, phi, fr, n = geom.phases(o['c115'], o['tq']); t = (o['t_ms'] - o['ascnode_ms']) / 1000.; dt = np.append(1.25, np.diff(t))
    ok = np.isfinite(o['glat'][:, 40]) & (dt > 0) & (np.arange(len(t)) < len(t) - 15); sel = np.where(ok)[0][::12]; x, m, rms, t = geom.fit_orbit(o, sel)
    # time stamps: quarter seconds; use the turn number for even spacing
    nn = n[s]; ts = t[s]; off = np.median(ts - 1.25 * nn); tt = np.where(np.abs(ts - 1.25 * nn - off) < .6, 1.25 * nn + off, ts)
    A, mm = geom.true_angle(q[s], phi[s]); C = float(np.mean((A - np.arange(368))[:, 20:350])); A = A - C; T = o['tab115'][o['c115'][s]].copy(); T[(o['c115'][s] < 3) | (o['c115'][s] == 255)] = np.nan
    L, Rr = limb(o, s, A); mid = (L + Rr) / 2; sc = (tt - tt.mean()) / 150.; gd = np.isfinite(mid) & (np.abs(mid - np.nanmedian(mid)) < 1.5); lf = np.zeros(2)
    if gd.sum() > 100:
        w_ = np.ones(gd.sum())
        for _ in range(8): lf = np.polyfit(sc[gd], mid[gd] - 184, 1, w=w_); rr_ = mid[gd] - 184 - np.polyval(lf, sc[gd]); w_ = 1 / np.sqrt(1 + (rr_ / .25) ** 2)
    nl = int(gd.sum()); lerr = float(np.std(rr_)) if gd.sum() > 100 else np.nan
    A = 184 + (A - np.polyval(lf, sc)[:, None] - 184) * (1 + SCALE); x[6] = 0.0
    # file attitude as a start: constant roll/pitch/yaw in the region that reproduces the file's own positions
    gk = np.arange(11, 84, 4); AF = np.broadcast_to(gk * 4., (len(s), len(gk))); y0, z0 = geom.pos(x, tt, AF); e, nn_ = O.enu_km(o['glat'][s][:, gk], o['glon'][s][:, gk], y0, z0); M = []
    for kw in (dict(roll=.1), dict(pitch=.1), dict(yaw=.1)): e1, n1 = O.enu_km(*geom.pos(x, tt, AF, **kw), y0, z0); M.append(np.concatenate([e1.ravel(), n1.ravel()]) / .1)
    M = np.stack(M, 1); Y = np.concatenate([e.ravel(), nn_.ravel()]); g_ = np.isfinite(M).all(1) & np.isfinite(Y); fa = np.linalg.lstsq(M[g_], Y[g_], rcond=None)[0]; left = Y[g_] - M[g_] @ fa
    th0 = np.array([0., fa[1], fa[2]]) if gd.sum() > 100 else fa.copy(); tot = np.zeros(5); info = None; prev = tape.WORK + 'cache/round1/reg_%05d.npz' % o['orbit']; start = os.path.exists(prev)
    if start: tot = np.load(prev)['tot'].copy()
    for rnd in range(2):
        rp = th0[0] + tot[0] + tot[3] * sc, th0[1] + tot[1] + tot[4] * sc, th0[2] + tot[2]
        kw = dict(roll=rp[0][:, None], pitch=rp[1][:, None], yaw=rp[2]); la, lo, zen, ae, an, rng = geom.pos(x, tt, A, full=True, **kw)
        d = [geom.pos(x, tt, A, **dict(kw, **{k_: kw[k_] + .1})) for k_ in ('roll', 'pitch', 'yaw')]
        inn = np.isfinite(la) & (la > BOX[0]) & (la < BOX[1]) & (lo > BOX[2]) & (lo < BOX[3]); fin = np.isfinite(la)
        nz = lambda a: np.where(np.isfinite(a), a, 0.)
        g = dict(la=np.where(fin, la, 40.), lo=np.where(fin, lo, 64.), dla=[nz((q_[0] - la) / .1) for q_ in d], dlo=[nz((q_[1] - lo) / .1) for q_ in d], zen=np.where(fin, zen, 89.), ae=nz(ae), an=nz(an), s=np.broadcast_to(sc[:, None], la.shape)); g['in'] = inn
        g['lev'] = np.digitize(np.where(fin, rng, 3000.), (1200., 1700.)); sh = windows(*T.shape); th, err, inf = fit_terrain(g, T, sh, rnd == 0 and not start); tot = tot + th
        if info is None: info = inf
        else: info2 = inf
    rp = th0[0] + tot[0] + tot[3] * sc, th0[1] + tot[1] + tot[4] * sc, th0[2] + tot[2]; kw = dict(roll=rp[0][:, None], pitch=rp[1][:, None], yaw=rp[2]); la, lo, zen, ae, an, rng = geom.pos(x, tt, A, full=True, **kw)
    wid = float(np.nanmedian(Rr - L)) if np.isfinite(mid).any() else np.nan
    r = dict(orbit=o['orbit'], file=o['path'], status='ok', nscan=len(s), year=o['year'], doy=o['doy'], x=x.tolist(), fit_median_km=m, fit_rms_km=rms, file_att=fa.tolist(), file_left_km=float(np.median(np.abs(left))), corr=tot.tolist(), err=err.tolist(), coarse=info['coarse'], edge=info['edge'], r2=info2['r2'], resid=info2['resid'], nwin=info2['nwin'], used=info2['used'], contrast=1 - info['s0'] / info['smed'], limb_line=lf.tolist(), limb_n=nl, limb_sd=lerr, limb_width=wid, match=float((fr[s] == 1).mean()), phi_span=float(np.ptp(phi[s])), C=C, gaps=int((np.abs(np.diff(ts) - 1.25) > .01).sum()), tgap=float(np.max(np.diff(ts))), node_ms=o['ascnode_ms'])
    if save:
        np.savez(tape.WORK + 'cache/reg/reg_%05d.npz' % o['orbit'], x=x, tt=tt, A=A.astype('f4'), s=s, c115=o['c115'][s], c67=o['c67'][s], th0=th0, tot=tot, sc=sc, flags=o['flags'][s], node_ms=o['ascnode_ms'], year=o['year'], doy=o['doy'], tab115=o['tab115'], tab67=o['tab67'], L=L, R=Rr)
    return r


if __name__ == '__main__':
    F = tape.files(); 
    if sys.argv[1] == 'orbit': F = [f for f in F if any(('o%05d' % int(a)) in f for a in sys.argv[2:])]; out = None
    else: part, n = int(sys.argv[1]), int(sys.argv[2]); F = F[part::n]; out = tape.WORK + 'cache/reg/part%d.jsonl' % part; os.makedirs(tape.WORK + 'cache/reg', exist_ok=True); open(out, 'w').close()
    for f in F:
        t0 = time.time()
        try: r = process(f)
        except Exception as ex: import traceback; traceback.print_exc(); r = dict(file=os.path.basename(f), status='error ' + repr(ex))
        r['sec'] = time.time() - t0
        if out: open(out, 'a').write(json.dumps(r) + '\n')
        if r['status'] == 'ok': print(r['orbit'], r['doy'], 'n', r['nscan'], 'file att', np.round(r['file_att'], 3), 'corr', np.round(r['corr'], 3), '+-', np.round(r['err'], 3), 'coarse', np.round(r['coarse'], 2), 'edge' if r['edge'] else '', 'r2 %.2f res %.1f nw %d used %.2f contrast %.2f' % (r['r2'], r['resid'], r['nwin'], r['used'], r['contrast']), 'limb line %.2f %.2f n %d sd %.2f w %.1f' % (*r['limb_line'], r['limb_n'], r['limb_sd'], r['limb_width']), 'match %.3f phi %.1f gaps %d %.1f' % (r['match'], r['phi_span'], r['gaps'], r['tgap']), '%.1fs' % r['sec'], flush=True)
        else: print(r, flush=True)
