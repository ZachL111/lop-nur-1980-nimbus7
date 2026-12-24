import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import importlib.util
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from scipy import ndimage as ni
def imp(n,f):
    sp=importlib.util.spec_from_file_location(n,W+f); m=importlib.util.module_from_spec(sp); sp.loader.exec_module(m); return m
j=imp('inj','17_inject.py'); s=j.s; reg=j.reg; cs=np.cos(s['sza']*P); kn=j.kn
an=np.load(W+'anom.npz'); A=an['A']; Zf=an['z']; Cf=an['c']
def ringrel(F):
    V=F[reg]; Vv=np.append(V,np.inf)[j.R1]; Vv.sort(1); r=V[kn]-Vv[np.arange(len(Vv)),j.Rnum[0]//2]; o=np.full(F.shape,np.nan); g=np.where(reg); o[g[0][kn],g[1][kn]]=r; return o
R=s['r1']/cs; d=s['t3']-s['t4']; rr=ringrel(R); rd=ringrel(d)
x,y=j.x+9,j.y+2; la,lo=ll(x,y); D=dist_outline(la,lo); I=D<=0
low=GZ-ni.minimum_filter(GZ,size=(5,7)); rel=ground(low,la,lo)
# real clouds in the same units, for scale
score=np.where(I,rr/3.5+rd/2.5-A/1.3,-99); o=np.argsort(-score.ravel())[:16]
print('most cloud-like samples of the area (bright + 3.7 raised + cold), against real clouds')
for k in o:
    a,b=np.unravel_index(k,score.shape); print('  line %d col %d %.2fN %.2fE  T10.8 %.1f (anomaly %.1f) r0.6 %.1f (%+.1f) 3.7-10.8 %.1f (%+.1f) ratio %.3f ground %.0f m, above lowest within 10 km %.0f m, sun term %+.3f'%(s['line'][a],b,la[a,b],lo[a,b],s['t4'][a,b],A[a,b],R[a,b],rr[a,b],d[a,b],rd[a,b],s['r2'][a,b]/s['r1'][a,b],Zf[a,b],rel[a,b],Cf[a,b]))
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
X,Y=corners(x),corners(y); cx,cy=map(float,xy(42.08,88.25)); h=60
fig,ax=plt.subplots(2,3,figsize=(27,18)); ax=ax.ravel(); g=np.arange(-h,h+.1,1.); GX,GY=np.meshgrid(cx+g,cy+g); z=ground(GZ,*ll(GX,GY)); sel=(abs(x-cx)<h)&(abs(y-cy)<h)
for a,(t,v,cm) in zip(ax,[('10.8 BT (white=cold)',s['t4'],'gray_r'),('anomaly 10.8',A,'RdBu_r'),('0.63 refl',R,'gray'),('3.7 BT (white = cold)',s['t3'],'gray_r'),('3.7-10.8',d,'viridis'),('0.86/0.63',s['r2']/s['r1'],'viridis')]):
    lo_,hi_=np.nanpercentile(v[sel],[1,99]); 
    if 'anom' in t: lo_,hi_=-8,8
    m=a.pcolormesh(X[400:541,330:],Y[400:541,330:],v[400:540,330:],vmin=lo_,vmax=hi_,cmap=cm); plt.colorbar(m,ax=a,shrink=.7); c_=a.contour(GX,GY,z,np.arange(700,4500,150),colors='orange' if 'anom' not in t else 'k',linewidths=.6); a.clabel(c_,fontsize=8,fmt='%d'); a.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],color='lime',lw=2)
    for q in ((42.16,88.33),(42.12,88.42),(42.03,88.03)): p=xy(*q); a.plot(*p,'r+',ms=16,mew=2)
    a.set_xlim(cx-h,cx+h);a.set_ylim(cy-h,cy+h);a.set_aspect('equal');a.set_title(t)
plt.tight_layout();plt.savefig(W+'fig_nw_corner.png',dpi=46)
