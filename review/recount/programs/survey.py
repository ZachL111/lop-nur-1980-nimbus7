import sys, json; sys.path.insert(0, 'indep/work/')
import numpy as np, tape
F = tape.files(); part, n = int(sys.argv[1]), int(sys.argv[2])
hms = lambda ms: '%02d:%02d:%02d' % (ms // 3600000, ms % 3600000 // 60000, ms % 60000 / 1000)
for f in F[part::n]:
    o = tape.read(f); d = np.diff(o['tq']); v = np.isfinite(o['glat']).mean(); T = o['tab115'][o['c115']]
    lat = o['glat'][:, 46]; lon = o['glon'][:, 46]
    day = np.where((lat > 25) & (lat < 55) & (np.gradient(np.nan_to_num(lat)) > 0))[0]
    print(o['orbit'], o['year'], o['doy'], hms(o['start_ms']), 'rec', o['n_rec'], o['types'], 'marks', o['marks'], 'bad', o['bad'], 'err', o['taperr'], 'lens', o['lens'], 'scans', len(o['tq']), 'gaps', int((d != 5).sum()), 'neg', int((d < 0).sum()), 'badpos %.3f' % (1 - v), 'flags', len(np.unique(o['flags'])), 'tabsum %.1f' % o['tab115'].sum(), 'c0 %.3f c255 %.3f' % ((o['c115'] == 0).mean(), (o['c115'] == 255).mean()), 'daynadir', (len(day), round(float(lon[day].min()), 1), round(float(lon[day].max()), 1)) if len(day) else None, flush=True)
