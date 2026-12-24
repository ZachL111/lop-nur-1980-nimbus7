"""Question 5: the scene within 500 km of each of the three patches, in both channels, with numbers; and data problems there."""
import os, sys, json
import numpy as np
from scipy import ndimage as ni
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from common import scene, unit, RE, DTH, hms
from geo import Geo
from dem import Dem
import orbit as O, expect as EX
o = scene(); G = Geo(); A = G.A_true; W = G.A67(); T11, T67 = o['T11'].astype(float), o['T67'].astype(float); PRI = json.load(open(os.path.join(HERE, 'pointing_prior.json'))); POS = json.load(open(os.path.join(HERE, 'positions.json'))); PATCH = {1: (3048, 22), 2: (4341, 276), 3: (2950, 255)}; out = {}
card = lambda e, n: ['N', 'NE', 'E', 'SE', 'S', 'SW', 'W', 'NW'][int(np.round(np.degrees(np.arctan2(e, n)) / 45)) % 8]
for n, (i, k) in PATCH.items():
    P = PRI[str(n)]; rpy = {x: P[x][0] for x in ('roll', 'pitch', 'yaw')}; la0, lo0 = POS[str(n)]['coldest']['0']; X = EX.expected(o, G, i, k, rpy, la0, lo0, res='f' if n == 2 else 'h', simple=n == 2); i0, i1, k0, k1 = X['i0'], X['i1'], X['k0'], X['k1']; S = np.arange(i0, i1)
    t, res, r, e, nn, la, lo, z = (X[x] for x in ('T', 'dif', 'r', 'e', 'n', 'lat', 'lon', 'z')); la6, lo6 = G.pos(S[:, None].astype(float), W[S], h=0., mode='file', **rpy); e6, n6 = O.enu_km(la6, lo6, la0, lo0); r6 = np.hypot(e6, n6); w = T67[S]; ok = (r < 500) & np.isfinite(t); q = {}
    ar = np.load(os.path.join(HERE, 'detect_v2_maps.npz'))['area'][S][:, k0:k1]; wq = lambda v, a, p: np.interp(np.array(p) / 100, np.cumsum(a[np.argsort(v)]) / a.sum(), np.sort(v))
    q['T11_percentiles_5_25_50_75_95'] = [float(x) for x in wq(t[ok], ar[ok], (5, 25, 50, 75, 95))]; q['area_seen_share'] = float(ar[ok].sum() / (np.pi * 500 ** 2)); q['terrain_5_50_95'] = [float(x) for x in np.percentile(z[ok], (5, 50, 95))]; q['clear_fit'] = dict(X['coef'], scatter=X['scatter'], day=X['day']); s = X['scatter']; c = [np.nan, X['coef']['per_km']]
    cold = ok & (res < -13); q['share_13K_below_expected'] = float(ar[cold].sum() / ar[ok].sum()); q['share_30K_below_expected'] = float(ar[ok & (res < -30)].sum() / ar[ok].sum()); q['share_between_4_and_13'] = float(ar[ok & (res < -4) & (res >= -13)].sum() / ar[ok].sum())
    lab, m = ni.label(cold, np.ones((3, 3))); L = []
    for a in range(1, m + 1):
        u = lab == a; b = np.unravel_index(np.where(u, t, 999).argmin(), t.shape); L.append(dict(n=int(u.sum()), tmin=float(t[b]), below=float(res[b]), dist=float(r[u].min()), dist_cold=float(r[b]), dir=card(e[b], nn[b]), scan=int(S[b[0]] + 1), sample=int(b[1] + k0 + 1), lat=float(la[b]), lon=float((lo[b] + 180) % 360 - 180), z=float(z[b]), area=float(ar[u].sum())))
    L.sort(key=lambda x: x['dist']); own = [x for x in L if x['dist'] < 25]; oth = [x for x in L if x['dist'] >= 25]; q['own'] = own; big = [x for x in oth if x['n'] >= 4]; q['others'] = big[:14]; q['small_within_250km'] = [x for x in oth if x['n'] < 4 and x['dist'] < 250]; q['n_other'] = len(oth); q['n_other_ge4'] = len(big); np.savez(os.path.join(HERE, 'tmp/expect_%d.npz' % n), T=t, pred=X['pred'], dif=res, e=e, n=nn, r=r, z=z, i0=i0, k0=k0)
    # by distance ring
    q['rings'] = [[a, b, *[float(x) for x in np.percentile(t[(r >= a) & (r < b) & ok], (5, 50, 95))], *[float(x) for x in np.nanpercentile(w[(r6 >= a) & (r6 < b)], (5, 50, 95))]] for a, b in ((60, 100), (100, 200), (200, 300), (300, 400), (400, 500))]
    ok6 = (r6 < 500) & np.isfinite(w); q['T67_5_50_95'] = [float(x) for x in np.percentile(w[ok6], (5, 50, 95))]; az = np.degrees(np.arctan2(e6, n6)) % 360; q['T67_sectors'] = {}
    for c_, m0 in (('N', 0), ('E', 90), ('S', 180), ('W', 270)):
        u = ok6 & (r6 > 100) & (np.abs((az - m0 + 180) % 360 - 180) <= 45); q['T67_sectors'][c_] = float(np.median(w[u])) if u.sum() > 20 else None
    # how far to the edge of the usable scan; data problems
    q['edge'] = dict(samples_used=[k0 + 1, k1]); fl = o['flags'][S]; near = np.abs(S - i) <= 62; q['data'] = dict(flags={('%04x' % v): int((fl[near] == v).sum()) for v in np.unique(fl[near])}, bad_position_scans=[int(b + 1) for b in np.array([412, 924, 1436, 1948, 2460, 2972, 3484, 3996, 4367]) if abs(b - i) <= 62], copies_in_patch=[], fill_first_samples=int(o['fill'][S][near].sum()))
    D = json.load(open(os.path.join(HERE, 'detect_v2.json'))); cc = [c_ for c_ in D['candidates'] if not c_['fail']]; cc.sort(key=lambda c_: -c_['contrast']); q['data']['copies_in_patch'] = [[int(a) + 1, int(b) + 1] for a, b in cc[n - 1]['members'] if (b - o['q'][a] - 1) % 34 == 0]; out[n] = q
    print('== patch %d: %.0f %% of the 500 km circle seen ; 11.5 um 5/25/50/75/95 %%: %s K ; terrain 5/50/95 %%: %s m' % (n, 100 * q['area_seen_share'], ' '.join('%.0f' % x for x in q['T11_percentiles_5_25_50_75_95']), ' '.join('%.0f' % x for x in q['terrain_5_50_95'])))
    print('   expected clear temperature falls %.1f K per km of height, scatter of clear samples %.1f K ; area more than 13 K below it: %.1f %%, more than 30 K: %.1f %%, 4-13 K: %.1f %%' % (-c[1], s, 100 * q['share_13K_below_expected'], 100 * q['share_30K_below_expected'], 100 * q['share_between_4_and_13']))
    print('   rings (km): ' + ' ; '.join('%d-%d: 11.5 %.0f/%.0f/%.0f, 6.7 %.0f/%.0f/%.0f' % tuple(x) for x in q['rings'])); print('   6.7 um 5/50/95 %%: %s ; by side %s' % (' '.join('%.0f' % x for x in q['T67_5_50_95']), {a: (round(b, 1) if b else None) for a, b in q['T67_sectors'].items()}))
    print('   own component(s):', [(x['n'], round(x['tmin'], 1), round(x['below'], 1)) for x in own]); print('   other cold groups of 4+ samples: %d (all sizes %d)' % (len(big), len(oth)))
    for x in big[:10]: print('      %4d samples, coldest %.0f K (%.0f below expected), nearest edge %.0f km, coldest point %.0f km %s, scan %d sample %d, %.1fN %.1fE, ground %.0f m' % (x['n'], x['tmin'], x['below'], x['dist'], x['dist_cold'], x['dir'], x['scan'], x['sample'], x['lat'], x['lon'], x['z']))
    print('   groups of 1-3 samples within 250 km:', [(x['n'], round(x['tmin']), round(x['below']), round(x['dist']), x['dir'], x['scan'], x['sample'], round(x['z'])) for x in q['small_within_250km']][:12])
    print('   data:', q['data'], q['edge'])
json.dump(out, open(os.path.join(HERE, 'surroundings.json'), 'w'), indent=1, default=lambda v: v.item())
