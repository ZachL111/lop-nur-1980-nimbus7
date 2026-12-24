import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util, json
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
q=imp('dem','09_demfit.py'); s=q.s; lat,lon=q.lat,q.lon; x,y=q.x,q.y
rng=np.random.default_rng(1)
STEP=5*110.8/2047*P; H=819.3
# unit vectors at the area
ins=np.load(W+'dist.npy')<=0
u=np.array([np.median(q.cx[ins]),np.median(q.cy[ins])]); v=np.array([np.median(q.tx[ins]),np.median(q.ty[ins])])
print('unit vectors at the area (E,N): scan',u.round(3),'track',v.round(3))
# --- height-field windows, 10.8 um, block bootstrap
wins={'Kuruktag+Tian Shan foot':(41.0,42.9,86.3,89.0),'Bogda':(43.1,44.4,87.5,90.6),'Altun W':(37.0,39.2,85.0,88.5),'Altun E':(38.0,39.6,88.0,92.0),'Tian Shan NW':(42.3,44.3,84.5,88.0)}
sh=np.arange(-6,20.1,2.0); shn=np.arange(-8,14.1,2.0); E,N=np.meshgrid(sh,shn)
wres={}
for nme,(a,b,c,d) in wins.items():
    sel=(lat>a)&(lat<b)&(lon>c)&(lon<d); o=s['t4'][sel]
    Ms=[]
    for e,n in zip(E.ravel(),N.ravel()):
        z,ci,l=q.predict(sel,e,n); Ms.append((z/1000,ci,l))
    Zs=np.array([m[0] for m in Ms]); Cs=np.array([m[1] for m in Ms]); keep=np.array([m[2] for m in Ms]).max(0)<.05
    # drop clouds/snow outliers once with the fit at a middle shift
    k0=np.argmin(np.hypot(E.ravel()-8,N.ravel()-3)); M=np.c_[np.ones(keep.sum()),Zs[k0][keep],Cs[k0][keep]]; r=o[keep]-M@np.linalg.lstsq(M,o[keep],rcond=None)[0]; sg=1.48*np.median(abs(r-np.median(r))); kk=np.where(keep)[0][abs(r-np.median(r))<3.5*sg]
    yy,xx=np.where(sel); blk=(yy//12)*1000+xx//6
    def best(idx):
        R=np.empty(E.size); t=o[idx]
        for i in range(E.size):
            M=np.c_[np.ones(len(idx)),Zs[i][idx],Cs[i][idx]]; G=M.T@M; co=np.linalg.solve(G,M.T@t); rr=t-M@co; R[i]=1-rr.var()/t.var()
        R=R.reshape(E.shape); i,j=np.unravel_index(np.argmax(R),R.shape)
        ii=slice(max(0,i-2),i+3); jj=slice(max(0,j-2),j+3); e=E[ii,jj].ravel()-sh[j]; n=N[ii,jj].ravel()-shn[i]; A=np.c_[np.ones(e.size),e,n,e*e,e*n,n*n]; cc=np.linalg.lstsq(A,R[ii,jj].ravel(),rcond=None)[0]
        dd=-np.linalg.solve(np.array([[2*cc[3],cc[4]],[cc[4],2*cc[5]]]),cc[1:3]); dd=np.clip(dd,-4,4); return sh[j]+dd[0],shn[i]+dd[1],R.max()
    f=best(kk); ub=np.unique(blk[kk]); B=[]
    groups={b_:kk[blk[kk]==b_] for b_ in ub}
    for _ in range(60): B.append(best(np.concatenate([groups[b_] for b_ in rng.choice(ub,len(ub))]))[:2])
    B=np.array(B); cx=np.median(q.cx[sel]),np.median(q.cy[sel]); tx=np.median(q.tx[sel]),np.median(q.ty[sel]); col=np.median(xx)
    wres[nme]=dict(E=f[0],N=f[1],sE=B[:,0].std(),sN=B[:,1].std(),R2=f[2],asc=f[0]*cx[0]+f[1]*cx[1],atr=f[0]*tx[0]+f[1]*tx[1],sasc=(B@np.array(cx)).std(),satr=(B@np.array(tx)).std(),col=col,line=float(np.median(yy)+s['line'][0]))
    r=wres[nme]; print('%-24s col %3d  shift E %.1f+-%.1f N %.1f+-%.1f  along scan %.1f+-%.1f along track %.1f+-%.1f  R2 %.2f'%(nme,col,r['E'],r['sE'],r['N'],r['sN'],r['asc'],r['sasc'],r['atr'],r['satr'],r['R2']),flush=True)
# --- pointing model with the lakes
L=np.load(W+'lakes_all.npy',allow_pickle=True)
seen=set(); rows=[]
for r in L:
    key=(round(r['la'],2),round(r['lo'],2))
    if key in seen or r['R']<.45 or r['R']-r['R0']<.02 or r['A']>15000: continue
    seen.add(key); rows.append((r['col'],r['asc'],r['atr'],r['la'],r['lo'],r['line']))
rows=np.array(rows); print('lakes used',len(rows))
def model(col):
    th=(col-204)*STEP; t=abs(th); z=np.arcsin(np.minimum(1,(6371+H)/6371*np.sin(t))); r=np.where(t<1e-3,H,6371*np.sin(z-t)/np.maximum(np.sin(t),1e-9)); gd=np.sign(th)*6371*(z-t); return r/np.cos(z),gd,z
def fit(rows,w=None):
    K,gd,_=model(rows[:,0]); A1=np.c_[K]; A2=np.c_[np.ones(len(rows)),gd]
    def rob(A,b):
        w=np.ones(len(b))
        for _ in range(20):
            c=np.linalg.lstsq(A*w[:,None],b*w,rcond=None)[0]; r=b-A@c; sg=1.48*np.median(abs(r))+1e-6; w=np.sqrt(np.minimum(1,1.5*sg/np.maximum(abs(r),1e-9)))
        return c,r
    c1,r1=rob(A1,rows[:,1]); c2,r2=rob(A2,rows[:,2]); return c1,c2,r1,r2
c1,c2,r1,r2=fit(rows)
print('roll %.2f mrad (one GAC step = %.2f mrad); along track at nadir %.1f km (= %.2f s of flight), yaw %.2f mrad; residual rms along scan %.1f km, along track %.1f km'%(c1[0]*1e3,STEP*1e3,c2[0],-c2[0]/6.6,c2[1]*1e3,r1.std(),r2.std()))
def pred(c1,c2,col):
    K,gd,_=model(np.array([float(col)])); a=c1[0]*K[0]; t=c2[0]+c2[1]*gd[0]; return a,t
out={}
B=[fit(rows[rng.integers(0,len(rows),len(rows))])[:2] for _ in range(400)]
for col in (358,374,390):
    a,t=pred(c1,c2,col); bb=np.array([pred(b1,b2,col) for b1,b2 in B]); e,n=a*u+t*v; be=bb@np.array([u,v]); 
    out[col]=dict(along_scan=a,along_track=t,E=e,N=n,sE=be[:,0].std(),sN=be[:,1].std()); print('lake pointing model at col',col,'along scan %.1f+-%.1f along track %.1f+-%.1f -> E %.1f+-%.1f N %.1f+-%.1f'%(a,bb[:,0].std(),t,bb[:,1].std(),e,be[:,0].std(),n,be[:,1].std()))
for r,a,b in zip(rows,r1,r2): print('   lake %.2fN %.2fE col %d line %d: along scan %.1f (res %.1f) along track %.1f (res %.1f)'%(r[3],r[4],r[0],r[5],r[1],a,r[2],b))
json.dump(dict(windows=wres,lake_model={str(k):v for k,v in out.items()},roll_mrad=float(c1[0]*1e3),along_track_nadir_km=float(c2[0]),yaw_mrad=float(c2[1]*1e3),res_scan=float(r1.std()),res_track=float(r2.std())),open(W+'pointing.json','w'),indent=1,default=float)
