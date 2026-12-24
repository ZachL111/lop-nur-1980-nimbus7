import sys, os; sys.path.insert(0, 'indep/work/')
import numpy as np, tape, warnings; warnings.simplefilter('ignore')
tot = 0
for f in sorted(os.listdir(tape.WORK + 'cache/reg')):
    if not f.endswith('.npz'): continue
    z = np.load(tape.WORK + 'cache/reg/' + f); c = z['c115'].astype(int); T = z['tab115'][c].copy(); bad = (c < 3) | (c == 255); T[bad] = np.nan; tt = z['tt']; I = T[:, 25:343]; mid = (I[:-2] + I[2:]) / 2; d = np.nanmedian(np.abs(I[1:-1] - mid), 1); reg = (np.diff(tt)[1:] < 1.4) & (np.diff(tt)[:-1] < 1.4); odd = np.where((d > 7) & reg)[0] + 1; miss = bad[:, 25:343].mean(1); ms = np.where(miss > .05)[0]; g = np.where(np.diff(tt) > 1.4)[0]
    # single-sample spikes against both neighbours in the line and both lines
    J = I[1:-1, 1:-1]; nb = np.stack([I[1:-1, :-2], I[1:-1, 2:], I[:-2, 1:-1], I[2:, 1:-1]]); sp = (np.abs(J - nb) > 40).all(0); 
    if len(odd) or len(ms) or len(g) or sp.sum() > 3: print(f[4:9], 'scans', len(tt), 'typical line difference %.1f' % np.nanmedian(d), 'odd lines', [(int(i), round(float(d[i - 1]), 1)) for i in odd][:12], 'lines with >5 %% missing %d' % len(ms), [int(m) for m in ms[:8]], 'time gaps', [(int(i), round(float(np.diff(tt)[i]), 2)) for i in g][:8], len(g), 'spikes', int(sp.sum()))
