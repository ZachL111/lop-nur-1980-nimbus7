import sys; sys.path.insert(0,'orbit_check/work')
from common import *
from scipy import ndimage as ni
from scipy.spatial import cKDTree
import json
s=load(); lat,lon=s['lat'],s['lon']; T=s['t4']; x,y=xy(lat,lon); X,Y=x+9,y+2; la,lo=ll(X,Y); D=dist_outline(la,lo)
cell=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(y,axis=1)*np.gradient(x,axis=0))
z=ground(ni.uniform_filter(GZ,3),la,lo); r1=s['r1']/np.maximum(np.cos(s['sza']*P),.1); d37=s['t3']-T
for G in (6.3,5.0):
    Th=T+G*(np.maximum(z,0)-1000)/1000
    # clear ground reference: robust plane + quadratic in latitude fitted to the warm envelope of the whole scene within 1100 km
    q=(D<1100); A=np.c_[np.ones(q.sum()),X[q]/500,Y[q]/500,(X[q]/500)**2,(X[q]*Y[q])/250000,(Y[q]/500)**2]; b=Th[q]; w=np.ones(len(b),bool)
    for _ in range(25): c=np.linalg.lstsq(A[w],b[w],rcond=None)[0]; r=b-A@c; w=(r>-7)&(r<9)
    ref=np.full(T.shape,np.nan); ref[q]=A@c; an=Th-ref
    print('height term',G,': clear-ground reference at 1000 m: at the area %.1f, 500 km N %.1f, 700 km NE %.1f, 300 km SE %.1f ; clear scatter sd %.1f'%(c[0],np.r_[1,0,1,0,0,1]@c,np.r_[1,1,1,1,1,1]@c,np.r_[1,.42,-.42,.18,-.18,.18]@c,r[w].std()))
    lab,n=ni.label((an<=-30)&(D<900),structure=np.ones((3,3))); L=[]
    for k in range(1,n+1):
        m=lab==k; a=cell[m].sum()
        if a<500: continue
        j=np.unravel_index(np.argmin(np.where(m,D,1e9)),D.shape); L.append((D[j],azim(LA0,LO0,la[j],lo[j]),la[j],lo[j],a,m.sum(),np.average(la[m]),np.average(lo[m]),T[m].min(),an[m].min(),np.median(r1[m]),np.median(d37[m]),np.median(z[m]),m[:,408].any()))
    L.sort()
    for g in L[:9]: print('   %4.0f km toward %3.0f: nearest %.2fN %.2fE  %6.0f km2 (%d) centre %.2fN %.2fE coldest %.1f (%.0f K below) r0.6 %.0f d37 %.0f ground %.0f %s'%(*g[:9],-g[9],*g[10:13],'swath edge' if g[13] else ''))
