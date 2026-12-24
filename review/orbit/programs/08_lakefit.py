"""Fit the shift between the file positions and the ground for each clear lake.
Model: 0.86/0.63 contrast index of a sample = a + b * (share of water in its footprint) [+ c*height]
true position = file position + (e,n)  (km).  No terrain parallax at first; it is reported as expected value."""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
from scipy import ndimage as ni
s=load(); lat,lon=s['lat'],s['lon']; L0=s['line'][0]
lab,n=ni.label(GLK>0.5,structure=np.ones((3,3)))
la2,lo2=np.meshgrid(GLA,GLO,indexing='ij')
H=819.3; IFOV=1.41e-3; STEP=110.8/2047*P
def footprint_offsets(vza,cx,cy,tx,ty):
    """sub-sample offsets (km) of a GAC footprint. cx,cy unit vector along the scan, tx,ty along the track"""
    z=vza*P; th=np.arcsin(np.sin(z)*6371/(6371+H)); r=np.where(z<0.02,H,6371*np.sin(z-th)/np.maximum(np.sin(th),1e-9))
    al=(3*STEP+IFOV)*r/np.cos(z); at=IFOV*r
    u=np.array([-.4,-.2,0,.2,.4]); v=np.array([-.33,0,.33])
    U,V=np.meshgrid(u,v); U=U.ravel();V=V.ravel()
    return al[...,None]*U*cx[...,None]+at[...,None]*V*tx[...,None], al[...,None]*U*cy[...,None]+at[...,None]*V*ty[...,None]
def fit(k,win=90,chan='idx',usez=False,sh=None,step=1.0,mx=14):
    m=lab==k; cla,clo=la2[m].mean(),lo2[m].mean()
    D=gc(cla,clo,lat,lon); w=D<win+30
    r0,r1_=np.where(w.any(1))[0][[0,-1]]; c0,c1=np.where(w.any(0))[0][[0,-1]]
    sl=(slice(r0,r1_+1),slice(c0,c1+1))
    la,lo=lat[sl],lon[sl]
    # local plane around the lake
    X=(lo-clo)*111.19*np.cos(cla*P); Y=(la-cla)*111.19
    ex=np.gradient(X,axis=1);ey=np.gradient(Y,axis=1);nn=np.hypot(ex,ey);cx,cy=ex/nn,ey/nn
    # smooth the track direction, line jitter is only rounding
    fx=ni.uniform_filter1d(np.gradient(X,axis=0),9,axis=0);fy=ni.uniform_filter1d(np.gradient(Y,axis=0),9,axis=0);nn=np.hypot(fx,fy);tx,ty=fx/nn,fy/nn
    ox,oy=footprint_offsets(s['vza'][sl],cx,cy,tx,ty)
    use=D[sl]<win
    r1,r2=s['r1'][sl],s['r2'][sl]
    obs={'idx':(r2-r1)/(r2+r1),'t4':s['t4'][sl],'d34':s['t3'][sl]-s['t4'][sl],'r2':r2}[chan]
    px=(X[...,None]+ox)[use]; py=(Y[...,None]+oy)[use]; o=obs[use]
    f=(lab==k).astype(float)
    other=((lab>0)&(lab!=k)).astype(float)
    best=[]
    sh=np.arange(-mx,mx+.01,step)
    Rm=np.zeros((len(sh),len(sh)))
    def pred(e,nn_):
        A=cla+(py+nn_)/111.19; O=clo+(px+e)/(111.19*np.cos(cla*P))
        return ground(f,A,O).mean(1), ground(other,A,O).max(1), ground(GZ,A,O).mean(1)
    for i,nn_ in enumerate(sh):
        for j,e in enumerate(sh):
            p,q,z=pred(e,nn_)
            g=q<.05
            M=[np.ones(g.sum()),p[g]]+([z[g]] if usez else [])
            M=np.array(M).T; co,_,_,_=np.linalg.lstsq(M,o[g],rcond=None); res=o[g]-M@co
            Rm[i,j]=1-res.var()/o[g].var()
    i,j=np.unravel_index(np.argmax(Rm),Rm.shape)
    def para(a,b,c): 
        d=a-2*b+c; return 0 if d==0 else .5*(a-c)/d
    e=sh[j]+(para(Rm[i,j-1],Rm[i,j],Rm[i,j+1])*step if 0<j<len(sh)-1 else 0); nn_=sh[i]+(para(Rm[i-1,j],Rm[i,j],Rm[i+1,j])*step if 0<i<len(sh)-1 else 0)
    ic=np.unravel_index(np.argmin(D[sl]),la.shape); ucx,ucy,utx,uty=cx[ic],cy[ic],tx[ic],ty[ic]
    r,c=ic[0]+r0,ic[1]+c0
    z=np.median(GZ[m]); par=z/1000*np.tan(s['vza'][r,c]*P); va=s['vaa'][r,c]*P  # parallax: true = file + par * toward satellite
    return dict(lat=cla,lon=clo,z=z,line=L0+r,col=c,vza=s['vza'][r,c],e=e,n=nn_,R2=Rm.max(),R20=Rm[len(sh)//2,len(sh)//2],ascan=e*ucx+nn_*ucy,atrack=e*utx+nn_*uty,par=par,par_scan=par*(np.sin(va)*ucx+np.cos(va)*ucy),Rm=Rm,sh=sh,nuse=int(use.sum()))
if __name__=='__main__':
    want=[(41.94,87.01,80),(42.42,77.25,160),(48.45,83.77,130),(46.11,81.72,110),(46.57,80.92,70),(44.86,82.91,70),(48.73,85.76,50),(43.82,77.6,70),(37.54,89.39,70),(37.06,88.41,60),(38.07,90.84,50),(36.32,89.41,50),(31.53,83.07,60),(30.91,85.61,70),(30.68,81.34,70),(31.12,84.09,60),(48.08,92.35,80),(47.93,93.27,70),(54.43,82.24,60),(52.90,79.62,70),(54.81,77.48,100),(33.78,78.67,60),(34.23,72.82,60),(34.55,89.01,50),(31.72,88.05,60),(31.87,87.49,50),(49.47,90.55,50),(40.30,70.13,50)]
    print(' lat    lon     z    line col  vza | shift E    N   | along scan  along track | R2   R2(0) | expected from height along scan (km)')
    out=[]
    for a,o,w in want:
        k=lab[np.argmin(abs(GLA-a)):, :] if False else None
        cand=[q for q in np.unique(lab[(abs(la2-a)<.4)&(abs(lo2-o)<.4)]) if q>0]
        k=max(cand,key=lambda q:(lab==q).sum())
        r=fit(k,win=w); out.append(r)
        print(f"{r['lat']:6.2f} {r['lon']:6.2f} {r['z']:5.0f} {r['line']:5d} {r['col']:3d} {r['vza']:5.1f} | {r['e']:6.1f} {r['n']:6.1f} | {r['ascan']:6.1f} {r['atrack']:6.1f} | {r['R2']:.2f} {r['R20']:.2f} | {r['par_scan']:6.1f}",flush=True)
    np.save(W+'lakefit.npy',np.array([{k:v for k,v in r.items()} for r in out],dtype=object),allow_pickle=True)
