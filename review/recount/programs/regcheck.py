"""How far is each registered pass displaced against the usual clear map of its month (which is the mean of all passes)?  tag as argument"""
import sys, pickle, os; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, grid as G
tag = sys.argv[1]; U = pickle.load(open(tape.WORK + 'cache/main.pkl', 'rb'))[3]; out = []
for f in sorted(os.listdir(tape.WORK + 'cache/' + tag)):
    if not f.startswith('g_'): continue
    z = np.load(tape.WORK + 'cache/%s/%s' % (tag, f)); o = int(f[2:7]); y = int(z['year']); u = U['U'][y]; T = z['near']; gy, gx = np.gradient(u, 10.); s = U['shift'].get(o, 0.); d = T - u - s; m = np.isfinite(d) & (np.abs(d + 3) < 9) & G.CORE & np.isfinite(gx) & (z['zen'] < 65)
    if m.sum() < 1500: continue
    X = np.stack([np.ones(m.sum()), G.XC[m] / 1000, G.YC[m] / 1000, (u[m] - 290) / 10, (G.XC[m] / 1000) ** 2, (G.YC[m] / 1000) ** 2, G.H[m], -gx[m], -gy[m]], 1); w = np.ones(len(X)); yv = d[m]
    for _ in range(5): c = np.linalg.solve((X * w[:, None]).T @ X, (X * w[:, None]).T @ yv); r = yv - X @ c; w = 1 / (1 + (r / 3) ** 2)
    out.append((o, c[-2], c[-1], m.sum()))
o = np.array(out); print(tag, 'passes', len(o), 'east-west: median %.1f km, 16-84 %% %s ; north-south: median %.1f, 16-84 %% %s ; largest' % (np.median(o[:, 1]), np.percentile(o[:, 1], [16, 84]).round(1), np.median(o[:, 2]), np.percentile(o[:, 2], [16, 84]).round(1)), [(int(a[0]), round(a[1], 1), round(a[2], 1)) for a in o[np.argsort(-np.hypot(o[:, 1], o[:, 2]))][:6]])
