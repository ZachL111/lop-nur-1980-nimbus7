import sys, json, glob; W='indep2/work/'; sys.path.insert(0, W)
import numpy as np
from era import dist
Z=np.load(W+'part2b_final.npz'); b,ND=Z['b'],Z['ND']; pts=json.load(open(W+'places_true.json')); Zp=np.load(W+'part2b.npz')['Zp']; out={}; C={}
for f in glob.glob(W+'cells_*.npz'):
    z=np.load(f); c={k:z[k] for k in z.files if k not in ('hour','t0')}; m=(c['zt']<3500)&np.isfinite(c['sim'][:,0]); c={k:v[m] for k,v in c.items()}; c['s']=np.where(c['j']<93,-1,1)*c['zen']; c['a']=c['T67']-c['sim'][:,0]-np.interp(c['s'],ND,b[:-1])-b[-1]*(c['sim'][:,0]-240)/10; C[int(f[-9:-4])]=c
# how well does the ring 100-300 km stand for its middle?
D={'all angles':[], 'near 70 degrees':[]}
for i,p in enumerate(pts):
    if p[1] not in C: continue
    c=C[p[1]]; r=dist(p[6],p[7],c['lat'],c['lon']); near=np.abs(c['zen']-Zp[i])<=6; a,q=near&(r<75),near&(r>=100)&(r<=300)
    if a.sum()>=1 and q.sum()>=5:
        D['all angles'].append((p[1],c['a'][a].mean(),c['a'][q].mean()))
        if 65<=Zp[i]<=74: D['near 70 degrees'].append((p[1],c['a'][a].mean(),c['a'][q].mean()))
for k,v in D.items():
    v=np.array(v); u=np.unique(v[:,0]); d=np.array([(v[v[:,0]==o,1]-v[v[:,0]==o,2]).mean() for o in u]); d1=v[:,1]-v[:,2]; out['middle minus ring '+k]=dict(n=len(v),passes=len(u),sd=float(d1.std()),corr=float(np.corrcoef(v[:,1],v[:,2])[0,1])); print(k,'middle minus ring: n %d, sd %.2f K, correlation %.2f'%(len(v),d1.std(),np.corrcoef(v[:,1],v[:,2])[0,1]))
# share of clouds with a clear 6.7 um dip among those as dry as the point
t=np.load(W+'tops.npz'); M0=np.load(W+'M_levels.npy')[:484]; th,hi,lim=59.504361115216575,68.22195527829832,73.76349993898634
for lab,m in (('dip of 3 K or more',t['dip']<=-3),('dip of 5 K or more',t['dip']<=-5)): out[lab]=dict(n=int(m.sum()),as_dry=int((M0[m]<=th).sum()),share=float((M0[m]<=th).mean()),share_highest=float((M0[m]<=hi).mean()),p20=float(np.percentile(M0[m],20))); print(lab,out[lab])
# spread of the anomaly inside this pass within 600 km
c=C[9992]; r=dist(40.214,91.693,c['lat'],c['lon']); m=r<600; out['this pass within 600 km']=dict(n=int(m.sum()),min=float(c['a'][m].min()),max=float(c['a'][m].max()),sd=float(c['a'][m].std())); print(out['this pass within 600 km'])
json.dump(out,open(W+'extra.json','w'),indent=1)
