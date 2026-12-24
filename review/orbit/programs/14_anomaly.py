"""Cold places: 10.8 um temperature against the surroundings, corrected for ground height.
T_h = T10.8 + G*(z-1000 m)/1000, z = mean ground height in the footprint (corrected position, height parallax included)
surroundings = median of T_h of all original samples whose centres are r1..r2 km away.  anomaly = T_h - surroundings"""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util, json
from scipy.spatial import cKDTree
from scipy import ndimage as ni
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
q=imp('dem','09_demfit.py'); s=q.s; lat,lon=q.lat,q.lon; x,y=q.x,q.y
ex=np.gradient(x,axis=1);ey=np.gradient(y,axis=1);fx=np.gradient(x,axis=0);fy=np.gradient(y,axis=0); cell=np.abs(ex*fy-ey*fx)
def field(E=9,N=2,G=None,r1=20,r2=60,T=None,near=140,ci_term=False,stat='median'):
    """returns anomaly for samples within `near` km of the outline, and the mask, heights, corrected distance"""
    T=s['t4'] if T is None else T
    D=dist_outline(*ll(x+E,y+N)); reg=D<near+r2; reg[:300]=False; reg[700:]=False
    z=np.full(lat.shape,np.nan); c=np.full(lat.shape,np.nan); a,b,_=q.predict(reg,E,N); z[reg]=a; c[reg]=b
    if G is None:
        m=reg&(D<150)&(T>265); M=np.c_[np.ones(m.sum()),z[m]/1000,c[m]]; w=np.ones(m.sum(),bool)
        for _ in range(5): co=np.linalg.lstsq(M[w],T[m][w],rcond=None)[0]; r=T[m]-M@co; w=abs(r)<2.5*r[w].std()
        G=-co[1]; Cc=co[2]
    else: Cc=0
    Th=T+G*(z-1000)/1000-(Cc*c if ci_term else 0)
    tree=cKDTree(np.c_[x[reg],y[reg]]); V=Th[reg]
    todo=np.where(D<near); A=np.full(lat.shape,np.nan); S=np.full(lat.shape,np.nan)
    P2=np.c_[x[todo],y[todo]]; big=tree.query_ball_point(P2,r2); sm=tree.query_ball_point(P2,r1)
    for k,(i,j) in enumerate(zip(*todo)):
        idx=np.setdiff1d(big[k],sm[k],assume_unique=True); v=V[idx]; S[i,j]=np.median(v) if stat=='median' else np.percentile(v,stat); A[i,j]=Th[i,j]-S[i,j]
    return dict(A=A,S=S,Th=Th,z=z,c=c,D=D,G=G)
def groups(A,mask,thr):
    lab,n=ni.label((A<=thr)&mask,structure=np.ones((3,3))); out=[]
    for k in range(1,n+1):
        m=lab==k; out.append((cell[m].sum(),m))
    return sorted(out,key=lambda t:-t[0])
if __name__=='__main__':
    f=field(); A,D=f['A'],f['D']; i=D<=0
    print('height term from the scene: %.1f K per km'%f['G'])
    np.savez(W+'anom.npz',**{k:v for k,v in f.items() if k!='G'},G=f['G'])
    v=A[i]; print('anomaly in the area: min %.1f, 1%% %.1f, 5%% %.1f, median %.1f, 95%% %.1f, 99%% %.1f, max %.1f, sd %.1f'%(v.min(),*np.percentile(v,[1,5,50,95,99]),v.max(),v.std()))
    for t in (-4,-5,-6,-7,-8,-10,-15,-20,-30):
        g=groups(A,i,t); print('  <= %d K: %d samples, %d groups, largest %.0f km2'%(t,(v<=t).sum(),len(g),g[0][0] if g else 0))
    print('groups <= -5 K in the area:')
    for a,m in groups(A,i,-5):
        la,lo=ll(x[m]+9,y[m]+2); k=np.argmin(np.where(m,A,99)); r,c=np.unravel_index(k,A.shape); cs=np.cos(s['sza'][r,c]*P)
        print('   %5.0f km2 (%d samples) centre %.2fN %.2fE  deepest %.1f K: T10.8 %.1f  surroundings (height corr.) %.1f  T3.7 %.1f  diff %.1f  r0.6 %.1f r0.9 %.1f  ground %.0f m  line %d col %d  sun term %.2f'%(a,m.sum(),la.mean(),lo.mean(),A[r,c],s['t4'][r,c],f['S'][r,c],s['t3'][r,c],s['t3'][r,c]-s['t4'][r,c],s['r1'][r,c]/cs,s['r2'][r,c]/cs,f['z'][r,c],s['line'][r],c,f['c'][r,c]))
    print('\nSensitivity: minimum anomaly in the area and samples <= -10 K')
    for E,N in ((9,2),(0,0),(6,2),(12,2),(9,-1),(9,5),(14,4)):
        for G in (None,5,7):
            for r1,r2 in ((15,50),(20,60),(40,100)):
                if (E,N)!=(9,2) and (r1,r2)!=(20,60): continue
                g=field(E,N,G,r1,r2,near=5); v=g['A'][g['D']<=0]; print('   shift (%d,%d) height term %.1f ring %d-%d km: min %.1f, <=-10 K: %d, <=-7: %d, <=-15: %d'%(E,N,g['G'],r1,r2,v.min(),(v<=-10).sum(),(v<=-7).sum(),(v<=-15).sum()),flush=True)
    g=field(ci_term=True,near=5); v=g['A'][g['D']<=0]; print('   with sun-incidence term removed as well: min %.1f, <=-10: %d  sd %.2f'%(v.min(),(v<=-10).sum(),v.std()))
