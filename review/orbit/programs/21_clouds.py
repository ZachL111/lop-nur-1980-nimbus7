"""Cold cloud groups around the area. Surroundings = median height-corrected 10.8 um temperature of the CLOUD-FREE samples 20-100 km away
(up to 200 km if fewer than 40 are cloud-free). cloud-free = less than 12 K below the 85 % value of height-corrected temperature within 100 km."""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util, json
from scipy.spatial import cKDTree
from scipy import ndimage as ni
s=load(); lat,lon=s['lat'],s['lon']; T=s['t4']
sp=importlib.util.spec_from_file_location('lk',W+'08_lakefit.py'); lk=importlib.util.module_from_spec(sp); sp.loader.exec_module(lk)
def run(E=9,N=2,G=6.3,thr=-30,verbose=False,r2=100,maxd=800,plain=False):
    x,y=xy(lat,lon); X,Y=x+E,y+N; la,lo=ll(X,Y); D=dist_outline(la,lo)
    reg=(D<maxd+220); z=np.full(T.shape,np.nan); z[reg]=ground(ni.uniform_filter(GZ,3),la[reg],lo[reg])
    cell=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(y,axis=1)*np.gradient(x,axis=0))
    Th=T+G*(np.maximum(z,0)-1000)/1000; idx=np.where(reg); XY=np.c_[X[reg],Y[reg]]; V=Th[reg]; tree=cKDTree(XY)
    # coarse nodes every 20 km for the reference fields
    nx=np.arange(-1000,1001,20.); NX,NY=np.meshgrid(nx,nx); nd=np.c_[NX.ravel(),NY.ravel()]; dn=dist_outline(*ll(nd[:,0],nd[:,1])); nd=nd[(dn<maxd+60)]
    hi=np.array([np.percentile(V[i],85) if len(i)>20 else np.nan for i in tree.query_ball_point(nd,100)]); g=np.isfinite(hi); nt=cKDTree(nd[g]); d_,k=nt.query(XY,k=4); w=1/np.maximum(d_,1); S0=(hi[g][k]*w).sum(1)/w.sum(1)
    clear=(V>S0-12)
    if plain: clear[:]=True
    # surroundings of each cold candidate
    cand=np.where((V<S0+thr+8)&(D[reg]<maxd))[0]; A=np.full(T.shape,np.nan); S=np.full(T.shape,np.nan)
    for c in cand:
        for R2 in (r2,200):
            i=np.array(tree.query_ball_point(XY[c],R2)); dd=np.hypot(*(XY[i]-XY[c]).T); i=i[(dd>20)&clear[i]]
            if len(i)>=40: break
        A[idx[0][c],idx[1][c]]=V[c]-np.median(V[i]) if len(i) else np.nan; S[idx[0][c],idx[1][c]]=np.median(V[i]) if len(i) else np.nan
    lab,n=ni.label(np.nan_to_num(A,nan=0)<=thr,structure=np.ones((3,3))); out=[]
    for k in range(1,n+1):
        m=lab==k; a=cell[m].sum()
        if a<500: continue
        j=np.argmin(np.where(m,D,1e9)); ej=np.unravel_index(j,D.shape); wgt=cell[m]; cxm,cym=np.average(X[m],weights=wgt),np.average(Y[m],weights=wgt); cla,clo=ll(cxm,cym)
        # nearest point of the outline to the nearest sample
        tt=np.linspace(0,1,50); ox=np.concatenate([AX[i]+(np.roll(AX,-1)[i]-AX[i])*tt for i in range(len(AX))]); oy=np.concatenate([AY[i]+(np.roll(AY,-1)[i]-AY[i])*tt for i in range(len(AX))]); q=np.argmin(np.hypot(ox-X[ej],oy-Y[ej])); o1=ll(ox[q],oy[q])
        c0=np.unravel_index(np.argmin(np.where(m,T,1e9)),T.shape)
        r1=(s['r1']/np.cos(s['sza']*P)); out.append(dict(dist=float(D[ej]),azimuth=float(azim(o1[0],o1[1],la[ej],lo[ej])),near=(float(la[ej]),float(lo[ej])),centre=(float(cla),float(clo)),centre_dist=float(dist_outline(cla,clo)),size=float(a),n=int(m.sum()),coldest=float(T[m].min()),coldest_at=(float(la[c0]),float(lo[c0])),deepest=float(np.nanmin(A[m])),surr=float(np.nanmedian(S[m])),r06=float(np.median(r1[m])),d37=float(np.median((s['t3']-T)[m])),height=float(np.nanmedian(z[m])),edge=bool((np.where(m)[1]==408).any())))
    out.sort(key=lambda d:d['dist']); return out,A,lab,D,Th,S0,reg,clear
def show(o,k=8):
    for d in o[:k]: print('   %4.0f km %3.0f deg | nearest sample %.2fN %.2fE | centre %.2fN %.2fE (%.0f km) | %6.0f km2 (%d) | coldest %.1f K at %.2fN %.2fE, deepest %.0f K below, surroundings (at 1000 m) %.1f | r0.6 %.0f 3.7-10.8 %.0f | ground %.0f m%s'%(d['dist'],d['azimuth'],*d['near'],*d['centre'],d['centre_dist'],d['size'],d['n'],d['coldest'],*d['coldest_at'],-d['deepest'],d['surr'],d['r06'],d['d37'],d['height'],' (cut by the swath edge)' if d['edge'] else ''))
if __name__=='__main__':
    o,A,lab,D,Th,S0,reg,clear=run(); np.savez(W+'clouds.npz',A=A,lab=lab)
    print('MAIN (shift +9/+2, 6.3 K/km, 30 K):',len(o),'groups'); show(o,10); json.dump(o[:12],open(W+'clouds.json','w'),indent=1)
    for t in (-10,-15,-20,-25):
        q=run(thr=t)[0]; print('threshold',t); show(q,3)
    for kw in (dict(E=0,N=0),dict(G=5.0),dict(G=7.0),dict(r2=150),dict(plain=True)): print('variant',kw); show(run(**kw)[0],5)
