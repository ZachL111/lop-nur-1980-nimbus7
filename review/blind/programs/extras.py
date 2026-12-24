"""Remaining numbers: noise and striping of both channels; what 6.7 um signal each patch would give for tops at several heights against what is seen; limb check of the channel offset; coast hits."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cloudtop as CT
from footprint import average, R11, R67, Tb67, Tb11
o, G, A, W0, T11, T67 = CT.o, CT.G, CT.A, CT.W0, CT.T11, CT.T67; C2 = json.load(open(os.path.join(HERE, 'channels3.json')))['c67']; out = {}
# striping: each scan against the mean of its neighbours, median over the scan (row offset) and sample scatter after taking it out, in quiet places
for lab, T, lo, hi in (('11.5', T11, 40, 330), ('6.7', T67, 20, 165)):
    d = T[1:-1] - .5 * (T[:-2] + T[2:]); d = d[:, lo:hi]; quiet = (np.abs(np.diff(T[1:-1], axis=1))[:, lo:hi] < (1. if lab == '11.5' else .8)); d = np.where(quiet, d, np.nan); n = np.isfinite(d).sum(1); row = np.where(n > 40, np.nanmean(d, 1), np.nan) / np.sqrt(1.5); px = (d - np.nanmean(d, 1)[:, None]) / np.sqrt(1.5); f = lambda x: float((np.nanpercentile(x, 84) - np.nanpercentile(x, 16)) / 2)
    out['noise ' + lab] = dict(row=f(row), sample=f(px)); print('%s um: line-to-line offset %.2f K, sample-to-sample %.2f K (one standard deviation, quiet scenes)' % (lab, f(row), f(px)))
# limb check of the channel offset: 6.7 um limb and 11.5 um limb should give the same angle apart from the limb being higher in 6.7 um
z = np.load(os.path.join(HERE, 'angles.npz')); d = z['limbL'] - z['limb67']; out['limb channel offset'] = [float(np.nanmedian(d)), float((np.nanpercentile(d, 84) - np.nanpercentile(d, 16)) / 2)]; print('leading limb: 11.5 minus 6.7 um angle (6.7 without offset) %.2f +- %.2f samples; image matching gives %.2f' % (*out['limb channel offset'], C2))
# expected 6.7 um signal
D = json.load(open(os.path.join(HERE, 'detect_v2.json'))); cands = [c for c in D['candidates'] if not c['fail']]; cands.sort(key=lambda c: -c['contrast']); two = json.load(open(os.path.join(HERE, 'cloudtop.json')))
for n, P in CT.PAT.items():
    mem = [tuple(x) for x in cands[P['cand']]['members']]; full, c11, t11, s = CT.deficit(mem, P['scans'], P['samples']); i0, i1, j0, j1 = *P['i'], *P['j']; b, e, c67, sc, E, y, clear = CT.fit_beta(full, i0, i1, j0, j1, C2); a, c = np.unravel_index(E.argmax(), E.shape); zen = two[str(n)]['zenith']; obs = float(np.average(Tb67(y) - Tb67(clear), weights=E ** 2)); res = Tb67(y) - Tb67(clear); err = float(np.std(res[E < .02 * E.max()]) * np.sqrt(3 * (E ** 4).sum()) / (E ** 2).sum()); q = {}
    for at in 'mbfa':
        b_, tc, fac, cl = CT.expected(at, zen, c67, c11, np.array([4., 5., 6., 7., 8., 10., 12.])); q[at] = [float(np.average(Tb67(np.maximum(clear - x * E, 1e-3)) - Tb67(clear), weights=E ** 2)) for x in b_]
    out['patch %d' % n] = dict(seen=obs, seen_err=err, expected=q, heights=[4, 5, 6, 7, 8, 10, 12], fill=float(E.max() / (c11 - R11(two[str(n)]['tmin'])))); print('patch %d: 6.7 um change seen %.2f +- %.2f K (weighted over the patch, 6.7 um samples filled up to %.0f %%); expected for tops at 4,5,6,7,8,10,12 km:' % (n, obs, err, 100 * out['patch %d' % n]['fill']), {CT.NAMES[k]: [round(x, 2) for x in v] for k, v in q.items()})
json.dump(out, open(os.path.join(HERE, 'extras.json'), 'w'), indent=1)
