import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); x=x+9; y=y+2; an=np.load(W+'anom.npz'); c=np.cos(s['sza']*P)
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
X,Y=corners(x),corners(y)
def zoom(cx,cy,h,fn,rng):
    fig,ax=plt.subplots(2,3,figsize=(27,18)); ax=ax.ravel(); g=np.arange(-h,h+.1,1.5); GX,GY=np.meshgrid(cx+g,cy+g); z=ground(GZ,*ll(GX,GY))
    F=[('10.8 BT (white=cold)',s['t4'],'gray_r',rng[0]),('0.63 refl %',s['r1']/c,'gray',rng[1]),('0.86 refl %',s['r2']/c,'gray',rng[1]),('3.7 BT (white=cold)',s['t3'],'gray_r',rng[2]),('3.7-10.8',s['t3']-s['t4'],'viridis',rng[3]),('0.86/0.63',s['r2']/s['r1'],'viridis',(.93,1.02))]
    for a,(t,v,cm,r) in zip(ax,F):
        m=a.pcolormesh(X[380:581,330:],Y[380:581,330:],v[380:580,330:],vmin=r[0],vmax=r[1],cmap=cm); plt.colorbar(m,ax=a,shrink=.75)
        cs=a.contour(GX,GY,z,[780,785,790,795,800,820,850,900,1000,1200],colors='orange',linewidths=.5); a.clabel(cs,fontsize=7,fmt='%d')
        a.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],color='lime',lw=2); a.set_xlim(cx-h,cx+h);a.set_ylim(cy-h,cy+h);a.set_aspect('equal');a.set_title(t)
    plt.tight_layout();plt.savefig(W+fn,dpi=46);plt.close()
zoom(50,-90,115,'fig_patch.png',((280,291),(22,39),(296,309),(10,24)))
# transects through the patch, along single scan lines
for ln in (3895,3900,3905,3910):
    r=ln-s['line'][0]; print('line',ln)
    for col in range(366,394,1):
        la,lo=ll(x[r,col],y[r,col]); print('  col %d %.2fN %.2fE T10.8 %.1f T3.7 %.1f d %.1f r0.6 %.1f ratio %.3f z %.0f in %s'%(col,la,lo,s['t4'][r,col],s['t3'][r,col],s['t3'][r,col]-s['t4'][r,col],s['r1'][r,col]/c[r,col],s['r2'][r,col]/s['r1'][r,col],ground(GZ,la,lo),bool(inside(la,lo))))
