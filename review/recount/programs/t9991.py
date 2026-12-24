import sys; sys.path.insert(0, 'indep/work/')
import numpy as np, tape
for n in ('o09991', 'o15050', 'o04740', 'o04961', 'o05031', 'o05086'):
    f = [x for x in tape.files() if n in x][0]; o = tape.read(f); la, lo = o['glat'], o['glon']; core = (la > 33) & (la < 49) & (lo > 72) & (lo < 114); hms = lambda ms: '%02d:%02d:%02d' % (ms // 3600000, ms % 3600000 // 60000, ms % 60000 / 1000); i = np.where(core.any(1))[0]; mid = la[:, 46]
    print(n, 'start', hms(o['start_ms']), 'last scan', hms(o['t_ms'][-20]), 'nadir lat of last scans', mid[-20], o['glon'][-20, 46], 'core samples', int(core.sum()), 'in scans', (i.min(), i.max(), hms(o['t_ms'][i.min()]), hms(o['t_ms'][i.max()]), 'nadir lat', mid[i.min()], mid[i.max()]) if len(i) else None)
