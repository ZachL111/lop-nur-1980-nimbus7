import sys, time; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, geom, orbit as O
F = tape.files(); np.set_printoptions(linewidth=220, precision=3, suppress=True)
for f in (F[0], F[20], F[60], F[77], F[120], F[140]):
    o = tape.read(f); la = o['glat'][:, 46]; up = np.gradient(np.nan_to_num(la)) > 0; s = np.where((la > 18) & (la < 64) & up)[0]
    ok = np.isfinite(o['glat'][:, 40]) & np.append(True, np.diff(o['tq']) > 0) & (np.arange(len(o['tq'])) < len(o['tq']) - 15); sel = np.where(ok)[0][::12]
    x, m, r, t = geom.fit_orbit(o, sel); print(o['orbit'], '  whole orbit: a %.1f e %.4f inc %.3f lam %.4f c0 %.3f step %.4f yaw %.3f pitch %.3f' % (x[0], np.hypot(x[1], x[2]), np.degrees(x[3]), np.degrees(x[5]), np.degrees(x[6]), x[7], np.degrees(x[8]), np.degrees(x[9])), 'median %.2f rms %.2f km' % (m, r))
    g = np.arange(3, 90); A = np.broadcast_to(g * 4.0, (len(s), len(g))); y, z = geom.pos(x, t[s], A); y2, z2 = geom.pos(x, t[s], A + .5); e, n = O.enu_km(o['glat'][s][:, g], o['glon'][s][:, g], y, z); ex, nx = O.enu_km(y2, z2, y, z); L = np.hypot(ex, nx); al = (e * ex + n * nx) / L; ac = (-e * nx + n * ex) / L
    print('   region: along-scan error km by group', np.nanmedian(al, 0)[::4], '\n           across-scan error km       ', np.nanmedian(ac, 0)[::4], '\n    scatter', np.nanstd(al), np.nanstd(ac))
