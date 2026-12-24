"""Shared helpers. Everything is read from the task folder only."""
import netCDF4, numpy as np, datetime as dt
B='orbit_check/'
W=B+'work/'
R=6371.0
P=np.pi/180
def ts(t): return (dt.datetime(1970,1,1)+dt.timedelta(seconds=float(t))).strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
def gc(la1,lo1,la2,lo2):
    a=np.sin((la2-la1)*P/2)**2+np.cos(la1*P)*np.cos(la2*P)*np.sin((lo2-lo1)*P/2)**2
    return 2*R*np.arcsin(np.sqrt(np.clip(a,0,1)))
def azim(la1,lo1,la2,lo2):
    y=np.sin((lo2-lo1)*P)*np.cos(la2*P)
    x=np.cos(la1*P)*np.sin(la2*P)-np.sin(la1*P)*np.cos(la2*P)*np.cos((lo2-lo1)*P)
    return np.degrees(np.arctan2(y,x))%360
area=np.loadtxt(B+'area.csv',delimiter=',',skiprows=1)
cells=np.loadtxt(B+'cells.csv',delimiter=',',skiprows=1)
LA0,LO0=41.27,89.62          # centre of the local map
def xy(lat,lon):
    """local azimuthal-equidistant plane (km) around the area centre; good to <0.1 % within 600 km"""
    la,lo=np.asarray(lat,float)*P,(np.asarray(lon,float)-LO0)*P
    la0=LA0*P
    c=np.arccos(np.clip(np.sin(la0)*np.sin(la)+np.cos(la0)*np.cos(la)*np.cos(lo),-1,1))
    k=np.where(c<1e-9,1.0,c/np.where(c<1e-9,1,np.sin(c)))*R
    return k*np.cos(la)*np.sin(lo), k*(np.cos(la0)*np.sin(la)-np.sin(la0)*np.cos(la)*np.cos(lo))
def ll(x,y):
    x=np.asarray(x,float);y=np.asarray(y,float); la0=LA0*P
    r=np.hypot(x,y); c=r/R; rr=np.where(r<1e-9,1,r)
    la=np.arcsin(np.cos(c)*np.sin(la0)+y*np.sin(c)*np.cos(la0)/rr)
    lo=np.arctan2(x*np.sin(c),rr*np.cos(la0)*np.cos(c)-y*np.sin(la0)*np.sin(c))
    return la/P, LO0+lo/P
from matplotlib.path import Path
_ax,_ay=xy(area[:,0],area[:,1])
AX,AY=_ax,_ay
_path=Path(np.c_[_ax,_ay])
def inside(lat,lon):
    x,y=xy(lat,lon); s=np.shape(x)
    return _path.contains_points(np.c_[np.ravel(x),np.ravel(y)]).reshape(s)
def dist_outline(lat,lon):
    """distance to the outline (km), negative inside, in the local plane"""
    x,y=xy(lat,lon); s=np.shape(x); x=np.ravel(x); y=np.ravel(y)
    best=np.full(x.shape,1e9)
    n=len(_ax)
    for i in range(n):
        x1,y1=_ax[i],_ay[i]; x2,y2=_ax[(i+1)%n],_ay[(i+1)%n]
        dx,dy=x2-x1,y2-y1; L=dx*dx+dy*dy
        if L==0: continue
        u=np.clip(((x-x1)*dx+(y-y1)*dy)/L,0,1)
        best=np.minimum(best,np.hypot(x-(x1+u*dx),y-(y1+u*dy)))
    s_in=_path.contains_points(np.c_[x,y])
    return np.where(s_in,-best,best).reshape(s)
_g=np.load(B+'ground.npz')
GLA,GLO,GZ,GLK=_g['lat'].astype(float),_g['lon'].astype(float),_g['z'].astype(float),_g['lake'].astype(float)
from scipy.ndimage import map_coordinates
def ground(field,lat,lon,order=1):
    i=(np.asarray(lat)-GLA[0])/(GLA[-1]-GLA[0])*(len(GLA)-1); j=(np.asarray(lon)-GLO[0])/(GLO[-1]-GLO[0])*(len(GLO)-1)
    return map_coordinates(field,[np.ravel(i),np.ravel(j)],order=order,mode='nearest').reshape(np.shape(i))
def load():
    z=np.load(W+'sub.npz'); return {k:z[k] for k in z.files}
