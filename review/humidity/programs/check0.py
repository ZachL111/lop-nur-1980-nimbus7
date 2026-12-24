import numpy as np, glob, os, collections, csv
D='indep2/input/era5/'
f=sorted(os.listdir(D))
c=collections.Counter(x.split('_')[0] for x in f)
print(c)
s=collections.defaultdict(set)
for x in f:
    if x.endswith('.npy'):
        v,h=x[:-4].split('_'); s[v].add(h)
    else: print('other',x)
allh=sorted(set.union(*s.values()))
print(len(allh), allh[0], allh[-1])
for v in s: print(v,len(s[v]))
hw=s['w'] if 'w' in s else set()
print('w hours',sorted(hw))
a=np.load(D+'t_1980101607.npy',mmap_mode='r'); print(a.shape,a.dtype,a[:,0,0],a[:,-1,0])
b=np.load(D+'z_1980101607.npy',mmap_mode='r'); print(b[:,48,100]/9.80665)
b=np.load(D+'q_1980101607.npy',mmap_mode='r'); print(b[:,48,100])
rows=list(csv.DictReader(open('indep2/input/places.csv')))
print(len(rows), collections.Counter(r['kind'] for r in rows), len(set(r['orbit'] for r in rows)))
print([h for h in allh if h.startswith('19801016')])
import datetime as dt
need=collections.Counter()
for r in rows:
    t=dt.datetime.fromisoformat(r['time_utc'])
    h=(t+dt.timedelta(minutes=30)).replace(minute=0,second=0)
    for v in 'tqz':
        if h.strftime('%Y%m%d%H') not in s[v]: need[(r['kind'],v,h.strftime('%Y%m%d%H'))]+=1
    if r['kind']=='clear':
        m=t-dt.timedelta(seconds=7425/2)
        a0=m.replace(minute=0,second=0); a1=a0+dt.timedelta(hours=1)
        for a in (a0,a1):
            for v in 'uvz':
                if a.strftime('%Y%m%d%H') not in s[v]: need[('clearwind',v,a.strftime('%Y%m%d%H'))]+=1
print('missing',need)
