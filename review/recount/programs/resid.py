"""left-over roll and pitch error as a function of the scan angle, after the terrain fit of every pass (sum of the normal equations of single windows)"""
import sys, os, json; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, geom, register as R, warnings; warnings.simplefilter('ignore')
part, n = int(sys.argv[1]), int(sys.argv[2]); scale = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
orb = sorted(int(f[4:9]) for f in os.listdir(tape.WORK + 'cache/reg') if f.startswith('reg_') and f.endswith('.npz'))[part::n]; out = []
for ob in orb:
    z = np.load(tape.WORK + 'cache/reg/reg_%05d.npz' % ob); x, tt, A, sc = z['x'], z['tt'], z['A'].astype(float), z['sc']; A = 184 + (A - 184) * (1 + scale); T = z['tab115'][z['c115']].copy(); T[(z['c115'] < 3) | (z['c115'] == 255)] = np.nan; t0, tot = z['th0'], z['tot']
    kw = dict(roll=(t0[0] + tot[0] + tot[3] * sc)[:, None], pitch=(t0[1] + tot[1] + tot[4] * sc)[:, None], yaw=t0[2] + tot[2]); la, lo, zen, ae, an, rng = geom.pos(x, tt, A, full=True, **kw); d = [geom.pos(x, tt, A, **dict(kw, **{k_: kw[k_] + .1})) for k_ in ('roll', 'pitch', 'yaw')]
    fin = np.isfinite(la); nz = lambda a: np.where(np.isfinite(a), a, 0.); g = dict(la=np.where(fin, la, 40.), lo=np.where(fin, lo, 64.), dla=[nz((q_[0] - la) / .1) for q_ in d], dlo=[nz((q_[1] - lo) / .1) for q_ in d], zen=np.where(fin, zen, 89.), ae=nz(ae), an=nz(an), s=np.broadcast_to(sc[:, None], la.shape)); g['in'] = fin & (la > R.BOX[0]) & (la < R.BOX[1]) & (lo > R.BOX[2]) & (lo < R.BOX[3]); g['lev'] = np.digitize(np.where(fin, rng, 3000.), (1200., 1700.))
    sh = R.windows(*T.shape); use = np.isfinite(T) & (g['zen'] < 72) & g['in']; y = np.where(use, T, 0.); g['y'] = R.blk(y, sh).astype(float); ub = R.blk(use, sh); ns, nk = T.shape; i, k = np.mgrid[0:ns, 0:nk]; g['Xi'] = R.blk((i % sh[2]) / sh[2] - .5, sh); g['Xk'] = R.blk((k % sh[3]) / sh[3] - .5, sh); g['X1'] = np.ones_like(g['Xi'])
    h0 = R.blk(R.along(R.ground(g, np.zeros(3))[2]), sh); a = np.where(ub, g['y'] + 6.5 * h0, np.nan); p = np.nanpercentile(a, 80, axis=1); w0 = (ub & (a > p[:, None] - 14)).astype(float); w0[~(w0.sum(1) > 250)] = 0; w = w0.copy(); th = np.zeros(5)
    for it in range(2): r, c, X, N = R.regress(g, th, w, sh, True); w = w0 * (r > -8) * (np.abs(r) < 12)
    r, c, X, N = R.regress(g, th, w, sh, True); s = 1.4826 * np.median(np.abs(r[w > 0])) + .3; J = []
    for j in (0, 1):
        dd = np.zeros(5); dd[j] = .06; l1, o1, h1 = R.ground(g, dd); l2, o2, h2 = R.ground(g, -dd); f = c[:, 3:4] * R.blk((R.along(h1) - R.along(h2)) / .12, sh) + c[:, 4:5] * R.blk((R.along(R.samp(R.LS, g['lev'], l1, o1)) - R.along(R.samp(R.LS, g['lev'], l2, o2))) / .12, sh); b = np.linalg.solve(N, np.einsum('wni,wn,wn->wi', X, w, f)[..., None])[..., 0]; J.append(f - np.einsum('wni,wi->wn', X, b))
    J = np.stack(J, -1); wr = w / (1 + (r / (2.5 * s)) ** 2); AA = np.einsum('wni,wn,wnj->wij', J, wr, J) / s ** 2; BB = np.einsum('wni,wn,wn->wi', J, wr, r) / s ** 2; ncol = sh[1]
    for v in range(len(AA)):
        if w[v].sum() > 250: out.append((ob, v // ncol, v % ncol, AA[v, 0, 0], AA[v, 0, 1], AA[v, 1, 1], BB[v, 0], BB[v, 1], np.median(g['zen'][:sh[0] * 40, :ncol * 28].reshape(sh[0], 40, ncol, 28)[v // ncol, :, v % ncol])))
np.save(tape.WORK + 'cache/resid%d.npy' % part, np.array(out)); print(part, len(out))
