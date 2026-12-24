import sys; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G, patches as P, run as RN
s, A = RN.stack('terrain', 'near'); tab = np.load(tape.WORK + 'cache/reg/reg_09923.npz')['tab115']; cnt = lambda T: np.interp(T, tab[3:255], np.arange(3, 255.)); rows = []
for y in (1979, 1980, 1981):
    st = {o: s[o] for o in s if s[o]['year'] == y and o != 9923}; U, sh, cl = P.usual(st, {o: st[o]['D'] for o in st})
    for o in [q for q in s if s[q]['year'] == y]:
        T = s[o]['T']; m = np.isfinite(T) & (s[o]['D'] < 10); 
        # robust slope of radiance count against the usual clear count: medians in bins of the usual value
        u, t = cnt(U[m]), cnt(T[m]); b = [(q, np.percentile(t[np.abs(u - q) < 5], 70)) for q in range(90, 176, 8) if (np.abs(u - q) < 5).sum() > 150]
        if len(b) >= 3: b = np.array(b); p = np.polyfit(b[:, 0], b[:, 1], 1); rows.append((o, y, p[0], np.polyval(p, 130) / 130, len(b)))
        else: rows.append((o, y, np.nan, np.nan, len(b)))
R = np.array(rows); k = np.isfinite(R[:, 2]); print('slope of counts against usual: median %.2f, 5-95 %% %s ; ratio at count 130: median %.2f, 5-95 %% %s' % (np.median(R[k, 2]), np.percentile(R[k, 2], [5, 95]).round(2), np.median(R[k, 3]), np.percentile(R[k, 3], [5, 95]).round(2))); q = R[np.argsort(R[:, 3])]; print('lowest ratio', [(int(a[0]), round(a[2], 2), round(a[3], 2)) for a in q[:8]]); q = R[np.argsort(R[:, 2])]; print('lowest slope', [(int(a[0]), round(a[2], 2), round(a[3], 2)) for a in q[:8]]); print('highest ratio', [(int(a[0]), round(a[2], 2), round(a[3], 2)) for a in R[k][np.argsort(-R[k, 3])][:5]])
