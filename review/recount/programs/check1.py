import sys, pickle, collections; sys.path.insert(0, 'indep/work/')
import numpy as np, tape
A = [r for p in range(5) for r in pickle.load(open(tape.WORK + 'cache/terrain/areas_%d.pkl' % p, 'rb'))]; T = [a for a in A if a['trial']]; print('pass x site pairs', len(A), 'seen at <= 72 deg', len(T), 'without wind', sum(a['area'] is None for a in T)); c = collections.Counter(tuple(sorted(set(a['wind'].values()))) for a in T); print(c)
n = np.array([len(a['area']) for a in T if a['area'] is not None]); print('area km2: 5, 50, 95 %', np.percentile(n * 100, [5, 50, 95])); tm = [a['time'] for a in T]; print('image times', min(t.strftime('%H:%M') for t in tm), max(t.strftime('%H:%M') for t in tm)); print(collections.Counter((a['time'].year, a['orbit'] in (9991, 9992)) for a in T))
bad = collections.Counter((k, v) for a in T for k, v in a['wind'].items()); print(bad)
for a in T[:3]: print(a['orbit'], a['site'], a['time'], a['zen'], len(a['area']), a['end'])
