"""Artificial clouds put into the real samples (radiance mixing at 10.8 um), then the same search as for the real scene.
cloud cover of a sample = share of 15 sub-points of its footprint (12 km class along the scan, 1.4 mrad along track) under the cloud
R' = (1-f*eps)*B(T) + f*eps*B(Ttop).  surroundings are recomputed with the cloud in the scene (the cloud may spoil its own surroundings)."""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import json, time, os
from multiprocessing import Pool
from scipy import ndimage as ni
from scipy.spatial import cKDTree
C1,C2=1.191042e-5,1.4387769
def pl(T,nu=912.0): return C1*nu**3/(np.exp(C2*nu/T)-1)      # mW m-2 sr-1 cm
def ipl(Rr,nu=912.0): return C2*nu/np.log(C1*nu**3/Rr+1)
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); an=np.load(W+'anom.npz'); D=an['D']; Zf=an['z']; G=float(an['G'])
import importlib.util
sp=importlib.util.spec_from_file_location('lk',W+'08_lakefit.py'); lk=importlib.util.module_from_spec(sp); sp.loader.exec_module(lk)
ex=np.gradient(x,axis=1);ey=np.gradient(y,axis=1);nn=np.hypot(ex,ey);cx,cy=ex/nn,ey/nn
fx=ni.uniform_filter1d(np.gradient(x,axis=0),9,axis=0);fy=ni.uniform_filter1d(np.gradient(y,axis=0),9,axis=0);nn=np.hypot(fx,fy);tx,ty=fx/nn,fy/nn
cell=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(y,axis=1)*np.gradient(x,axis=0))
reg=np.isfinite(Zf)&(D<125)            # samples that may serve as surroundings
near=D<45                               # samples in which a cold place is looked for (cloud edge may lie outside the outline)
X,Y=x[reg],y[reg]; T0=s['t4'][reg]; H=G*(Zf[reg]-1000)/1000
ox,oy=lk.footprint_offsets(s['vza'],cx,cy,tx,ty); PX=X[:,None]+ox[reg]; PY=Y[:,None]+oy[reg]
kn=np.where(near[reg])[0]; tree=cKDTree(np.c_[X,Y])
def pad(l):
    m=max(map(len,l)); a=np.full((len(l),m),len(X)); 
    for i,v in enumerate(l): a[i,:len(v)]=v
    return a
def ring(r1,r2):
    b=tree.query_ball_point(np.c_[X[kn],Y[kn]],r2); a=tree.query_ball_point(np.c_[X[kn],Y[kn]],r1); return pad([np.setdiff1d(p,q_) for p,q_ in zip(b,a)])
R1,R2=ring(20,60),ring(40,100)
Rnum=(R1<len(X)).sum(1),(R2<len(X)).sum(1)
def med(Th,R,n):
    V=np.append(Th,np.inf)[R]; V.sort(1); k=n//2; r=np.arange(len(V)); return np.where(n%2==1,V[r,k],.5*(V[r,k]+V[r,np.maximum(k-1,0)]))
def anomaly(T):
    Th=T+H; return Th[kn]-np.maximum(med(Th,R1,Rnum[0]),med(Th,R2,Rnum[1]))     # the warmer of the two ring medians
# grouping on the original grid
gi=np.where(reg); ii,jj=gi[0][kn],gi[1][kn]; i0,j0=ii.min(),jj.min(); shp=(ii.max()-i0+1,jj.max()-j0+1); Cn=cell[reg][kn]
Din=D[reg][kn]
def largest(A,thr,ins=None):
    g=np.zeros(shp,bool); sel=A<=thr
    if ins is not None: sel=sel&ins
    if not sel.any(): return 0.0
    g[ii[sel]-i0,jj[sel]-j0]=True; w=np.zeros(shp); w[ii-i0,jj-j0]=Cn; l,n=ni.label(g,structure=np.ones((3,3))); return float(ni.sum(w,l,np.arange(1,n+1)).max())
def cloud(cxm,cym,A,asp,ang):
    b=np.sqrt(A/np.pi/asp); a=b*asp; dx,dy=PX-cxm,PY-cym; u=dx*np.cos(ang)+dy*np.sin(ang); v=-dx*np.sin(ang)+dy*np.cos(ang); return ((u/a)**2+(v/b)**2<=1).mean(1)
def insert(f,Tt,eps): return np.where(f>0,ipl((1-f*eps)*pl(T0)+f*eps*pl(Tt)),T0)
A0=anomaly(T0)
def job(a):
    A,Tt,eps,seed,n=a; rng=np.random.default_rng(seed); out=[]
    for _ in range(n):
        c=rng.integers(len(cells)); px,py=xy(cells[c,0],cells[c,1]); px+=rng.uniform(-5,5); py+=rng.uniform(-5,5)
        f=cloud(px,py,A,rng.choice([1,3]),rng.uniform(0,np.pi)); T=insert(f,Tt,eps); An=anomaly(T); m=f[kn]>0
        out.append((An[m].min() if m.any() else 99,largest(An,-10),largest(An,-15),largest(An,-20),largest(An,-30),T[kn][m].min() if m.any() else 999,largest(An,-6),m.sum()))
    return (A,Tt,eps,np.array(out))
if __name__=='__main__':
    ins=Din<=0
    print('real scene, two-ring surroundings: min anomaly in the area %.1f; within 45 km of the outline %.1f'%(A0[ins].min(),A0.min()))
    for t in (-5,-6,-8,-10,-15): print('   real scene: largest group <= %d K in the area %.0f km2; including 45 km around it %.0f km2'%(t,largest(A0,t,ins),largest(A0,t)))
    g=A0<=-10; 
    if g.any(): print('   real samples <= -10 K outside the outline (0-45 km):',[(round(float(a),1),round(float(d)),'%.2fN %.2fE'%tuple(map(float,ll(X[kn][k]+9,Y[kn][k]+2)))) for a,d,k in zip(A0[g],Din[g],np.where(g)[0])])
    mode=sys.argv[1]
    if mode.startswith('size'): grid=[(int(mode[4:]),Tt,e) for Tt in (220,240,260) for e in (1.0,.5,.3)]
    elif mode=='main': grid=[(A,Tt,e) for A in (1000,3000,6500) for Tt in (220,240,260) for e in (1.0,.5)]
    else: grid=[(A,Tt,e) for A in (50,100,200,500,1000,3000) for Tt in (220,240,260,270) for e in (1.0,.5,.3,.2,.1)]
    N=800 if mode.startswith('size') else (200 if mode=='main' else 60); k=8 if mode.startswith('size') else (4 if mode=='main' else 1); t0=time.time()
    with Pool(8) as p: r=p.map(job,[(A,Tt,e,100*j+hash((A,Tt,int(e*100)))%1000,N//k) for (A,Tt,e) in grid for j in range(k)],chunksize=1)
    acc={}
    for A,Tt,e,o in r: acc.setdefault((A,Tt,e),[]).append(o)
    acc={k_:np.concatenate(v) for k_,v in acc.items()}
    print('time %.0f s'%(time.time()-t0)); print('size km2, top K, emissivity: deepest anomaly median (weakest case) | share of places with any sample <=-10 K | group >=100 km2 <=-10 K | group >=500 km2 <=-20 K | >=500 km2 <=-30 K')
    res=[]
    for (A,Tt,e),o in acc.items():
        row=dict(size=A,top=Tt,eps=e,n=len(o),deep_med=float(np.median(o[:,0])),deep_weak=float(o[:,0].max()),p10=float((o[:,0]<=-10).mean()),g100=float((o[:,1]>=100).mean()),g500_20=float((o[:,3]>=500).mean()),g500_30=float((o[:,4]>=500).mean()),size10_med=float(np.median(o[:,1])),size10_min=float(o[:,1].min()),coldest_med=float(np.median(o[:,5])))
        res.append(row); print('%6d %4d %4.2f : %6.1f (%6.1f) | %.2f | %.2f | %.2f | %.2f | group<=-10K median %.0f min %.0f km2 | coldest %.1f'%(A,Tt,e,row['deep_med'],row['deep_weak'],row['p10'],row['g100'],row['g500_20'],row['g500_30'],row['size10_med'],row['size10_min'],row['coldest_med']))
    json.dump(res,open(W+f'inject_{mode}.json','w'),indent=0)
