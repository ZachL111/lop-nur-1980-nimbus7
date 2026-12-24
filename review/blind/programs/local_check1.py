"""Patch 1: how far does the position change if only the two clearly matched whole-orbit terrain windows nearest to it are used, instead of the pooled fit?
Also collects the pooled fits with smaller radii (stack_1_350/500/700.json, made with: stack_offsets.py 1 <km>) and the limb roll at the patch.  Out: local_check1.json"""
import os, sys, json
import numpy as np
from scipy.optimize import fsolve
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from geo import Geo
import orbit as O
from stack_offsets import partial
J = lambda f: json.load(open(os.path.join(HERE, f + '.json')))
G = Geo(); P = J('positions')['1']; i, k = 3048, 22; A0 = float(G.A_true[i, k]); W = J('terrain_windows'); near = []
for r in W:
    t = r['true']
    if not (np.isfinite(t['dk']) and t['r2'] > .35 and t['sk'] < .35 and t['si'] < .45): continue
    a, b, c, e = map(np.radians, (r['lat'], r['lon'], P['file'][0], P['file'][1])); km = 6371 * np.arccos(np.clip(np.sin(a) * np.sin(c) + np.cos(a) * np.cos(c) * np.cos(b - e), -1, 1))
    if km < 500: near.append((km, r))
near.sort(key=lambda x: x[0]); y, S, X = [], [], []; out = dict(windows=[])
for km, r in near:
    t = r['true']; Jw = np.squeeze(partial(G, r['i0'] + r['ns'] / 2., r['k0'] + r['nk'] / 2.)[0]); y += [t['dk'], t['di']]; S += [np.hypot(t['sk'], .12), np.hypot(t['si'], .12)]; X += [Jw[0], Jw[1]]
    out['windows'].append(dict(km=float(km), scans=[r['i0'] + 1, r['i0'] + r['ns']], samples=[r['k0'] + 1, r['k0'] + r['nk']], lat=r['lat'], lon=r['lon'], dk=t['dk'], sk=t['sk'], di=t['di'], si=t['si'], r2=t['r2'])); print('window %.0f km away, scans %d-%d samples %d-%d, centre %.1f %.1f: dk %.2f+-%.2f di %.2f+-%.2f R2 %.2f' % (km, *out['windows'][-1]['scans'], *out['windows'][-1]['samples'], r['lat'], r['lon'], t['dk'], t['sk'], t['di'], t['si'], t['r2']))
# roll, pitch with yaw held at 0.18 +- 0.10
y, S, X = np.array(y + [.182]), np.array(S + [.10]), np.array(X + [[0, 0, 1.]]); C = np.linalg.inv((X / S[:, None] ** 2).T @ X); p = C @ (X / S[:, None] ** 2).T @ y; out['pointing'] = dict(zip(('roll', 'pitch', 'yaw'), zip(p.tolist(), np.sqrt(np.diag(C)).tolist()))); print('pointing from these windows: roll %.3f pitch %.3f yaw %.3f (errors %.3f %.3f %.3f)' % (*p, *np.sqrt(np.diag(C))), '| used: roll %.3f pitch %.3f yaw %.3f' % tuple(P['pointing'][x][0] for x in ('roll', 'pitch', 'yaw')))
out['coldest'] = {}
for h in (0, 10): la, lo = G.pos(float(i), A0, h=float(h), mode='file', roll=p[0], pitch=p[1], yaw=p[2]); out['coldest'][str(h)] = [float(la), float(lo)]
e, n = O.enu_km(*out['coldest']['10'], *P['coldest']['10']); out['shift_from_used'] = [float(e), float(n)]; print('coldest sample at 10 km: %.2f N %.2f E ; that is %.0f km east, %.0f km north of the position used' % (*out['coldest']['10'], e, n))
out['pooled_radius'] = {}
for f, d in (('stack_1_350', 350), ('stack_1_500', 500), ('stack_1_700', 700), ('stack_1', 1000)):
    s = J(f); out['pooled_radius'][str(d)] = dict(windows=s['windows'], evidence=s['true']['evidence'], east=s['file']['east'], north=s['file']['north']); print('pooled, within %4d km: %3d windows, log-evidence %.1f, file must move %.0f+-%.0f km east, %.0f+-%.0f km north' % (d, s['windows'], s['true']['evidence'], *s['file']['east'], *s['file']['north']))
L = J('limb_roll'); out['limb_roll'] = dict(both=L['patches']['1']['limb_both'], err=L['calibration']['both'][1], pooled=L['patches']['1']['stack']['roll'][0]); print('roll at the patch: limbs %.3f+-%.3f, pooled terrain %.3f' % tuple(out['limb_roll'].values())); json.dump(out, open(os.path.join(HERE, 'local_check1.json'), 'w'), indent=1)
