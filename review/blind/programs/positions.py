"""Question 4: where are the clouds really?  Pointing correction near each patch (stack_<n>.json), then the line of sight is cut at heights 0, 6, 8, 10, 12, 14 km.
Patch 2 has almost no usable landmarks: there the roll comes from the steady limb of the Earth, tied to the terrain-based roll elsewhere, and the pitch from the nearest good stretch."""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, hms
from geo import Geo
import orbit as O, cloudtop as CT
o, G, A = CT.o, CT.G, CT.A; D = json.load(open(os.path.join(HERE, 'detect_v2.json'))); cands = [c for c in D['candidates'] if not c['fail']]; cands.sort(key=lambda c: -c['contrast']); out = {}; HT = [0, 6, 8, 10, 12, 14]
PRIOR = json.load(open(os.path.join(HERE, 'pointing_prior.json')))                          # written by pointing2.py: roll, pitch, yaw (value, error) at each patch from the limb and from neighbouring stretches
for n in (1, 2, 3):
    c = cands[n - 1]; mem = np.array(c['members']); i, k = c['scan'], c['sample']; full, c11, t11, s = CT.deficit([tuple(x) for x in mem], CT.PAT[n]['scans'], CT.PAT[n]['samples']); w = full[mem[:, 0], mem[:, 1]]; si, sa = np.average(mem[:, 0], weights=w), np.average(A[mem[:, 0], mem[:, 1]], weights=w); P = PRIOR[str(n)]; rpy = dict(roll=P['roll'][0], pitch=P['pitch'][0], yaw=P['yaw'][0])
    q = dict(scan=i + 1, sample=k + 1, pointing=P, file=[float(o['lat'][i, k]), float(o['lon'][i, k])], angle_true_minus_file=float(A[i, k] - G.A_file[i, k]))
    for lab, (ss, aa) in dict(coldest=(float(i), float(A[i, k])), centre=(float(si), float(sa))).items():
        q[lab] = {}
        for h in HT: la, lo = G.pos(ss, aa, h=float(h), mode='file', **rpy); q[lab][h] = [float(la), float(lo if lo <= 180 else lo - 360)]
        la0, lo0 = G.pos(ss, aa, h=0., mode='file', **rpy); e = {}
        for ax in ('roll', 'pitch', 'yaw'):
            r2 = dict(rpy); r2[ax] += .05; e[ax] = np.array([float(x) for x in O.enu_km(*G.pos(ss, aa, h=0., mode='file', **r2), la0, lo0)]) / .05 * P[ax][1]
        # errors: pointing (roll, pitch, yaw), left-over timing 0.09 sample, position of the centre inside a sample
        r2 = np.array([float(x) for x in O.enu_km(*G.pos(ss, aa + .5, h=0., mode='file', **rpy), la0, lo0)]) / .5; t2 = np.array([float(x) for x in O.enu_km(*G.pos(ss + .5, aa, h=0., mode='file', **rpy), la0, lo0)]) / .5; f = .29 if lab == 'coldest' else .15; C = sum(np.outer(v, v) for v in e.values()) + np.outer(r2, r2) * (f ** 2 + .09 ** 2) + np.outer(t2, t2) * f ** 2; q[lab]['sigma_en'] = [float(np.sqrt(C[0, 0])), float(np.sqrt(C[1, 1])), float(C[0, 1] / np.sqrt(C[0, 0] * C[1, 1]))]
        e10 = O.enu_km(*G.pos(ss, aa, h=10., mode='file', **rpy), la0, lo0); q[lab]['shift_per_km'] = [float(e10[0]) / 10, float(e10[1]) / 10]; en = O.enu_km(la0, lo0, *q['file']); q[lab]['pointing_shift'] = [float(en[0]), float(en[1])]
    out[n] = q; print('patch %d scan %d sample %d: file %.2f, %.2f ; true minus file angle %.2f samples ; pointing roll %.2f+-%.2f pitch %.2f+-%.2f yaw %.2f+-%.2f (%s)' % (n, i + 1, k + 1, *q['file'], q['angle_true_minus_file'], *P['roll'], *P['pitch'], *P['yaw'], P['source']))
    for lab in ('coldest', 'centre'): print('   %-8s ' % lab + ' | '.join('%2d km: %.2f, %.2f' % (h, *q[lab][h]) for h in HT) + ' | error east %.0f north %.0f km (correlation %.2f) | ground position moved %.0f km east %.0f km north against the file | each km of height moves it %.2f km east, %.2f north' % (*q[lab]['sigma_en'], *q[lab]['pointing_shift'], *q[lab]['shift_per_km']))
json.dump(out, open(os.path.join(HERE, 'positions.json'), 'w'), indent=1)
