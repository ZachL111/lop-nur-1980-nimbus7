import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import json, heapq
from scipy.spatial import cKDTree
s=load(); lat,lon=s['lat'],s['lon']; an=np.load(W+'anom.npz'); A,D,Zf,Cf=an['A'],an['D'],an['z'],an['c']
x,y=xy(lat,lon); cs=np.cos(s['sza']*P); r1=s['r1']/cs; r2=s['r2']/cs; T=s['t4']; T3=s['t3']; dT=T3-T
i=D<=0
# 1. closed depressions of the ground file (priority flood), do the cold bright samples lie in them?
a0,a1=np.searchsorted(GLA,(38.5,44.0)); b0,b1=np.searchsorted(GLO,(85.0,94.5)); Z=GZ[a0:a1,b0:b1]
F=np.full(Z.shape,np.inf); done=np.zeros(Z.shape,bool); h=[]
for r in range(Z.shape[0]):
    for c in range(Z.shape[1]):
        if r in (0,Z.shape[0]-1) or c in (0,Z.shape[1]-1): F[r,c]=Z[r,c]; heapq.heappush(h,(Z[r,c],r,c)); done[r,c]=True
while h:
    v,r,c=heapq.heappop(h)
    for dr in (-1,0,1):
        for dc in (-1,0,1):
            rr,cc=r+dr,c+dc
            if 0<=rr<Z.shape[0] and 0<=cc<Z.shape[1] and not done[rr,cc]: done[rr,cc]=True; F[rr,cc]=max(v,Z[rr,cc]); heapq.heappush(h,(F[rr,cc],rr,cc))
dep=np.zeros(GZ.shape); dep[a0:a1,b0:b1]=F-Z
# local relief: height minus the lowest ground within 10 km
from scipy import ndimage as ni
lowest=ni.minimum_filter(GZ,size=(5,7)); rel=GZ-lowest
la,lo=ll(x+9,y+2)
dd=ground(ni.maximum_filter(dep,size=3),la,lo,order=0); rr_=ground(rel,la,lo)
print('share of the area samples on closed-basin ground (fill depth > 5 m): %.2f'%((dd[i]>5).mean()))
cold=i&(A<=-4)
print('cold samples (<= -4 K): n',cold.sum(),' on closed-basin ground: %.2f'%((dd[cold]>5).mean()),' height above the lowest ground within 10 km: %.0f m (all area samples: %.0f m)'%(np.median(rr_[cold]),np.median(rr_[i])))
for a,b in zip(*np.where(cold)): print('   line %d col %d %.2fN %.2fE  anomaly %.1f T10.8 %.1f r0.6 %.1f ratio %.3f 3.7-10.8 %.1f  ground %.0f m, basin fill depth %.0f m, above lowest %.0f m'%(s['line'][a],b,la[a,b],lo[a,b],A[a,b],T[a,b],r1[a,b],r2[a,b]/r1[a,b],dT[a,b],Zf[a,b],dd[a,b],rr_[a,b]))
# 2. brightness
print('\n0.63 um reflectance (/cos sza) in the area: 1%% %.1f median %.1f 99%% %.1f max %.1f ; 0.86: max %.1f'%(*np.percentile(r1[i],[1,50,99]),r1[i].max(),r2[i].max()))
print('3.7-10.8 um in the area: min %.1f 1%% %.1f median %.1f 99%% %.1f max %.1f'%(dT[i].min(),*np.percentile(dT[i],[1,50,99]),dT[i].max()))
# 3. known clouds of this pass for comparison: samples 60-400 km away that are >= 25 K colder than height-corrected 285 K
Th=an['Th']; 
zall=ground(GZ,la,lo); Tcl=285.5-6.0*(zall-1000)/1000; cl=(T<Tcl-25)&(dist_outline(la,lo)<400)&(s['line'][:,None]>3700)&(s['line'][:,None]<4060)
print('real cold clouds of this pass within 400 km: n %d, r0.6 5%% %.1f median %.1f, 3.7-10.8 5%% %.1f median %.1f, ratio median %.3f'%(cl.sum(),*np.percentile(r1[cl],[5,50]),*np.percentile(dT[cl],[5,50]),np.median((r2/r1)[cl])))
half=(T<Tcl-10)&(T>Tcl-25)&(dist_outline(la,lo)<400)&(s['line'][:,None]>3700)&(s['line'][:,None]<4060)&(zall<2500)
print('weaker cold samples (10-25 K below) on ground below 2500 m: n %d, r0.6 median %.1f, 3.7-10.8 5%% %.1f median %.1f'%(half.sum(),np.median(r1[half]),*np.percentile(dT[half],[5,50])))
# 4. similar clear ground outside: nearest neighbours in (height, sun term, r0.6, ratio, column) -> compare T10.8 and 3.7-10.8
out=(D>20)&(D<140)&np.isfinite(A)&(A>-6)
def feat(m): return np.c_[Zf[m]/150,Cf[m]/.03,r1[m]/1.5,(r2/r1)[m]/.012,np.where(m)[1]/15]
tr=cKDTree(feat(out)); d_,k=tr.query(feat(i),k=15); To,do=T[out],dT[out]
ok=np.median(d_,1)<2.0
e4=T[i]-np.median(To[k],1); e3=dT[i]-np.median(do[k],1)
print('\narea against the 15 most similar clear samples outside (20-140 km): usable %.2f of samples; T10.8 difference median %.2f, 5%% %.2f, 95%% %.2f sd %.2f; 3.7-10.8 difference median %.2f, 5%% %.2f, 95%% %.2f sd %.2f'%(ok.mean(),np.median(e4[ok]),*np.percentile(e4[ok],[5,95]),e4[ok].std(),np.median(e3[ok]),*np.percentile(e3[ok],[5,95]),e3[ok].std()))
# same test outside, left-out, for the spread one must expect
d2,k2=tr.query(feat(out),k=60); xo,yo=x[out],y[out]; E=[]
for q in range(len(To)):
    far=np.hypot(xo[k2[q]]-xo[q],yo[k2[q]]-yo[q])>60; kk=k2[q][far][:15]
    E.append((To[q]-np.median(To[kk]),do[q]-np.median(do[kk])) if len(kk)>=8 else (np.nan,np.nan))
E=np.array(E); print('same test for clear ground outside against ground >60 km away: T10.8 sd %.2f, 3.7-10.8 sd %.2f'%(np.nanstd(E[:,0]),np.nanstd(E[:,1])))
f4=np.full(T.shape,np.nan); f3=f4.copy(); f4[i]=np.where(ok,e4,np.nan); f3[i]=np.where(ok,e3,np.nan); np.savez(W+'similar.npz',e4=f4,e3=f3)
# 5. samples that look like cloud in more than one channel (colder than -4 K AND (brighter than similar ground or 3.7-10.8 raised by > 4 K))
sus=np.zeros(T.shape,bool); sus[i]=(A[i]<=-4)&ok&(e3>4); print('area samples colder than -4 K and with 3.7-10.8 raised > 4 K against similar ground:',int(sus.sum()))
# 6. map of 3.7-10.8 expected from r0.6 only
m=out|i; M=np.c_[np.ones(m.sum()),r1[m],r1[m]**2,r2[m]/r1[m],T[m]]; co=np.linalg.lstsq(M[(~i)[m]],dT[m][(~i)[m]],rcond=None)[0]; rs=dT[m]-M@co; ri=rs[i[m]]; ro=rs[(~i)[m]]
print('3.7-10.8 from r0.6, ratio, T10.8 (fitted outside): residual outside sd %.2f; in the area median %.2f, sd %.2f, max %.1f, share > +5 K %.4f (outside %.4f)'%(ro.std(),np.median(ri),ri.std(),ri.max(),(ri>5).mean(),(ro>5).mean()))
