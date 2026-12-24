import os,csv,collections
D='indep2/input/'
f=sorted(os.listdir(D+'thir')); o=collections.Counter(int(x.split('_o')[1][:5]) for x in f)
r=list(csv.DictReader(open(D+'places.csv'))); ro=set(int(x['orbit']) for x in r)
print(len(f),len(o),len(ro),'in places not in files',sorted(ro-set(o)),'in files not in places',sorted(set(o)-ro)); print([x for x in f if 'o09992' in x or 'o0999' in x]); print(collections.Counter(x[17:25] for x in f).most_common(3)); print(sorted(set(x[16:23] for x in f)))
import datetime as dt
H=set(x[2:12] for x in os.listdir(D+'era5') if x.startswith('q_'))
for k in ('cloud','clear'):
    n=[0,0,0]
    for x in r:
        if x['kind']!=k: continue
        t=dt.datetime.fromisoformat(x['time_utc']); h=(t+dt.timedelta(minutes=30)).replace(minute=0,second=0); n[0]+=1
        for i,d in ((1,-1),(2,1)): n[i]+= (h+dt.timedelta(hours=d)).strftime('%Y%m%d%H') in H
    print(k,'rows',n[0],'hour before there',n[1],'hour after there',n[2])
print('POI day q hours',sorted(h for h in H if h.startswith('19801016')))
import numpy as np
z=np.load(D+'terrain.npz'); print({k:(z[k].shape,z[k].dtype) for k in z.files}); print(z['lat'][[0,-1]],z['lon'][[0,-1]])
