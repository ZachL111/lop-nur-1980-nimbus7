"""Turns the window offsets (terrain_windows.json, coast_windows.json) into pointing corrections: roll, pitch, yaw, and tests the file's own attitude.
Everything refers to the true-angle positions. Out: pointing.json"""
import os, sys, json, glob
import numpy as np
from scipy.optimize import least_squares
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from geo import Geo
import orbit as O
G = Geo()


def load_windows():
    W = []; R = []; seen = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'terrain_part_*.json'))): R += json.load(open(f))
    for r in R: seen[(r['i0'], r['k0'])] = r
    json.dump(list(seen.values()), open(os.path.join(HERE, 'terrain_windows.json'), 'w'))
    for r in json.load(open(os.path.join(HERE, 'terrain_windows.json'))):
        t = r['true']
        if np.isfinite(t['dk']) and t['r2'] > 0.35 and t['sk'] < 0.35 and t['si'] < 0.45: W.append((r['i0'] + r['ns'] / 2, r['k0'] + r['nk'] / 2, t['dk'], t['di'], t['sk'], t['si'], 0, r['lat'], r['lon'], r['file']['dk'], r['file']['di']))
    have = {(w[0], w[1]) for w in W}
    for r in json.load(open(os.path.join(HERE, 'coast_windows.json'))):
        t = r['true']
        if np.isfinite(t[0]) and abs(t[2]) > 0.55 and t[3] < 0.35 and t[4] < 0.45: W.append((r['i0'] + 24, r['k0'] + 20, t[0], t[1], t[3], t[4], 1, r['lat'], r['lon'], r['file'][0], r['file'][1]))
    return np.array(W, float)


def partials(scan, A):
    """change of (dk, di) for 1 degree of roll, pitch, yaw, at the given places; dk, di = shift in samples / scans that gives the same ground point"""
    s, a = scan, A; P = lambda ds=0., da=0., **k: np.array(G.pos(s + ds, a + da, mode='file', **k))
    b = P(); en = lambda q: np.stack(O.enu_km(q[0], q[1], b[0], b[1]), -1)
    Js, Ja = en(P(ds=.5)) / .5, en(P(da=.5)) / .5; M = np.stack([Ja, Js], -1); I = np.linalg.inv(M); e = 0.05
    return np.stack([np.einsum('nij,nj->ni', I, en(P(**{k: e})) / e) for k in ('roll', 'pitch', 'yaw')], -1)      # n x 2 x 3


W = load_windows(); scan, k = W[:, 0], W[:, 1]; J = partials(scan, k); y = W[:, 2:4]; sig = np.hypot(W[:, 4:6], [0.12, 0.12])
pf, yf = np.degrees(np.interp(scan, G.idx, G.pitch)), np.degrees(np.interp(scan, G.idx, G.yaw))
print('windows used: %d terrain, %d coast ; day side (scans 2430-3700) %d, night side %d' % ((W[:, 6] == 0).sum(), (W[:, 6] == 1).sum(), ((scan > 2430) & (scan < 3700)).sum(), ((scan < 2430) | (scan >= 3700)).sum()))
def fit(cols, sel=slice(None), names=None):
    """cols: list of n x 2 design columns"""
    X = np.stack(cols, -1)[sel]; Y, S = y[sel], sig[sel]
    f = least_squares(lambda c: ((X @ c - Y) / S).ravel(), np.zeros(X.shape[-1]), loss='soft_l1', f_scale=1.5)
    cov = np.linalg.inv(f.jac.T @ f.jac); r = (X @ f.x - Y); chi = np.median(np.abs(r / S)) / 0.6745
    return f.x, np.sqrt(np.diag(cov)) * max(chi, 1), r
R, Pp, Yy = J[..., 0], J[..., 1], J[..., 2]; u = (scan - 2430) / 2430.0
rob = lambda r: 1.4826 * np.median(np.abs(r - np.median(r)))
res = {}
for name, cols, lab in (
    ('constant roll, pitch, yaw', [R, Pp, Yy], ['roll', 'pitch', 'yaw']),
    ('constant + share of file pitch and yaw to add', [R, Pp, Yy, Pp * pf[:, None], Yy * yf[:, None]], ['roll', 'pitch', 'yaw', 'x file pitch', 'x file yaw']),
    ('roll linear in time, rest constant + shares', [R, R * u[:, None], Pp, Yy, Pp * pf[:, None], Yy * yf[:, None]], ['roll', 'roll slope', 'pitch', 'yaw', 'x file pitch', 'x file yaw'])):
    c, e, r = fit(cols); res[name] = dict(zip(lab, zip(c.tolist(), e.tolist())))
    print('%-50s' % name, ' '.join('%s %.3f+-%.3f' % (a, b, d) for a, b, d in zip(lab, c, e)), '| left over dk %.2f di %.2f' % (rob(r[:, 0]), rob(r[:, 1])))
print('without any correction: dk %.2f di %.2f (scatter), medians %.2f %.2f' % (rob(y[:, 0]), rob(y[:, 1]), np.median(y[:, 0]), np.median(y[:, 1])))
# piecewise: independent roll, pitch, yaw per stretch of the orbit
print('stretch by stretch (degrees):'); seg = []
for a, b in ((2430, 2850), (2850, 2960), (2960, 3010), (3010, 3072), (3072, 3136), (3136, 3250), (3250, 3560), (3560, 3850), (3850, 4000), (4000, 4125), (4125, 4215), (4232, 4420), (4420, 4540), (4540, 4860)):
    s = (scan >= a) & (scan < b)
    if s.sum() < 4: print('  scans %d-%d: %d windows, skipped' % (a, b, s.sum())); continue
    many = np.ptp(k[s]) > 120 and s.sum() >= 5; c, e, r = fit([R, Pp, Yy] if many else [R, Pp], s); c = list(c) + ([] if many else [np.nan]); e = list(e) + ([] if many else [np.nan])
    seg.append(dict(scans=[a, b], n=int(s.sum()), roll=[c[0], e[0]], pitch=[c[1], e[1]], yaw=[c[2], e[2]], file_pitch=float(np.mean(pf[s])), file_yaw=float(np.mean(yf[s])), k=[float(k[s].min()), float(k[s].max())]))
    print('  scans %d-%d n %2d k %3.0f-%3.0f  roll %6.3f+-%.3f  pitch %6.3f+-%.3f  yaw %6.3f+-%.3f   (file: pitch %.3f yaw %.3f)  left over dk %.2f di %.2f' % (a, b, s.sum(), k[s].min(), k[s].max(), c[0], e[0], c[1], e[1], c[2], e[2], np.mean(pf[s]), np.mean(yf[s]), rob(r[:, 0]), rob(r[:, 1])))
# offsets of the file's own positions, in km along the track and along the scan line, whole orbit
b = np.array(G.pos(scan, k, mode='file')); en = lambda q: np.stack(O.enu_km(q[0], q[1], b[0], b[1]), -1); Ma = en(np.array(G.pos(scan + .5, k, mode='file'))) / .5; Mk = en(np.array(G.pos(scan, k + .5, mode='file'))) / .5
km = {}
for lab, c1, c2 in (('file positions', 9, 10), ('timing model', 2, 3)):
    okf = np.isfinite(W[:, c1]) & np.isfinite(W[:, c2]); dk_, di_ = W[okf, c1], W[okf, c2]; d = Mk[okf] * dk_[:, None] + Ma[okf] * di_[:, None]; al = (d * Ma[okf]).sum(1) / np.linalg.norm(Ma[okf], axis=1); ac = (d * Mk[okf]).sum(1) / np.linalg.norm(Mk[okf], axis=1); tot = np.hypot(*d.T); deg = dk_ * .33882; q3 = lambda v: [float(np.median(v)), float(1.4826 * np.median(np.abs(v - np.median(v))))]
    km[lab] = dict(n=int(okf.sum()), along_track_km=q3(al), along_scan_km=q3(ac), along_scan_deg=q3(deg), distance_km=[float(x) for x in np.percentile(tot, (50, 90))], rms_dk=float(np.sqrt(np.mean(dk_ ** 2))), rms_di=float(np.sqrt(np.mean(di_ ** 2))))
    print('%-15s n %d: true place lies %.1f km (scatter %.1f) further along the flight direction; along the scan %.1f km (scatter %.1f) = %.2f deg (scatter %.2f) towards higher sample numbers; distance median %.0f km, 90 %% %.0f km' % (lab, okf.sum(), *q3(al), *q3(ac), *q3(deg), *np.percentile(tot, (50, 90))))
json.dump(dict(km=km, global_fits=res, stretches=seg, n=len(W)), open(os.path.join(HERE, 'pointing.json'), 'w'), indent=1)
