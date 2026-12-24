import sys, time; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, geom, orbit as O
F = tape.files(); np.set_printoptions(linewidth=220, precision=3, suppress=True)
o = tape.read(F[0]); print('table 11.5:', [(c, round(float(o['tab115'][c]), 1)) for c in (0, 1, 2, 3, 5, 8, 10, 13, 20, 40, 80, 120, 160, 200, 254, 255)])
# where are the anchors? second difference of the longitude along the scan
for f in (F[0], F[60], F[120]):
    o = tape.read(f); la = o['glat'][:, 46]; up = np.gradient(np.nan_to_num(la)) > 0; s = np.where((la > 18) & (la < 64) & up)[0]
    d2 = np.abs(np.diff(o['glon'][s], 2, axis=1)); print(o['orbit'], len(s), s[0], s[-1], 'mean |2nd diff| of lon by group:', np.nanmean(d2, 0)[:24] * 128)
    q, phi, fr, n = geom.phases(o['c115'], o['tq']); print('  q seq', q[s[100:124]], 'phi', phi[s[100:124]] - np.round(np.median(phi[s])), 'match', (fr[s] == 1).mean(), 'phi range in region', np.percentile(phi[s], [0, 5, 50, 95, 100]))
    t0 = time.time(); sel = np.arange(s[0] - 0, s[-1], 8); x, m, r, t = geom.fit_orbit(o, sel); print('  local fit: a %.1f e %.4f inc %.3f lam %.4f c0 %.3f step %.4f yaw %.3f pitch %.3f' % (x[0], np.hypot(x[1], x[2]), np.degrees(x[3]), np.degrees(x[5]), np.degrees(x[6]), x[7], np.degrees(x[8]), np.degrees(x[9])), 'median %.2f rms %.2f km' % (m, r), 'time %.1f' % (time.time() - t0))
    ok = np.isfinite(o['glat'][:, 40]) & np.append(True, np.diff(o['tq']) > 0) & (np.arange(len(o['tq'])) < len(o['tq']) - 15); sel = np.where(ok)[0][::20]; t0 = time.time(); x, m, r, t = geom.fit_orbit(o, sel); print('  whole orbit: a %.1f e %.4f inc %.3f lam %.4f c0 %.3f step %.4f yaw %.3f pitch %.3f' % (x[0], np.hypot(x[1], x[2]), np.degrees(x[3]), np.degrees(x[5]), np.degrees(x[6]), x[7], np.degrees(x[8]), np.degrees(x[9])), 'median %.2f rms %.2f km' % (m, r), 'time %.1f' % (time.time() - t0))
