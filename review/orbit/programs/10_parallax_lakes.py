import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
q=imp('dem','09_demfit.py')
s=q.s; lat,lon=q.lat,q.lon
wins={'Tian Shan NW':(42.3,44.3,84.5,88.0),'Bogda Shan':(43.1,44.4,87.5,91.0),'Altun W':(37.0,39.2,85.0,88.5),'Altun E':(38.0,39.6,88.0,92.0),'Kuruktag+TS foot':(41.0,42.9,86.3,89.0)}
print('Is the parallax by ground height in the file? R2 (robust, 10.8 um) and best shift for a parallax factor 0..2')
for nme,(a,b,c,d) in wins.items():
    sel=(lat>a)&(lat<b)&(lon>c)&(lon<d); r=[]
    for p in (0,.5,1,1.5,2):
        e,n,Rb,R0,co,Rm,sh=q.search(sel,s['t4'][sel],par=p); r.append(f'{p:.1f}: R2 {Rb:.4f} ({e:.1f},{n:.1f})')
    print('%-18s'%nme,' | '.join(r),flush=True)
print()
print('Lakes, all channels together: share of water in the footprint ~ 1,T3.7,T10.8,r0.6,r0.9 ; parallax by height included')
lab=q.lk.lab; la2,lo2=q.lk.la2,q.lk.lo2
from scipy import ndimage as ni
def lake(a,o,win=60,mx=16,step=2,chan=('t3','t4','r1','r2')):
    k=max([v for v in np.unique(lab[(abs(la2-a)<.4)&(abs(lo2-o)<.4)]) if v>0],key=lambda v:(lab==v).sum())
    m=lab==k; cla,clo=la2[m].mean(),lo2[m].mean(); zz=np.median(GZ[m]); f=m.astype(float); oth=((lab>0)&~m).astype(float)
    sel=gc(cla,clo,lat,lon)<win
    # local coordinates in km
    X=((lon-clo)*111.19*np.cos(cla*P))[sel]; Y=((lat-cla)*111.19)[sel]
    ex=np.gradient(lon,axis=1)*np.cos(cla*P);ey=np.gradient(lat,axis=1);nn=np.hypot(ex,ey);cx,cy=(ex/nn)[sel],(ey/nn)[sel]
    fx=ni.uniform_filter1d(np.gradient(lon,axis=0),9,axis=0)*np.cos(cla*P);fy=ni.uniform_filter1d(np.gradient(lat,axis=0),9,axis=0);nn=np.hypot(fx,fy);tx,ty=(fx/nn)[sel],(fy/nn)[sel]
    ox,oy=q.lk.footprint_offsets(s['vza'][sel],cx,cy,tx,ty)
    par=zz/1000*np.tan(s['vza'][sel]*P); ux=par*np.sin(s['vaa'][sel]*P); uy=par*np.cos(s['vaa'][sel]*P)
    px=(X+ux)[:,None]+ox; py=(Y+uy)[:,None]+oy
    C=np.c_[np.ones(sel.sum()),np.array([s[c][sel] for c in chan]).T]
    C[:,1:]=(C[:,1:]-C[:,1:].mean(0))/C[:,1:].std(0)
    sh=np.arange(-mx,mx+.1,step); Rm=np.zeros((len(sh),)*2)
    def g(e,n):
        A=cla+(py+n)/111.19; O=clo+(px+e)/(111.19*np.cos(cla*P)); w=ground(f,A,O).mean(1); ot=ground(oth,A,O).max(1)<.05
        if w.std()<1e-6: return 0
        M=C[ot]; t=w[ot]; r=t-M@np.linalg.lstsq(M,t,rcond=None)[0]; return 1-r.var()/t.var()
    for i,n in enumerate(sh):
        for j,e in enumerate(sh): Rm[i,j]=g(e,n)
    i,j=np.unravel_index(np.argmax(Rm),Rm.shape); e,n=sh[j],sh[i]
    # refine
    for st in (1,.5):
        c=[(g(e+a*st,n+b*st),e+a*st,n+b*st) for a in (-1,0,1) for b in (-1,0,1)]; _,e,n=max(c)
    return dict(la=cla,lo=clo,z=zz,A=m.sum()*(0.04*111.19)**2*np.cos(cla*P),e=e,n=n,R=g(e,n),R0=g(0,0),asc=e*np.median(cx)+n*np.median(cy),atr=e*np.median(tx)+n*np.median(ty),vza=np.median(s['vza'][sel]),col=int(np.median(np.where(sel)[1])),line=int(np.median(np.where(sel)[0])+s['line'][0]),ns=int(sel.sum()))
L=[(41.94,87.01,60),(37.54,89.39,60),(37.06,88.41,50),(38.07,90.84,45),(36.32,89.41,45),(44.86,82.91,60),(46.11,81.72,90),(46.57,80.92,55),(42.42,77.25,140),(48.45,83.77,110),(48.73,85.76,45),(43.82,77.6,60),(48.08,92.35,70),(47.93,93.27,60),(49.47,90.55,45),(30.91,85.61,60),(31.53,83.07,50),(31.12,84.09,50),(30.68,81.34,60),(31.72,88.05,50),(31.87,87.49,40),(31.05,86.57,50),(31.0,87.09,40),(34.55,89.01,45),(34.80,90.45,45),(35.74,90.19,40),(35.29,89.26,40),(33.78,78.67,50),(54.43,82.24,60),(52.90,79.62,60),(54.81,77.48,90),(46.27,75.65,200)]
print(' lat    lon   height  area | line  col  vza   n | shift E    N  | along scan, track | R2best R2(0,0)')
res=[]
for a,o,w in L:
    r=lake(a,o,win=w); res.append(r)
    print(f"{r['la']:6.2f} {r['lo']:6.2f} {r['z']:5.0f} {r['A']:6.0f} | {r['line']} {r['col']:3d} {r['vza']:5.1f} {r['ns']:4d} | {r['e']:5.1f} {r['n']:5.1f} | {r['asc']:5.1f} {r['atr']:5.1f} | {r['R']:.2f} {r['R0']:.2f}",flush=True)
np.save(W+'lakes_all.npy',np.array(res,dtype=object),allow_pickle=True)
