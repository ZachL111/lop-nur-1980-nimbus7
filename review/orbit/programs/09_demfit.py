"""Shift between file positions and ground from the height field.
true ground point = file position + (e,n) + parallax*h*tan(vza) toward the satellite (h solved by iteration)
Model per window: obs = a + b*z + c*cos(sun incidence)   (footprint average), obs = 10.8 BT, 3.7 BT, 0.63, 0.86 reflectance"""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
from scipy import ndimage as ni
import importlib.util
sp=importlib.util.spec_from_file_location('lk',W+'08_lakefit.py'); lk=importlib.util.module_from_spec(sp); sp.loader.exec_module(lk)
s=load(); lat,lon=s['lat'],s['lon']; L0=s['line'][0]
x,y=xy(lat,lon)
# ground on a local 2 km plane grid: z, slope parts
GX=np.arange(-760,761,2.0); gx,gy=np.meshgrid(GX,GX); gla,glo=ll(gx,gy)
Z=ground(GZ,gla,glo); Zy,Zx=np.gradient(ni.gaussian_filter(Z,1.0),2000.0)
LK=ground(GLK,gla,glo)
def samp(F,X,Y): 
    return ni.map_coordinates(F,[(np.ravel(Y)+760)/2,(np.ravel(X)+760)/2],order=1,mode='nearest').reshape(X.shape)
ex=np.gradient(x,axis=1);ey=np.gradient(y,axis=1);nn=np.hypot(ex,ey);cx,cy=ex/nn,ey/nn
fx=ni.uniform_filter1d(np.gradient(x,axis=0),9,axis=0);fy=ni.uniform_filter1d(np.gradient(y,axis=0),9,axis=0);nn=np.hypot(fx,fy);tx,ty=fx/nn,fy/nn
ox,oy=lk.footprint_offsets(s['vza'],cx,cy,tx,ty)
# azimuths are from true north at the pixel; the local plane is rotated by the meridian convergence
conv=np.degrees(np.arctan2(*[b-a for a,b in zip(xy(lat,lon),xy(lat+.01,lon))]))  # azimuth of true north in the plane
sat=(s['vaa']+conv)*P; sun=(s['saa']+conv)*P; tv=np.tan(s['vza']*P)
def predict(sel,e,n,par=1.0,it=4):
    X0=(x[sel][:,None]+ox[sel])+e; Y0=(y[sel][:,None]+oy[sel])+n
    ux=(np.sin(sat[sel])*tv[sel])[:,None]*par/1000; uy=(np.cos(sat[sel])*tv[sel])[:,None]*par/1000
    h=samp(Z,X0,Y0)
    for _ in range(it): h=.5*h+.5*samp(Z,X0+ux*h,Y0+uy*h)
    X,Y=X0+ux*h,Y0+uy*h
    z=samp(Z,X,Y); sx=samp(Zx,X,Y); sy=samp(Zy,X,Y)
    sz=s['sza'][sel][:,None]*P; sa=sun[sel][:,None]
    ci=(np.cos(sz)-np.sin(sz)*(sx*np.sin(sa)+sy*np.cos(sa)))/np.sqrt(1+sx**2+sy**2)
    return z.mean(1),np.clip(ci,0,None).mean(1)-np.cos(sz[:,0]),samp(LK,X,Y).mean(1)
def rsq(o,M,rob=True):
    co=np.linalg.lstsq(M,o,rcond=None)[0]; r=o-M@co
    if rob:
        for _ in range(3):
            sg=1.48*np.median(abs(r-np.median(r))); w=(abs(r)<3*sg); co=np.linalg.lstsq(M[w],o[w],rcond=None)[0]; r=o-M@co
        r=np.clip(r,-3*sg,3*sg)
    return 1-np.mean(r**2)/np.mean(np.clip(o-np.median(o),-1e9,1e9)**2),co
def search(sel,obs,mx=14,step=2,par=1.0,shade=True,fine=True):
    sh=np.arange(-mx,mx+.1,step); Rm=np.zeros((len(sh),len(sh)))
    def f(e,n):
        z,ci,l=predict(sel,e,n,par); g=l<.05
        M=np.c_[np.ones(g.sum()),z[g]/1000]+0; M=np.c_[M,ci[g]] if shade else M
        return rsq(obs[g],M)
    for i,n in enumerate(sh):
        for j,e in enumerate(sh): Rm[i,j]=f(e,n)[0]
    i,j=np.unravel_index(np.argmax(Rm),Rm.shape); e,n=sh[j],sh[i]
    # quadratic surface through the 5x5 neighbourhood
    ii=slice(max(0,i-2),i+3); jj=slice(max(0,j-2),j+3); E,N=np.meshgrid(sh[jj],sh[ii]); V=Rm[ii,jj].ravel(); E=E.ravel()-e;N=N.ravel()-n
    A=np.c_[np.ones(E.size),E,N,E*E,E*N,N*N]; c=np.linalg.lstsq(A,V,rcond=None)[0]
    Hs=np.array([[2*c[3],c[4]],[c[4],2*c[5]]]); 
    try: d=-np.linalg.solve(Hs,c[1:3])
    except Exception: d=np.zeros(2)
    if np.all(np.abs(d)<=2*step): e,n=e+d[0],n+d[1]
    R0=f(0,0)[0]; Rb,co=f(e,n)
    return e,n,Rb,R0,co,Rm,sh
if __name__=='__main__':
    D=np.load(W+'dist.npy')
    wins={'the area itself, west half':(41.0,42.5,87.5,89.5),'Kuruktag+Tian Shan foot (area W+NW)':(41.0,42.9,86.3,89.0),'Tian Shan NW':(42.3,44.3,84.5,88.0),'Bogda Shan':(43.1,44.4,87.5,91.0),'Karlik/Barkol (cloudy)':(42.7,44.2,91.0,94.5),'Altun W':(37.0,39.2,85.0,88.5),'Altun E':(38.0,39.6,88.0,92.0),'East of the area':(40.0,42.5,91.0,94.5)}
    print('%-38s %5s | %-6s| shift E   N  | along scan, track | R2 best  R2(0,0) | slope K or %% per km, sun term'%('window','n','chan'))
    for nme,(a,b,c,d) in wins.items():
        sel=(lat>a)&(lat<b)&(lon>c)&(lon<d)
        for ch in ('t4','t3','r1','r2'):
            o=s[ch][sel]
            e,n,Rb,R0,co,Rm,sh=search(sel,o)
            cxm,cym,txm,tym=[np.median(q[sel]) for q in (cx,cy,tx,ty)]
            print('%-38s %5d | %-6s| %5.1f %5.1f | %5.1f %5.1f | %.3f %.3f |'%(nme,sel.sum(),ch,e,n,e*cxm+n*cym,e*txm+n*tym,Rb,R0),np.round(co[1:],1),flush=True)
