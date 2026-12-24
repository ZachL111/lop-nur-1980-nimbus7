"""Second, separately written calculation of part 1 (brute force, no shared selection code) and variants of the free choices."""
import json, csv, datetime as dt, numpy as np, sys
W='indep2/work/'; D='indep2/input/era5/'
P=np.array([50,70,100,125,150,175,200,225,250,300,350,400,450,500,550,600,650,700,750,775,800,825,850,875,900,925,950.]); la=np.linspace(28,54,105); lo=np.linspace(66,130,257); LO,LA=np.meshgrid(lo,la)
X=np.stack([np.cos(np.radians(LA))*np.cos(np.radians(LO)),np.cos(np.radians(LA))*np.sin(np.radians(LO)),np.sin(np.radians(LA))],-1); cache={}
def fields(k):
    if k not in cache:
        cache.clear(); t,q,z=[np.load(D+'%s_%s.npy'%(v,k)).astype(float) for v in 'tqz']; e=q*P[:,None,None]*100/(0.62198+0.37802*q); ei=np.exp(9.550426-5723.265/t+3.53068*np.log(t)-0.00728332*t); cache[k]=(100*e/ei,z/9806.65)
    return cache[k]
def m(a,b,k):
    r,h=fields(k); v=np.array([np.cos(np.radians(a))*np.cos(np.radians(b)),np.cos(np.radians(a))*np.sin(np.radians(b)),np.sin(np.radians(a))]); near=2*6371*np.arcsin(np.linalg.norm(X-v,axis=-1)/2)<=75; return np.where((h>=8)&(h<=11)&near[None],r,-1).max()
pts=json.load(open(W+'places_true.json')); M0=np.load(W+'M_levels.npy'); out=[]
for i in range(0,len(pts),7):
    p=pts[i]; t=dt.datetime.fromisoformat(p[2]); s=t.minute*60+t.second; h=t.replace(minute=0,second=0)+dt.timedelta(hours=1 if s>=1800 else 0); out.append(m(p[6],p[7],h.strftime('%Y%m%d%H'))-M0[i])
print('brute force against part1 on',len(out),'rows: largest difference %.2e'%np.abs(out).max())
edge=[(p[6]<28+.68)|(p[6]>54-.68)|(p[7]<66+.9)|(p[7]>130-.9) for p in pts]; k=np.array([p[0]=='cloud' for p in pts]); print('discs cut by the edge of the fields: clouds',int((np.array(edge)&k).sum()),'clear',int((np.array(edge)&~k).sum()))
# variants of the drift
sys.path.insert(0,W); import part1 as Q; from era import *
def drift2(lat,lon,t,mode):
    sec=7425.; mid=t-dt.timedelta(seconds=sec/2); h0=mid.replace(minute=0,second=0,microsecond=0); h1=h0+dt.timedelta(hours=1); z=height(nearest_hour(t)); n=33; d=sec/n; tt=t-dt.timedelta(seconds=sec)
    for _ in range(n):
        f=.5 if mode=='mean' else ((tt-h0).total_seconds()+d/2)/3600.
        if mode=='clamped': f=min(max(f,0),1)
        zc=column(z,lat,lon); u,v=[(1-f)*at_height(column(load(c,h0),lat,lon),zc,9.5)+f*at_height(column(load(c,h1),lat,lon),zc,9.5) for c in 'uv']; lat,lon=step(lat,lon,u,v,d); tt+=dt.timedelta(seconds=d)
    return lat,lon
idx=[i for i,p in enumerate(pts) if p[0]=='clear']; lim=float(np.percentile(M0[k],20)); 
for mode in ('mean','extrapolated','clamped'):
    mm=[]; dd=[]
    for i in idx:
        p=pts[i]; t=dt.datetime.fromisoformat(p[2]); a,b=drift2(p[3],p[4],t,mode); dd.append(float(dist(a,b,p[6],p[7]))); mm.append(M(a,b,nearest_hour(t)))
    r=Q.ratio(np.array(mm),M0[k],lim); print('drift',mode,': places move by median %.1f km, largest %.1f ; dry ratio %.3f humid %.3f'%(np.median(dd),max(dd),r['dry']['ratio'],r['humid']['ratio']))
d0=[float(dist(pts[i][3],pts[i][4],pts[i][6],pts[i][7])) for i in idx]; print('drift length median %.0f km, 5-95 %% %.0f-%.0f'%(np.median(d0),*np.percentile(d0,(5,95))))
r=Q.ratio(np.array([M(pts[i][3],pts[i][4],nearest_hour(dt.datetime.fromisoformat(pts[i][2]))) for i in idx]),M0[k],lim); print('no drift at all: dry ratio %.3f'%r['dry']['ratio'])
# path variants
la1,lo1=Q.true_place(40.214,91.693,70.46,270.8)
for lab,kw in (('step 10 s',dict(dt_s=10.)),('step 300 s',dict(dt_s=300.)),('no vertical motion',dict(vertical=False))):
    p0,tr=Q.path(la1,lo1,Q.T0,**kw); print('path',lab,{h:(round(tr[h][0],3),round(tr[h][1],3),round(tr[h][3],2),round(M(tr[h][0],tr[h][1],Q.T0.replace(hour=h,minute=0,second=0)),2)) for h in sorted(tr)})
v,n=volume(la1,lo1,dt.datetime(1980,10,16,7)); r_=rhi(dt.datetime(1980,10,16,7)); 
for h in (4,5,6,7):
    p0,tr=Q.path(la1,lo1,Q.T0); t=dt.datetime(1980,10,16,h); a,b=tr[h][:2]; rr=rhi(t); hh=height(t)/1e3; near=dist(a,b,LA,LO)<=75; w=np.where((hh>=8)&(hh<=11)&near[None],rr,-1); i=np.unravel_index(w.argmax(),w.shape); print('%02d UTC: highest %.1f %% at %d hPa, %.2f km, %.2f N %.2f E, %.0f km from the path point; values at 350/300/250/225 hPa over the point %s'%(h,w.max(),P[i[0]],hh[i],la[i[1]],lo[i[2]],dist(a,b,la[i[1]],lo[i[2]]),np.round([column(rr,a,b)[list(P).index(x)] for x in (350,300,250,225)],0)))
boot=[np.percentile(np.random.default_rng(s).choice(M0[k],k.sum()),20) for s in range(3000)]; orb=np.array([p[1] for p in pts]); u=np.unique(orb[k]); g={o:M0[k&(orb==o)] for o in u}; b2=[np.percentile(np.concatenate([g[o] for o in np.random.default_rng(s).choice(u,len(u))]),20) for s in range(3000)]; print('limit: error from resampling clouds %.1f, whole passes %.1f ; 5-95 %% %.1f-%.1f ; share of resamplings with limit at or below 68.22: %.3f'%(np.std(boot),np.std(b2),*np.percentile(b2,(5,95)),np.mean(np.array(b2)<=68.22)))
json.dump(dict(limit_se_passes=float(np.std(b2)),limit_5_95=np.percentile(b2,(5,95)).tolist(),share_limit_below_highest=float(np.mean(np.array(b2)<=68.22)),edge_clouds=int((np.array(edge)&k).sum()),edge_clear=int((np.array(edge)&~k).sum())),open(W+'verify1.json','w'))
