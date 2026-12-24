"""Pointing at each of the three patches: value and error of roll, pitch, yaw (degrees), from
 (1) pooled terrain/shoreline fits within 1000 km (stack_<n>.json) and (2) the Earth's limb, which gives the roll at every scan, tied to the terrain-based roll stretch by stretch.
Out: pointing_prior.json (used by positions.py), limb_roll.json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import DTH
from geo import Geo
import orbit as O
G = Geo(); z = np.load(os.path.join(HERE, 'angles.npz')); L, T = z['limbL'], z['limbT']
S = np.arange(0, 4860, 4)
def edge(side):
    """angle (file samples) where the line of sight just touches the ellipsoid, file attitude"""
    a = np.full(len(S), 184. + side * 120); b = np.full(len(S), 184. + side * 200)
    for _ in range(30):
        m = .5 * (a + b); la, _lo = G.pos(S.astype(float), m, mode='file'); hit = np.isfinite(la); a = np.where(hit, m, a); b = np.where(hit, b, m)
    return .5 * (a + b)
dL, dT = L[S] - edge(-1), T[S] - edge(1); roll = -(dL + dT) / 2 * DTH; wide = (dT - dL) / 2                                    # roll and excess half width
med = lambda x, n: np.array([np.nanmedian(x[max(0, i - n):i + n + 1]) for i in range(len(x))]); rs, ws = med(roll, 8), med(wide, 8); lead, trail = -med(dL, 8), -med(dT, 8)
wtyp = np.nanmedian(wide); rollL = (lead - wtyp) * DTH; rollT = (trail + wtyp) * DTH                                      # roll from one side only, with the usual limb height
P = json.load(open(os.path.join(HERE, 'pointing.json')))['stretches']; rows = []
print('excess half width of the Earth: median %.2f samples = limb %.0f km above the ellipsoid' % (wtyp, wtyp * np.radians(DTH) * np.sqrt(7325 ** 2 - 6371 ** 2)))
print('stretch, roll from terrain, roll from both limbs, from the leading limb, from the trailing limb')
for p in P:
    s = (S >= p['scans'][0]) & (S < p['scans'][1]); q = [float(np.nanmedian(x[s])) for x in (roll, rollL[:], rollT[:])]; rows.append([*p['scans'], p['roll'][0], p['roll'][1], *q]); print('  %d-%d  %.3f+-%.3f   %.3f  %.3f  %.3f' % tuple(rows[-1]))
R = np.array(rows); good = R[:, 3] < .1; cal = {}
for lab, c in (('both', 4), ('leading', 5), ('trailing', 6)): d = R[good, 2] - R[good, c]; cal[lab] = [float(np.median(d)), float(np.std(d))]; print('terrain roll minus limb roll (%s): median %.3f, scatter %.3f deg, %d stretches' % (lab, *cal[lab], good.sum()))
at = lambda i, arr: float(np.nanmedian(arr[np.abs(S - i) <= 20])); out = {}
for n, i in ((1, 3048), (2, 4341), (3, 2950)):
    f = os.path.join(HERE, 'stack_%d.json' % n); st = json.load(open(f))['true'] if os.path.exists(f) else None; lb, ll, lt = at(i, roll) + cal['both'][0], at(i, rollL) + cal['leading'][0], at(i, rollT) + cal['trailing'][0]
    print('patch %d: limb roll (tied to terrain) both %.3f, leading only %.3f, trailing only %.3f' % (n, lb, ll, lt), '| pooled terrain:', {k: [round(v, 3) for v in st[k]] for k in ('roll', 'pitch', 'yaw')} | dict(worthless=st['worthless'], evidence=round(st['evidence'], 1)) if st else 'not ready'); out[n] = dict(limb_both=lb, limb_leading=ll, limb_trailing=lt, stack=st and {k: st[k] for k in ('roll', 'pitch', 'yaw', 'worthless', 'evidence')})
json.dump(dict(calibration=cal, patches=out, wide=float(wtyp), stretches=rows), open(os.path.join(HERE, 'limb_roll.json'), 'w'), indent=1); np.savez(os.path.join(HERE, 'limb_roll.npz'), S=S, roll=roll, lead=rollL, trail=rollT)
# final values used for the positions. Errors are floors chosen to be wider than the formal ones: 0.04-0.05 deg in roll, because limb and terrain differ by about that much;
# pitch and yaw as pooled (patch 1: +-0.10 because the nearest windows ask for 0.6 scan less than the pooled fit).
st1, st3 = out[1]['stack'], out[3]['stack']; near = [r for r in P if r['scans'][0] in (4000, 4420)]; pm = float(np.mean([r['pitch'][0] for r in near]))
def comb(a, ea, b, eb): w1, w2 = 1 / ea ** 2, 1 / eb ** 2; return (a * w1 + b * w2) / (w1 + w2)
prior = {'1': dict(roll=[comb(st1['roll'][0], max(st1['roll'][1], .03), out[1]['limb_both'], cal['both'][1]), .05], pitch=[st1['pitch'][0], .10], yaw=[st1['yaw'][0], .10], source='pooled terrain and shorelines within 1000 km (98 windows), limb roll'),
         '2': dict(roll=[out[2]['limb_leading'], cal['leading'][1] + .01], pitch=[pm, .10], yaw=[.19, .10], source='no usable landmarks within 1000 km: roll from the leading limb, pitch from scans 4001-4125 and 4421-4540, yaw whole orbit'),
         '3': dict(roll=[comb(st3['roll'][0], max(st3['roll'][1], .03), out[3]['limb_both'], cal['both'][1]), .04], pitch=[st3['pitch'][0], .04], yaw=[st3['yaw'][0], .05], source='pooled terrain and shorelines within 1000 km (393 windows), limb roll')}
json.dump(prior, open(os.path.join(HERE, 'pointing_prior.json'), 'w'), indent=1); print(json.dumps(prior, indent=0))
