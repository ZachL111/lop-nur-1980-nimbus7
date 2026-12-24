import sys; sys.path.insert(0,'orbit_check/work')
from common import *
from scipy.spatial import cKDTree
from scipy import ndimage as ni
s=load(); lat,lon,t=s['lat'],s['lon'],s['t']; T=s['t4']; x,y=xy(lat,lon); D0=dist_outline(lat,lon); D=dist_outline(*ll(x+9,y+2)); a0=s['line'][0]
for nme,d in (('file positions',D0),('corrected +9E +2N',D)):
    r,c=np.where(d<=0); print(nme,'area lines',a0+r.min(),a0+r.max(),ts(t[r.min()]),ts(t[r.max()]),'columns',c.min(),c.max(),'samples',len(r)); r,c=np.where((d>0)&(d<=300)); print('    300 km ring lines',a0+r.min(),a0+r.max(),ts(t[r.min()]),ts(t[r.max()]))
# --- orbit check with the orbital elements in the file header: J2 secular motion + first-order short-period terms
mu=398600.8; Re=6378.135; J2=1.082616e-3
inc,raan,ecc,argp,M0,n0=98.7032*P,321.2709*P,.0012227,342.4549*P,17.6215*P,14.22954006*2*np.pi/86400
ep=dt.datetime(1980,1,1)+dt.timedelta(days=292.06571944-1); 
a=(mu/n0**2)**(1/3); d1=.75*J2*(Re/a)**2*(3*np.cos(inc)**2-1)/(1-ecc**2)**1.5; a1=a*(1-d1/3-d1**2-134/81*d1**3); d0=.75*J2*(Re/a1)**2*(3*np.cos(inc)**2-1)/(1-ecc**2)**1.5; n=n0/(1+d0); a=a1/(1-d0); p=a*(1-ecc**2)
k=1.5*J2*(Re/p)**2*n; rd=-k*np.cos(inc); wd=k*(2-2.5*np.sin(inc)**2); Md=n+.5*k*np.sqrt(1-ecc**2)*(3*np.cos(inc)**2-1)
def sub(tm):
    dtm=(dt.datetime(1970,1,1)+dt.timedelta(seconds=float(tm))-ep).total_seconds(); M=M0+Md*dtm; w=argp+wd*dtm; O=raan+rd*dtm
    E=M
    for _ in range(10): E=M+ecc*np.sin(E)
    f=2*np.arctan2(np.sqrt(1+ecc)*np.sin(E/2),np.sqrt(1-ecc)*np.cos(E/2)); r=a*(1-ecc*np.cos(E)); u=f+w
    # short-period J2 (as in SGP4)
    tk=.5*J2*(Re/p)**2; ci=np.cos(inc); r=r*(1-1.5*tk*(3*ci**2-1))+.5*tk*p*(1-ci**2)*np.cos(2*u); O2=O+1.5*tk*ci*np.sin(2*u); i2=inc+1.5*tk*ci*np.sin(inc)*np.cos(2*u); u=u-.25*tk*(7*ci**2-1)*np.sin(2*u)
    X=r*(np.cos(u)*np.cos(O2)-np.sin(u)*np.sin(O2)*np.cos(i2)); Y=r*(np.cos(u)*np.sin(O2)+np.sin(u)*np.cos(O2)*np.cos(i2)); Z=r*np.sin(u)*np.sin(i2)
    dd=(dt.datetime(1970,1,1)+dt.timedelta(seconds=float(tm))-dt.datetime(2000,1,1,12)).total_seconds()/86400; g=(280.46061837+360.98564736629*dd)%360
    lo=(np.degrees(np.arctan2(Y,X))-g+180)%360-180; gcl=np.degrees(np.arcsin(Z/r)); la=gcl
    for _ in range(5): # geodetic
        e2=.00669438; N=6378.137/np.sqrt(1-e2*np.sin(la*P)**2); h=np.hypot(X,Y)/np.cos(la*P)-N; la=np.degrees(np.arctan2(Z,np.hypot(X,Y)*(1-e2*N/(N+h))))
    return la,lo,h
print('\norbit elements in the file against the nadir column of the file:')
for ln in (3600,3846,3880,3913,4200):
    i=ln-a0; la,lo,h=sub(t[i]); nla,nlo=(lat[i,204]),(lon[i,204]); az=azim(lat[i,204],lon[i,204],lat[i+20,204],lon[i+20,204]); de=(la-nla)*111.19; dx=(lo-nlo)*111.19*np.cos(nla*P); at=dx*np.sin(az*P)+de*np.cos(az*P); cr=dx*np.cos(az*P)-de*np.sin(az*P)
    print('   line %d %s: orbit subpoint %.3fN %.3fE height %.0f km; file nadir %.3fN %.3fE; orbit minus file: along track %.1f km (%.2f s), across (right of flight) %.1f km'%(ln,ts(t[i]),la,lo,h,nla,nlo,at,at/6.6,cr))
# symmetry of the file positions about the nadir column
i=3880-a0; print('file: ground distance column 204 to 374: %.1f km, to 34: %.1f km'%(gc(lat[i,204],lon[i,204],lat[i,374],lon[i,374]),gc(lat[i,204],lon[i,204],lat[i,34],lon[i,34])))
H=819.; 
def foot(vz): z=vz*P; r=-6371*np.cos(z)+np.sqrt((6371*np.cos(z))**2+2*6371*H+H*H); return r,(3*.9448e-3+1.41e-3)*r/np.cos(z),1.41e-3*r,5*.9448e-3*r/np.cos(z)
print('\nvza: slant range, one sample along scan x along track (km), nominal step (km)'); 
for vz in (48.3,54.6,59.9): print('   %.1f deg: %.0f km, %.1f x %.1f km = %.0f km2, step %.1f'%(vz,*foot(vz)[:3],foot(vz)[1]*foot(vz)[2],foot(vz)[3]))
r,c=np.where(D<=0); L=[gc(lat[r.min(),k],lon[r.min(),k],lat[r.max(),k],lon[r.max(),k])/(r.max()-r.min()) for k in (358,374,390)]; print('mean line spacing km at columns 358/374/390',np.round(L,2))
A_=foot(54.6)[1]*foot(54.6)[2]; cell=np.abs(np.gradient(x,axis=1)*np.gradient(y,axis=0)-np.gradient(y,axis=1)*np.gradient(x,axis=0)); print('share of the ground really looked at: %.2f'%(A_/np.median(cell[D<=0])), ' line gap not seen %.1f km'%(L[1]-foot(54.6)[2]))
# --- 500 km2 objects: number of samples touched
rng=np.random.default_rng(3); near=D<60; X,Y=x[near]+9,y[near]+2; tr=cKDTree(np.c_[X,Y])
import importlib.util
sp=importlib.util.spec_from_file_location('lk',W+'08_lakefit.py'); lk=importlib.util.module_from_spec(sp); sp.loader.exec_module(lk)
ex=np.gradient(x,axis=1);ey=np.gradient(y,axis=1);nn=np.hypot(ex,ey);cx,cy=ex/nn,ey/nn; fx=ni.uniform_filter1d(np.gradient(x,axis=0),9,axis=0);fy=ni.uniform_filter1d(np.gradient(y,axis=0),9,axis=0);nn=np.hypot(fx,fy); ox,oy=lk.footprint_offsets(s['vza'],cx,cy,fx/nn,fy/nn); PX=X[:,None]+ox[near]; PY=Y[:,None]+oy[near]
px,py=xy(cells[:,0],cells[:,1])
for asp in (1,2,4,8):
    full=[];half=[]
    for _ in range(1500):
        k=rng.integers(len(px)); a1,b1=px[k]+rng.uniform(-5,5),py[k]+rng.uniform(-5,5); ang=rng.uniform(0,np.pi); b=np.sqrt(500/np.pi/asp); aa=b*asp; dx,dy=PX-a1,PY-b1; f=(((dx*np.cos(ang)+dy*np.sin(ang))/aa)**2+((-dx*np.sin(ang)+dy*np.cos(ang))/b)**2<=1).mean(1); full.append((f>.99).sum()); half.append((f>=.5).sum())
    print('500 km2, length:width %d:1 (%.0f x %.0f km): samples filled entirely min %d median %d ; at least half filled min %d median %d'%(asp,2*aa,2*b,min(full),np.median(full),min(half),np.median(half)))
# --- noise, stripes, spikes in the lines around the area
i0,i1=3756-a0,4004-a0
v=T[i0:i1+1,300:]; hp=v-ni.median_filter(v,size=(3,3)); lm=np.median(v-ni.median_filter(v,size=(5,1)),axis=1); print('\nline-to-line offsets of 10.8 um (median over columns 300-408, against 5-line median): max %.2f K, sd %.3f K'%(abs(lm).max(),lm.std()))
q=(lat>38.3)&(lat<40.3)&(lon>82)&(lon<87); vv=T[q[:,:]] if False else None
box=T[3930-a0:3990-a0,300:330]; h=box-ni.uniform_filter(box,3); print('smooth desert, high-pass sd of 10.8 um: %.2f K (upper limit of the noise)'%(1.4826*np.median(abs(h))*np.sqrt(9/8)))
u=np.unique(np.round(T[(D<100)],2)); print('10.8 um steps near 285 K:',np.round(np.median(np.diff(u[(u>283)&(u<287)])),3))
for ch in ('t4','t3','r1','r2'):
    w=s[ch][i0:i1+1]; m=ni.median_filter(w,size=(3,3)); z=np.abs(w-m); print('   %s: isolated spikes (single sample far off its 3x3 median) max %.1f; in the area max %.1f'%(ch,z.max(),z[(D<=0)[i0:i1+1]].max()))
