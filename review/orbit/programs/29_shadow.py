# SUPERSEDED CONTROL: the comparison with real clouds at the end used surroundings that contained cloud. 33_verify_claims.py repeats it with clear ground only: the shadow test is inconclusive here.
"""Cloud or ground? A cloud needs a shadow. Apparent cloud position is moved by h*tan(vza) away from the satellite, the shadow by h*tan(sza) away from the sun."""
import sys; sys.path.insert(0,'orbit_check/work')
from common import *
from scipy.interpolate import LinearNDInterpolator
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); cs=np.cos(s['sza']*P); R=s['r1']/cs; T=s['t4']; a0=s['line'][0]; an=np.load(W+'anom.npz')['A']
def nb(F,l,c,h=3,w=3,f='%5.1f'):
    i=l-a0
    for r in range(i-h,i+h+1): print('     line %d: '%(a0+r)+' '.join((f%F[r,k]+('*' if (r==i and k==c) else ' ')) for k in range(c-w,c+w+1)))
def shadow(l,c):
    i=l-a0; vz,sz,va,sa=s['vza'][i,c]*P,s['sza'][i,c]*P,s['vaa'][i,c]*P,s['saa'][i,c]*P
    q=lambda h: (h*(-np.tan(sz)*np.sin(sa)+np.tan(vz)*np.sin(va)), h*(-np.tan(sz)*np.cos(sa)+np.tan(vz)*np.cos(va)))   # shadow minus apparent cloud, km (E,N)
    w=np.hypot(x-x[i,c],y-y[i,c])<70; fR=LinearNDInterpolator(np.c_[x[w],y[w]],R[w]); 
    # local ground brightness: median of the samples 12-35 km away
    m=(np.hypot(x-x[i,c],y-y[i,c])>12)&(np.hypot(x-x[i,c],y-y[i,c])<35); g=np.median(R[m]); sd=1.48*np.median(abs(R[m]-g)); out=[]
    for h in (0.5,1,2,3,4,5,6,8,10): dx,dy=q(h); out.append((h,round(float(np.hypot(dx,dy)),1),round(float(fR(x[i,c]+dx,y[i,c]+dy)),1)))
    return g,sd,out
for nme,l,c in (('single coldest sample 41.04N 89.06E',3892,373),('41.14N 88.99E',3889,372),('41.09N 88.71E',3893,370),('valley strip 41.78N 89.34E',3866,372),('valley strip 41.90N 89.02E',3865,369),('NW spot 42.12N 88.42E',3863,363)):
    print(nme); print('   10.8 um:'); nb(T,l,c); print('   0.63 um reflectance:'); nb(R,l,c); g,sd,o=shadow(l,c); print('   ground brightness around: %.1f +- %.1f %%; brightness at the place of the shadow (height above ground km, separation km, %%):'%(g,sd),o)
# control: real clouds of this pass over low flat ground must show such a shadow
print('control: real cloud samples NE of the area'); A3=np.load(W+'A300.npy'); D=dist_outline(*ll(x+9,y+2)); w=np.where((A3<-18)&(D<230)&(lat>42)&(R>38))
import collections; best=[]
for r,c in zip(*w):
    g,sd,o=shadow(a0+r,c); v=[b for *_,b in o]; best.append((min(v)-g,o[int(np.argmin(v))][0]))
best=np.array(best); print('   %d samples: darkest value along the shadow line minus surrounding brightness: median %.1f %%, height at the darkest place: median %.0f km'%(len(best),np.median(best[:,0]),np.median(best[:,1])))
