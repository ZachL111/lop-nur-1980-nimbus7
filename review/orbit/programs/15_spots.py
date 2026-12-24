import sys; sys.path.insert(0,'orbit_check/work')
from common import *
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
s=load(); lat,lon=s['lat'],s['lon']; x,y=xy(lat,lon); x=x+9; y=y+2   # corrected positions
an=np.load(W+'anom.npz')
def corners(a):
    a=np.pad(a,1,mode='reflect',reflect_type='odd'); return (a[:-1,:-1]+a[1:,:-1]+a[:-1,1:]+a[1:,1:])/4
X,Y=corners(x),corners(y); c=np.cos(s['sza']*P)
def zoom(cx,cy,h,fn,step):
    fig,ax=plt.subplots(2,3,figsize=(25,16.5)); ax=ax.ravel()
    g=np.arange(-h,h+.1,1.0); GX,GY=np.meshgrid(cx+g,cy+g); z=ground(GZ,*ll(GX,GY),order=1)
    sel=(abs(x-cx)<h)&(abs(y-cy)<h)
    F=[('10.8 BT (white=cold)',s['t4'],'gray_r'),('anomaly 10.8, height corrected (K)',an['A'],'RdBu_r'),('0.63 refl %',s['r1']/c,'gray'),('3.7 BT (white=cold)',s['t3'],'gray_r'),('3.7-10.8',s['t3']-s['t4'],'viridis'),('0.86/0.63',s['r2']/s['r1'],'viridis')]
    for a,(t,v,cm) in zip(ax,F):
        lo,hi=np.nanpercentile(v[sel],[1,99]); 
        if 'anom' in t: lo,hi=-9,9
        m=a.pcolormesh(X[420:541,340:],Y[420:541,340:],v[420:540,340:],vmin=lo,vmax=hi,cmap=cm); plt.colorbar(m,ax=a,shrink=.7)
        lv=np.arange(np.floor(z.min()/step)*step,z.max(),step); cs=a.contour(GX,GY,z,lv,colors='k' if 'anom' in t else 'orange',linewidths=.6); a.clabel(cs,fontsize=8,fmt='%d')
        a.plot(np.r_[AX,AX[0]],np.r_[AY,AY[0]],color='lime',lw=2); a.set_xlim(cx-h,cx+h);a.set_ylim(cy-h,cy+h);a.set_aspect('equal');a.set_title(t)
    plt.tight_layout();plt.savefig(W+fn,dpi=48);plt.close()
px,py=xy(41.84,89.22); zoom(float(px),float(py),50,'fig_spot1.png',75)
px,py=xy(41.07,88.95); zoom(float(px),float(py),50,'fig_spot2.png',75)
# signatures
def sig(la,lo,r,cond=None):
    m=gc(la,lo,*ll(x,y))<r
    if cond is not None: m&=cond
    return m
r1=s['r1']/c; r2=s['r2']/c
for nme,la,lo,r,cond in [('spot 41.84N 89.22E',41.84,89.22,25,r1>29),('spots 41.0-41.2N 88.7-89.1E',41.08,88.92,25,r1>29),('Aydingkol salt, Turpan',42.65,89.3,20,r1>26),('bright desert SW of the area',40.2,89.0,50,None)]:
    m=sig(la,lo,r,cond); print('%-32s n=%3d T10.8 %.1f T3.7 %.1f diff %.1f r0.6 %.1f r0.9 %.1f ratio %.3f  height %.0f m'%(nme,m.sum(),np.median(s['t4'][m]),np.median(s['t3'][m]),np.median((s['t3']-s['t4'])[m]),np.median(r1[m]),np.median(r2[m]),np.median((r2/r1)[m]),np.median(ground(GZ,*ll(x[m],y[m])))))
