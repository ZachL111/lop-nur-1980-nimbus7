import sys, time; sys.path.insert(0, 'indep/work/')
import numpy as np, glob, tape
z = np.load(tape.INP + 'terrain.npz'); print({k: (z[k].shape, z[k].dtype) for k in z.files}); print(z['lat'][:3], z['lat'][-3:], z['lon'][:3], z['lon'][-3:], z['z'].min(), z['z'].max(), z['lake'].mean())
import collections
E = sorted(glob.glob(tape.INP + 'era5/*.npy')); print(len(E)); c = collections.Counter(e.split('/')[-1][:1] for e in E); print(c)
T = sorted(set(e.split('_')[-1][:-4] for e in E)); print(len(T)); 
have = {v: set(e.split('_')[-1][:-4] for e in E if e.split('/')[-1][0] == v) for v in 'uvz'}; print({v: len(have[v]) for v in have}, 'missing in some', [t for t in T if not all(t in have[v] for v in 'uvz')])
hrs = collections.Counter(t[-2:] for t in T); print(hrs); a = np.load(E[0]); print(a.shape, a.dtype)
z0 = np.load(tape.INP + 'era5/z_%s.npy' % T[0]); print('z levels mean height', (z0.mean((1, 2)) / 9.80665).round(0))
